"""Maps documents to a Referee spec. The model proposes claims; code checks every one."""

from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass
from typing import Any

import yaml
from referee.loader import LoadError, parse_spec
from referee.spec import SpecError

from analyst_iv.documents import Document
from analyst_iv.proposers import Proposer, Request, image_block, text_block
from analyst_iv.verify import _PLAIN, APPROXIMATE, numbers_in

KINDS = ("document", "inferred", "missing", "ambiguous", "image")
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
                    "value": {"anyOf": [{"type": "string"}, {"type": "number"},
                                        {"type": "boolean"}, {"type": "null"}]},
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

# The fields a Referee results spec reads. Referee's own loader is the authority on what is
# required; check referee/examples/offer-page-results.yaml before changing this guide.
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
 document  - the value is in a document; give the document name and a verbatim quote
             (8 to 500 chars) that contains the number written in digits. Never quote
             approximate wording.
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
    """Raises ValueError, changing nothing, if a node on the path is not the kind it needs."""
    steps = _tokens(path)
    if not steps or isinstance(steps[0], int):
        raise ValueError(f"bad path {path!r}")
    node: Any = root
    for here, following in zip(steps, [*steps[1:], None], strict=True):
        index = isinstance(here, int)
        if not isinstance(node, list if index else dict):
            raise ValueError(f"{path!r}: the node before {here!r} is the other kind")
        if index:
            node.extend([None] * (here + 1 - len(node)))  # only a missing node needs padding
        if following is None:
            node[here] = value
        else:
            if (node[here] if index else node.get(here)) is None:
                node[here] = [] if isinstance(following, int) else {}
            node = node[here]


def _squash(text: str) -> str:
    return " ".join(text.split()).lower()


MAX_INDEX = 50
MAX_CLAIMS = 200
MAX_PATH_CHARS = 200
MAX_PATH_TOKENS = 20
MAX_NUMBER = 1e15
MAX_TEXT = 500
MAX_OCCURRENCES = 20  # places one quote may appear in a document; each is checked
CONTEXT = 80  # characters of document text on each side of a quote that the guards read
_PATH = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*|\[(?:0|[1-9][0-9]?)\])*")
_NEGATED = re.compile(
    r"(?:\b(?:not|instead\s+of|rather\s+than)|n['’]t)\s+[+$€£]?([-−–—]?[\d.,]*\d%?)",
    re.IGNORECASE,
)
_SHAPE = {"path": str, "kind": str, "document": str, "quote": str, "note": str}
_TRUE = re.compile(r"\b(true|yes)\b", re.IGNORECASE)
_FALSE = re.compile(r"\b(false|no)\b", re.IGNORECASE)


def _shape(claim: Any) -> str | None:
    """Why a claim is malformed, or None."""
    if not isinstance(claim, dict):
        return f"a claim must be an object, got {claim!r}"
    for key, kind in _SHAPE.items():
        if not isinstance(claim.get(key), kind):
            return f"claim {claim.get('path')!r}: {key!r} must be a {kind.__name__}"
    value = claim.get("value", ...)
    if not (value is None or isinstance(value, str | int | float | bool)):
        return f"{claim['path']}: value must be a string, number, boolean or null"
    if isinstance(value, str) and not value.strip():
        return f"{claim['path']}: a text value must not be blank"
    if isinstance(value, str) and len(value) > MAX_TEXT:
        return f"{claim['path']}: a text value must be at most {MAX_TEXT} characters"
    if isinstance(value, int | float) and not isinstance(value, bool):
        if not (isinstance(value, int) or math.isfinite(value)) or abs(value) > MAX_NUMBER:
            return f"{claim['path']}: a number must be finite and at most {MAX_NUMBER:g}"
    if claim["kind"] not in KINDS:
        return f"{claim['path']}: kind {claim['kind']!r} is not one of {', '.join(KINDS)}"
    path = claim["path"]
    if (
        len(path) > MAX_PATH_CHARS
        or not _PATH.fullmatch(path)
        or len(_tokens(path)) > MAX_PATH_TOKENS
        or any(isinstance(t, int) and t > MAX_INDEX for t in _tokens(path))
    ):
        return (
            f"{path[:60]!r}: not a valid path (dotted names, list indexes up to {MAX_INDEX}, "
            f"at most {MAX_PATH_TOKENS} steps and {MAX_PATH_CHARS} characters)"
        )
    return None


def _lower(text: str) -> str:
    """Lower case that keeps every character at its position."""
    low = text.lower()
    if len(low) == len(text):
        return low
    return "".join(c if len(c.lower()) > 1 else c.lower() for c in text)


def _states(token: str, value: float) -> bool:
    """True if a numbers_in token says value, in verify._supported's grammar (a % is /100)."""
    if not _PLAIN.fullmatch(token):
        return False
    shown = float(token.rstrip("%").replace(",", ""))  # a numbers_in token holds a digit
    return abs((shown / 100 if token.endswith("%") else shown) - value) < 1e-9


