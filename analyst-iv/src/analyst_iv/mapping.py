"""Maps documents to a Referee spec. The model proposes claims; code checks every one."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any

import yaml
from referee.loader import LoadError, parse_spec
from referee.spec import SpecError

from analyst_iv.documents import Document
from analyst_iv.proposers import Proposer, Request, image_block, text_block
from analyst_iv.verify import APPROXIMATE, numbers_in

KINDS = ("document", "inferred", "missing", "ambiguous", "image")
FIELDS = ("path", "value", "kind", "document", "quote", "note")
_STEP = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)|\[(\d+)\]")

SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "claims": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "value": {
                        "anyOf": [
                            {"type": "string"},
                            {"type": "number"},
                            {"type": "boolean"},
                            {"type": "null"},
                        ]
                    },
                    "kind": {"type": "string", "enum": list(KINDS)},
                    "document": {"type": "string"},
                    "quote": {"type": "string"},
                    "note": {"type": "string"},
                },
                "required": ["path", "value", "kind", "document", "quote", "note"],
                "additionalProperties": False,
            },
        },
        "open_questions": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["claims", "open_questions"],
    "additionalProperties": False,
}

# The fields a Referee results spec reads. Verify against referee/examples/offer-page-results.yaml
# and referee/docs before changing: Referee's own loader is the authority on what is required.
SPEC_GUIDE = """\
Fill a Referee experiment spec as a list of claims. Use dotted paths with [i] for list items:
referee_spec_version (1), id, title, owner,
hypothesis.null, hypothesis.alternative, hypothesis.direction,
population.randomization_unit, .analysis_unit, .eligibility, .daily_eligible_units,
  .exposure_trigger, .exposure_timing, .interference, .kind,
arms[i].name, arms[i].allocation, arms[i].is_control,
primary_metric.name, .kind, .baseline, .baseline_std (and .column if the data column differs),
guardrails[i].name, .kind, .baseline, .baseline_std, .harmful_direction, .tolerance_relative,
design.mde_relative, .alpha, .power, .sided, .planned_duration_days, .min_duration_days,
procedure.stopping_rule, .srm_check_cadence, .bucketing_salt.
Each claim has a kind:
 document  - the value is in a document; give the document name and a verbatim quote (8+ chars)
             that contains the number written in digits. Never quote approximate wording.
 inferred  - your judgement; a person will confirm it.
 missing   - the documents do not say. value null.
 ambiguous - only approximately given ("about two weeks"). value null.
 image     - read from an image. It will be shown to a person to confirm, never used directly.
