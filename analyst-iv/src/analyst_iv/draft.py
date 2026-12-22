"""The model writes the report; verify.py decides what survives."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from analyst_iv.ledger import Ledger
from analyst_iv.proposers import Proposer, ProposerError, Request, text_block
from analyst_iv.verify import ACTIONS, SECTIONS, Problem, Sentence, verify

MAX_SENTENCES = 200
MAX_TEXT = 2_000
MAX_CITES = 50
MAX_CITE = 20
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


def _sentence(row: object) -> Sentence:
    """One model row as a Sentence; anything off its declared shape is a ValueError."""
    if not isinstance(row, dict):
        raise ValueError("a sentence is not an object")
    text, cites = row.get("text"), row.get("cites")
    if row.get("section") not in SECTIONS:
        raise ValueError(f"a section is not one of {list(SECTIONS)}")
    if not isinstance(text, str) or len(text) > MAX_TEXT:
        raise ValueError(f"a text is not a string of at most {MAX_TEXT} characters")
    if not (
        isinstance(cites, list)
        and len(cites) <= MAX_CITES
        and all(isinstance(c, str) and len(c) <= MAX_CITE for c in cites)
    ):
        raise ValueError("cites is not a short list of short strings")
    if row.get("kind") not in (None, *KINDS):
        raise ValueError(f"a kind is not null or one of {list(KINDS)}")
    if not all(row.get(k) is None or isinstance(row.get(k), str) for k in ("test", "action")):
        raise ValueError("test and action are each a string or null")
    if isinstance(row.get("test"), str) and len(row["test"]) > MAX_TEXT:
        raise ValueError(f"a test is longer than {MAX_TEXT} characters")
    return Sentence(
        section=row["section"], text=text, cites=tuple(cites),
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
        return [_sentence(r) for r in rows]
    except ValueError as error:
        raise ValueError(f"the answer was not the required JSON ({error})") from error


def _listing(problems: list[Problem]) -> str:
    return "\n".join(
        f"- sentence {p.index}: {p.rule} {p.message}"
        if p.index is not None
        else f"- report: {p.rule} {p.message}"
        for p in problems
    )


def draft_report(ledger: Ledger, proposer: Proposer, *, repairs: int = 2) -> DraftResult:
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
        problems = verify(sentences, ledger)
        if not problems or attempt == repairs:
            break
        used = attempt + 1
        notes = (
            "\n\nYour last answer broke these rules; fix them and answer again:\n"
            + _listing(problems)
        )

    failing = {p.index for p in problems if p.index is not None}
    kept = tuple(s for i, s in enumerate(sentences) if i not in failing)
    dropped = tuple(
        (s, tuple(f"{p.rule} {p.message}" for p in problems if p.index == i))
        for i, s in enumerate(sentences) if i in failing
    )  # fmt: skip
    uncovered = tuple(
        dict.fromkeys(p.message.split()[1] for p in problems if p.index is None and p.rule == "V8")
    )
    return DraftResult(kept=kept, dropped=dropped, uncovered=uncovered,
                       repairs_used=used, model=model)  # fmt: skip
