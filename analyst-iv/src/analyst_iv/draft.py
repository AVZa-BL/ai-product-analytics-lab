"""The model writes the report; verify.py decides what survives."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any

from analyst_iv.ledger import Ledger
from analyst_iv.proposers import Proposer, ProposerError, Request, text_block
from analyst_iv.verify import ACTIONS, SECTIONS, Problem, Sentence, verify

MAX_SENTENCES = 200
MAX_TEXT = 2_000
MAX_CITES = 50
MAX_CITE = 20
MAX_ACTION = 500
MAX_EXCERPT = 300
MAX_LISTED = 30
MAX_NOTES = 12_000
KINDS = ("supported", "hypothesis")

SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "sentences": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "section": {"type": "string", "enum": list(SECTIONS)},
                    "text": {"type": "string"},
                    "cites": {"type": "array", "items": {"type": "string"}},
                    "kind": {"anyOf": [{"type": "string", "enum": list(KINDS)},
                                       {"type": "null"}]},
                    "test": {"anyOf": [{"type": "string"}, {"type": "null"}]},
                    "action": {"anyOf": [{"type": "string", "enum": list(ACTIONS)},
                                         {"type": "null"}]},
                },
                "required": ["section", "text", "cites", "kind", "test", "action"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["sentences"],
    "additionalProperties": False,
}

SYSTEM = """\
You are a mid-senior product analyst writing up an A/B test from an evidence table.
Write sentences for four sections: observations, reasons, conclusions, recommendations.
Rules (code checks every one; a sentence that breaks a rule is removed):
- Every sentence cites evidence ids (E1, E2, ...) and every number in it must equal a cited
  entry. Write ratios as percentages (0.042 as 4.2%); never write a number you cannot cite.
- Mention every blocker finding by its rule id (for example RES-001) in some sentence.
- A reason is 'supported' (cites a computed entry) or 'hypothesis' (set `test` to what would
  test it). Only reasons have a kind. Only recommendations have an action:
  ship, hold, rerun, investigate, fix_tracking. 'ship' needs a valid verdict and a cited
  adjusted p-value below 0.05.
- No causal wording (caused, drove, led to) unless the verdict is not invalid and the effect
  is readable. No approximate wording before a number (about, roughly, ~).
- Numbers that come from images are allowed only in observations, and the sentence must say
  '(from image)'. If the verdict is invalid, report no effect size.
- `test` says what would test a hypothesis; it is a plan, so it may name numbers or causes, but
  it must not use approximate wording before a number or say to ship.
