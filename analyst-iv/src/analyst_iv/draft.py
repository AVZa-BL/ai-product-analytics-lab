"""The model writes the report; verify.py decides what survives."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from analyst_iv.ledger import Ledger
from analyst_iv.proposers import Proposer, ProposerError, Request, text_block
from analyst_iv.verify import ACTIONS, SECTIONS, Sentence, verify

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
                    "kind": {
                        "anyOf": [
                            {"type": "string", "enum": ["supported", "hypothesis"]},
                            {"type": "null"},
                        ]
                    },
                    "test": {"anyOf": [{"type": "string"}, {"type": "null"}]},
                    "action": {
                        "anyOf": [{"type": "string", "enum": list(ACTIONS)}, {"type": "null"}]
                    },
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


def _parse(text: str) -> list[Sentence]:
    try:
        rows = json.loads(text)["sentences"]
        return [
            Sentence(section=r["section"], text=r["text"], cites=tuple(r["cites"]),
                     kind=r["kind"], test=r["test"], action=r["action"])
            for r in rows
        ]  # fmt: skip
    except (json.JSONDecodeError, KeyError, TypeError) as error:
        raise ValueError(f"the answer was not the required JSON ({error})") from error


def draft_report(ledger: Ledger, proposer: Proposer, *, repairs: int = 2) -> DraftResult:
    notes = ""
    sentences: list[Sentence] = []
    problems: list = []
    model: str | None = None
    used = 0
    for attempt in range(repairs + 1):
        content = [text_block("Evidence table:\n" + _table(ledger) + notes)]
        response = proposer.propose(
            Request(stage="draft", system=SYSTEM, content=tuple(content), schema=SCHEMA)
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
        listing = "\n".join(
            f"- sentence {p.index}: {p.rule} {p.message}"
            if p.index is not None
            else f"- report: {p.rule} {p.message}"
            for p in problems
        )
        notes = f"\n\nYour last answer broke these rules; fix them and answer again:\n{listing}"

    failing = {p.index for p in problems if p.index is not None}
    kept = tuple(s for i, s in enumerate(sentences) if i not in failing)
    dropped = tuple(
        (s, tuple(f"{p.rule} {p.message}" for p in problems if p.index == i))
        for i, s in enumerate(sentences) if i in failing
    )  # fmt: skip
    uncovered = tuple(p.message.split()[1] for p in problems if p.index is None and p.rule == "V8")
    return DraftResult(kept=kept, dropped=dropped, uncovered=uncovered,
                       repairs_used=used, model=model)  # fmt: skip