Never guess. Put anything unresolved in open_questions."""


@dataclass(frozen=True, kw_only=True)
class MappingResult:
    status: str  # "ok" or "needs_answers"
    spec_text: str | None
    rows: tuple[dict[str, Any], ...]
    questions: tuple[str, ...]


def _tokens(path: str) -> list[str | int]:
    return [int(i) if i else name for name, i in _STEP.findall(path)]


def set_path(root: dict[str, Any], path: str, value: Any) -> None:
    steps = _tokens(path)
    if not steps or isinstance(steps[0], int):
        raise ValueError(f"bad path {path!r}")
    node: Any = root
    for here, following in zip(steps, steps[1:], strict=False):
        default: Any = [] if isinstance(following, int) else {}
        if isinstance(here, int):
            while len(node) <= here:
                node.append(None)
            if node[here] is None:
                node[here] = default
            node = node[here]
        else:
            node = node.setdefault(here, default)
    last = steps[-1]
    if isinstance(last, int):
        while len(node) <= last:
            node.append(None)
    node[last] = value


def _squash(text: str) -> str:
    return " ".join(text.split()).lower()


def _check(claim: dict[str, Any], docs: dict[str, Document]) -> str | None:
    """Why a 'document' claim cannot be used, or None."""
    doc = docs.get(claim["document"])
    quote = claim["quote"]
    if doc is None or doc.image is not None:
        return f"{claim['path']}: no document named {claim['document']!r} with text"
    if len(quote.strip()) < 8 or _squash(quote) not in _squash(doc.text):
        return f"{claim['path']}: the quote was not found in {doc.name}"
    value = claim["value"]
    if isinstance(value, int | float) and not isinstance(value, bool):
        found = False
        for token in numbers_in(quote):
            raw = token.rstrip("%").replace(",", "")
            try:
                number = float(raw)
            except ValueError:
                continue
            candidates = (number, number / 100) if token.endswith("%") else (number,)
            found = found or any(abs(c - value) < 1e-9 for c in candidates)
        if not found:
            return f"{claim['path']}: the number {value} is not written in its quote"
        if APPROXIMATE.search(quote):
            return f"{claim['path']}: approximate wording cannot give a number"
    return None


def _request(docs: list[Document], previous: str | None, problems: list[str]) -> Request:
    blocks = [text_block("Documents follow.")]
    for doc in docs:
        if doc.image is not None:
            blocks += [text_block(f"[image: {doc.name}]"), image_block(doc)]
        else:
            blocks.append(text_block(f"[document: {doc.name}]\n{doc.text}"))
    if previous is not None:
        listing = "\n".join(f"- {p}" for p in problems)
        blocks.append(
            text_block(f"Your previous answer:\n{previous}\nFix these and answer again:\n{listing}")
        )
    return Request(stage="mapping", system=SPEC_GUIDE, content=tuple(blocks), schema=SCHEMA)


def map_spec(documents: list[Document], proposer: Proposer, *, repairs: int = 2) -> MappingResult:
    docs = {d.name: d for d in documents}
    previous: str | None = None
    problems: list[str] = []
    claims: list[dict[str, Any]] = []
    open_questions: list[str] = []
    for attempt in range(repairs + 1):
        response = proposer.propose(_request(documents, previous, problems))
        try:
            data = json.loads(response.text)
            claims, open_questions = list(data["claims"]), list(data["open_questions"])
            if missing := [f for c in claims for f in FIELDS if f not in c]:
                raise KeyError(f"claims lack {sorted(set(missing))}")
            problems = [p for c in claims if c["kind"] == "document" and (p := _check(c, docs))]
        except (json.JSONDecodeError, KeyError, TypeError) as error:
            claims, open_questions = [], []
            problems = [f"the answer was not the required JSON ({error})"]
        if not problems or attempt == repairs:
            break
        previous = response.text

    questions = list(open_questions) + problems
    rows: list[dict[str, Any]] = []
    spec: dict[str, Any] = {}
    for c in claims:
        kind = c["kind"]
        if kind == "document" and any(c["path"] in p for p in problems):
            continue  # reported above as a question
        if kind in ("missing", "ambiguous"):
            questions.append(f"{c['path']}: {kind}. {c['note']}".strip())
        elif kind == "image":
            questions.append(
                f"{c['path']}: read from {c['document']} as {c['value']!r}; confirm it in writing"
            )
        else:
            try:
                set_path(spec, c["path"], c["value"])
            except (ValueError, TypeError, AttributeError, KeyError):
                questions.append(f"{c['path']}: not a usable spec path")
                continue
            rows.append(
                {
                    "path": c["path"],
                    "value": c["value"],
                    "kind": kind,
                    "source": c["document"] or "model judgement",
                    "note": c["note"],
                }
            )
    spec.setdefault("referee_spec_version", 1)
    spec_text = yaml.safe_dump(spec, sort_keys=False)
    try:
        parse_spec(spec_text, source="mapped spec")
    except (LoadError, SpecError) as error:
        violations = getattr(error, "violations", (str(error),))
        questions += [f"spec: {v}" for v in violations]
    if questions:
        return MappingResult(status="needs_answers", spec_text=None, rows=tuple(rows),
                             questions=tuple(questions))  # fmt: skip
    return MappingResult(status="ok", spec_text=spec_text, rows=tuple(rows), questions=())