def _check(claim: dict[str, Any], docs: dict[str, Document]) -> str | None:
    """Why a 'document' claim cannot be used, or None."""
    doc = docs.get(claim["document"])
    quote = claim["quote"]
    if doc is None or doc.image is not None:
        return f"{claim['path']}: no document named {claim['document']!r} with text"
    if len(quote) > MAX_TEXT:  # every check below is linear in the quote
        return f"{claim['path']}: a quote must be at most {MAX_TEXT} characters"
    flat = " ".join(doc.text.split())
    if len(quote.strip()) < 8 or _squash(quote) not in flat.lower():
        return f"{claim['path']}: the quote was not found in {doc.name}"
    value = claim["value"]
    if value is None:
        return f"{claim['path']}: a document claim needs a value"
    if isinstance(value, bool):
        if not (_TRUE if value else _FALSE).search(quote):
            return f"{claim['path']}: the value {value} is not stated in its quote"
        return None
    # The value is read from the document's own text at every place the quote appears.
    low, needle = _lower(flat), _lower(" ".join(quote.split()))
    starts: list[int] = []
    at = low.find(needle)
    while at != -1 and len(starts) <= MAX_OCCURRENCES:
        starts.append(at)
        at = low.find(needle, at + 1)
    if not starts:
        return f"{claim['path']}: the quote was not found in {doc.name}"
    if len(starts) > MAX_OCCURRENCES:
        return f"{claim['path']}: the quote appears more than {MAX_OCCURRENCES} times in {doc.name}"
    word = None
    if isinstance(value, str):  # case-sensitive, and not part of a longer word
        word = re.compile(rf"(?<![\w-]){re.escape(' '.join(value.split()))}(?![\w-])")
    for start in starts:
        end = start + len(needle)
        if word is not None:
            found = word.search(flat, start, end + 1)
            if found is None or found.end() > end:
                return f"{claim['path']}: the value {value!r} is not written in its quote"
            continue
        if not any(_states(token, value) for token in numbers_in(flat[start:end])):
            return f"{claim['path']}: the number {value} is not written in its quote"
        around = flat[max(0, start - CONTEXT) : end + CONTEXT]
        if APPROXIMATE.search(around):
            return f"{claim['path']}: approximate wording cannot give a number"
        for negated in _NEGATED.finditer(around):
            if any(_states(token, value) for token in numbers_in(negated.group(1))):
                return f"{claim['path']}: negated wording cannot give a number"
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


def _parse(text: str) -> tuple[list[Any], list[str], list[str]]:
    """The claims, open questions and structural problems of one model answer."""
    try:
        data = json.loads(text)
    except (ValueError, RecursionError) as error:  # JSONDecodeError is a ValueError
        return [], [], [f"the answer was not valid JSON ({type(error).__name__})"]
    claims = data.get("claims") if isinstance(data, dict) else None
    asked = data.get("open_questions") if isinstance(data, dict) else None
    if not isinstance(claims, list):
        return [], [], ["the answer must be an object with a 'claims' list"]
    if len(claims) > MAX_CLAIMS:
        return [], [], [f"too many claims: at most {MAX_CLAIMS} per answer"]
    if not isinstance(asked, list) or not all(isinstance(q, str) for q in asked):
        return claims, [], ["'open_questions' must be a list of strings"]
    return claims, asked, []


def _collides(path: tuple[str | int, ...], used: set, parents: set) -> bool:
    """True if path equals, extends or is a parent of a path already taken."""
    return path in used or path in parents or any(path[:n] in used for n in range(1, len(path)))


def map_spec(documents: list[Document], proposer: Proposer, *, repairs: int = 2) -> MappingResult:
    docs = {d.name: d for d in documents}
    previous: str | None = None
    claims: list[Any] = []
    open_questions: list[str] = []
    bad: dict[int, str] = {}  # claim index -> why it cannot be used
    problems: list[str] = []
    for attempt in range(repairs + 1):
        response = proposer.propose(_request(documents, previous, problems))
        claims, open_questions, structural = _parse(response.text)
        bad = {}
        for i, c in enumerate(claims):
            reason = _shape(c)
            if reason is None and c["kind"] == "document":
                reason = _check(c, docs)
            if reason is not None:
                bad[i] = reason
        problems = structural + list(bad.values())
        if not problems or attempt == repairs:
            break
        previous = response.text

    questions = list(open_questions) + problems
    rows: list[dict[str, Any]] = []
    spec: dict[str, Any] = {}
    used: set[tuple[str | int, ...]] = set()
    parents: set[tuple[str | int, ...]] = set()
    for i, c in enumerate(claims):
        if i in bad:
            continue  # reported above as a question
        kind = c["kind"]
        if kind in ("missing", "ambiguous"):
            questions.append(f"{c['path']}: {kind}. {c['note']}".strip())
        elif kind == "image":
            questions.append(
                f"{c['path']}: read from {c['document']} as {c['value']!r}; confirm it in writing"
            )
        else:
            path = tuple(_tokens(c["path"]))
            placed = not _collides(path, used, parents)
            if placed:
                try:
                    set_path(spec, c["path"], c["value"])
                except Exception:  # a node it needs is already the other kind
                    placed = False
            if not placed:
                questions.append(f"{c['path']}: conflicts with another claim for the same field")
                continue
            used.add(path)
            parents.update(path[:n] for n in range(1, len(path)))
            rows.append({"path": c["path"], "value": c["value"], "kind": kind,
                         "source": c["document"] or "model judgement", "note": c["note"]})
    spec.setdefault("referee_spec_version", 1)
    spec_text = ""
    try:
        spec_text = yaml.safe_dump(spec, sort_keys=False)
        parse_spec(spec_text, source="mapped spec")
    except (LoadError, SpecError) as error:
        violations = getattr(error, "violations", (str(error),))
        questions += [f"spec: {v}" for v in violations]
    except (RecursionError, ValueError, yaml.YAMLError) as error:
        questions.append(f"spec could not be built ({type(error).__name__})")
    if questions:
        return MappingResult(
            status="needs_answers", spec_text=None, rows=tuple(rows), questions=tuple(questions)
        )
    return MappingResult(status="ok", spec_text=spec_text, rows=tuple(rows), questions=())