- Use plain characters: ASCII plus basic typography (dashes, curly quotes, ellipsis).
Write plainly, as an analyst would to a product manager."""


@dataclass(frozen=True, kw_only=True)
class DraftResult:
    kept: tuple[Sentence, ...]
    dropped: tuple[tuple[Sentence, tuple[str, ...]], ...]
    uncovered: tuple[str, ...]
    repairs_used: int
    model: str | None

    @property
    def complete(self) -> bool:
        return not self.dropped and not self.uncovered


def _table(ledger: Ledger) -> str:
    lines = ["id | key | label | value | unit | trust"]
    lines += [f"{e.id} | {e.key} | {e.label} | {e.value} | {e.unit} | {e.trust}" for e in ledger]
    return "\n".join(lines)


_FIELDS = ("section", "text", "cites", "kind", "test", "action")
_ALLOWED = re.compile(r"[\x20-\x7e…–—‘’“”°×±≥≤→]*")  # ASCII plus basic typography


def _odd(value: str) -> str | None:
    """The first character outside the whitelist, as U+XXXX."""
    bad = next((ch for ch in value if not _ALLOWED.fullmatch(ch)), None)
    return None if bad is None else f"U+{ord(bad):04X}"


def _sentence(index: int, row: object) -> Sentence:
    """One model row as a Sentence; anything off its declared shape is a ValueError."""
    if not isinstance(row, dict):
        raise ValueError("a sentence is not an object")
    if missing := [k for k in _FIELDS if k not in row]:
        raise ValueError(f"a sentence lacks {missing}")
    cites = row["cites"]
    if row["section"] not in SECTIONS:
        raise ValueError(f"a section is not one of {list(SECTIONS)}")
    if not (
        isinstance(cites, list)
        and len(cites) <= MAX_CITES
        and all(isinstance(c, str) and len(c) <= MAX_CITE for c in cites)
    ):
        raise ValueError("cites is not a short list of short strings")
    if row["kind"] not in (None, *KINDS):
        raise ValueError(f"a kind is not null or one of {list(KINDS)}")
    for key in ("text", "test", "action"):
        value = row[key]
        if value is None and key != "text":
            continue
        limit = MAX_ACTION if key == "action" else MAX_TEXT
        where = f"sentence {index}: {key}"
        if not isinstance(value, str):
            raise ValueError(f"{where} is not a string")
        if len(value) > limit:
            raise ValueError(f"{where} is longer than {limit} characters")
        if bad := _odd(value):
            raise ValueError(f"{where} contains {bad}; use plain characters")
    return Sentence(
        section=row["section"], text=row["text"], cites=tuple(cites),
        kind=row["kind"], test=row["test"], action=row["action"],
    )  # fmt: skip


def _parse(text: str) -> list[Sentence]:
    try:
        data = json.loads(text)
    except (ValueError, RecursionError) as error:  # JSONDecodeError is a ValueError
        raise ValueError("the answer was not the required JSON (it did not parse)") from error
    rows = data.get("sentences") if isinstance(data, dict) else None
    if not isinstance(rows, list) or len(rows) > MAX_SENTENCES:
        raise ValueError(
            f"the answer was not the required JSON (an object with at most {MAX_SENTENCES}"
            " sentences in a list)"
        )
    try:
        return [_sentence(i, r) for i, r in enumerate(rows)]
    except ValueError as error:
        raise ValueError(f"the answer was not the required JSON ({error})") from error


def _check(sentences: list[Sentence], ledger: Ledger) -> list[Problem]:
    """verify() plus V6 and V7 on each hypothesis `test`: a plan, not a claim (no V2 or V5)."""
    problems = verify(sentences, ledger)
    tests = [
        (i, s)
        for i, s in enumerate(sentences)
        if s.test and s.section == "reasons" and s.kind == "hypothesis"
    ]
    as_text = [Sentence(section="observations", text=s.test or "", cites=s.cites) for _, s in tests]
    for p in verify(as_text, ledger):
        if p.index is not None and p.rule in ("V6", "V7"):
            message = f"in test: {p.message}"
            problems.append(Problem(index=tests[p.index][0], rule=p.rule, message=message))
    return problems


def _listing(problems: list[Problem], sentences: list[Sentence]) -> str:
    lines = []
    for p in sorted(problems, key=lambda p: p.index is not None)[:MAX_LISTED]:  # report-wide first
        if p.index is None:
            lines.append(f"- report: {p.rule} {p.message}")
        else:
            text = sentences[p.index].text[:MAX_EXCERPT]
            lines.append(f"- sentence {p.index} ({text!r}): {p.rule} {p.message}")
    if len(problems) > MAX_LISTED:
        lines.append(f"- and {len(problems) - MAX_LISTED} more")
    return "\n".join(lines)[:MAX_NOTES]


def draft_report(ledger: Ledger, proposer: Proposer, *, repairs: int = 2) -> DraftResult:
    if repairs < 0:
        raise ValueError("repairs must be zero or more")
    notes = ""
    sentences: list[Sentence] = []
    problems: list[Problem] = []
    model: str | None = None
    used = 0
    for attempt in range(repairs + 1):
        content = (text_block("Evidence table:\n" + _table(ledger) + notes),)
        response = proposer.propose(
            Request(stage="draft", system=SYSTEM, content=content, schema=SCHEMA)
        )
        model = response.model
        try:
            sentences = _parse(response.text)
        except ValueError as error:
            if attempt == repairs:
                raise ProposerError(str(error)) from error
            notes = f"\n\nYour last answer was not usable: {error}. Answer again."
            used = attempt + 1
            continue
        problems = _check(sentences, ledger)
        if not problems or attempt == repairs:
            break
        used = attempt + 1
        notes = (
            "\n\nYour last answer broke these rules; fix them and answer again:\n"
            + _listing(problems, sentences)
        )

    failing = {p.index for p in problems if p.index is not None}
    kept = tuple(s for i, s in enumerate(sentences) if i not in failing)
    dropped = tuple(
        (s, tuple(f"{p.rule} {p.message}" for p in problems if p.index == i))
        for i, s in enumerate(sentences) if i in failing
    )  # fmt: skip
    uncovered = tuple(
        p.message.split()[1] for p in verify(list(kept), ledger) if p.rule == "V8"
    )
    return DraftResult(kept=kept, dropped=dropped, uncovered=uncovered,
                       repairs_used=used, model=model)  # fmt: skip
