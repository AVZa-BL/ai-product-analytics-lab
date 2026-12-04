"""The checks between the model's sentences and the reader (rules V1 to V8)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal

from analyst_iv.ledger import Entry, Ledger

SECTIONS = ("observations", "reasons", "conclusions", "recommendations")
ACTIONS = ("ship", "hold", "rerun", "investigate", "fix_tracking")
Section = Literal["observations", "reasons", "conclusions", "recommendations"]
GUARDRAIL_RULE = "RES-004"  # Referee's breached-guardrail finding (rules/results.py)

_IDS = re.compile(r"\b(?:[A-Z]{3}-\d{3}|E\d+)\b")
_DATES = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
# A magnitude suffix (2824k, 3bn) stays in the token so it can never match an entry.
_NUMBER = re.compile(
    r"(?<![\w.])-?(?:\d+(?:,\d+)*(?:\.\d+)?|\.\d+)(?:%|(?:bn|[kKmMB])(?![A-Za-z]))?"
)
_PLAIN = re.compile(r"-?(?:\d{1,3}(?:,\d{3})+|\d*)(?:\.\d+)?%?")  # what may count as supported
_DASH_MINUS = re.compile(r"[−–—](?=\.?\d)")
_CAUSAL = re.compile(
    r"\b(cause[sd]|(?<!\broot )(?<!\bno )cause|causing|"  # not the noun
    r"drive[sn]?|drove|driving|lead(?:s|ing)? to|led to|"
    r"result(?:s|ed)? in|because of|due to)\b",
    re.IGNORECASE,
)
# Past tense counts only in the passive ("should be shipped"), not as history ("was rolled out").
_SHIP = re.compile(
    r"\b(ship|ships|shipping|launch|roll out|(?:be|been|being) (?:shipped|launched|rolled out))\b",
    re.I,
)
_NEGATION = re.compile(r"(?:not|never|no|cannot|\w+n['’]t)", re.I)
APPROXIMATE = re.compile(
    r"(?:\b(?:(?:about|around|roughly|approximately|approx|nearly|almost|circa)\s+"
    r"|approx\.\s*)(?:an?\s+)?|~\s*|≈\s*)[-+−–—]?[$€£]?\.?\d",
    re.IGNORECASE,
)


@dataclass(frozen=True, kw_only=True)
class Sentence:
    section: Section
    text: str
    cites: tuple[str, ...]
    kind: Literal["supported", "hypothesis"] | None = None
    test: str | None = None
    action: str | None = None


@dataclass(frozen=True, kw_only=True)
class Problem:
    index: int | None  # None: about the report as a whole
    rule: str
    message: str


def numbers_in(text: str) -> list[str]:
    text = _DASH_MINUS.sub("-", text.replace("−", "-"))
    cleaned = _DATES.sub(" ", _IDS.sub(" ", text))
    return [m.group(0) for m in _NUMBER.finditer(cleaned)]


def _supported(token: str, entries: list[Entry]) -> bool:
    if not _PLAIN.fullmatch(token):
        return False
    percent = token.endswith("%")
    raw = token.rstrip("%").replace(",", "")
    try:
        shown = float(raw)
    except ValueError:
        return False
    places = len(raw.split(".")[1]) if "." in raw else 0
    for entry in entries:
        value = entry.value
        if isinstance(value, bool) or not isinstance(value, int | float):
            continue
        candidate = value * 100 if percent else value
        if abs(round(candidate, places) - shown) < 1e-9:
            return True
    return False


def _ships(text: str) -> bool:
    """Ship wording with no negation among the 3 words before it ("do not ship" is a hold)."""
    for m in _SHIP.finditer(text):
        before = re.findall(r"[\w'’]+", text[: m.start()])[-3:]
        if not any(_NEGATION.fullmatch(w) for w in before):
            return True
    return False


def _flag(ledger: Ledger, key: str) -> object | None:
    found = ledger.by_key(key)
    return found[0].value if found else None


def verify(sentences: list[Sentence], ledger: Ledger, *, alpha: float = 0.05) -> list[Problem]:
    problems: list[Problem] = []
    verdict = _flag(ledger, "referee.verdict")
    readable = _flag(ledger, "effect.readable") is True
    valid = verdict in ("clear", "caution") and readable
    breached = any(
        e.key.startswith("finding.") and e.key.endswith(f".{GUARDRAIL_RULE}") for e in ledger
    )

    for i, s in enumerate(sentences):

        def bad(rule: str, message: str, i: int = i) -> None:
            problems.append(Problem(index=i, rule=rule, message=message))

        cited = [ledger.get(c) for c in s.cites]
        unknown = [c for c, e in zip(s.cites, cited, strict=True) if e is None]
        entries = [e for e in cited if e is not None]
        if not s.cites:
            bad("V1", "cites no evidence")
        if unknown:
            bad("V1", f"cites unknown evidence {unknown}")

        for token in numbers_in(s.text):
            if not _supported(token, entries):
                bad("V2", f"the number {token} matches no cited entry at that rounding")

        if any(e.trust == "read-from-image" for e in entries) and (
            s.section != "observations" or "from image" not in s.text.lower()
        ):
            bad("V3", "image-only numbers may appear only in observations, marked '(from image)'")

        if s.section == "reasons":
            if s.kind is None:
                bad("V4", "a reason must be 'supported' or 'hypothesis'")
            elif s.kind == "supported" and not any(e.trust == "computed" for e in entries):
                bad("V4", "a supported reason must cite computed evidence")
            elif s.kind == "hypothesis" and not (s.test or "").strip():
                bad("V4", "a hypothesis must say what would test it")
        elif s.kind is not None:
            bad("V4", "only reasons carry a kind")
        if s.section == "recommendations" and s.action not in ACTIONS:
            bad("V4", f"a recommendation needs an action from {list(ACTIONS)}")
        elif s.section != "recommendations" and s.action is not None:
            bad("V4", "only recommendations carry an action")

        randomised = any(
            e.trust == "computed" and e.key.startswith("effect.") and e.key != "effect.readable"
            for e in entries
        )
        hypothesis = s.section == "reasons" and s.kind == "hypothesis"  # V4 requires its test
        if not hypothesis and _CAUSAL.search(s.text) and not (valid and randomised):
            bad(
                "V5",
                "causal wording needs a valid Referee verdict, a readable effect"
                " and cited evidence from the randomised comparison",
            )

        if APPROXIMATE.search(s.text):
            bad("V6", "approximate wording cannot carry a number")

        if s.action == "ship" or _ships(s.text):
            significant = any(
                e.key.startswith("effect.")
                and e.key.endswith(".adjusted_p_value")
                and not isinstance(e.value, bool)
                and isinstance(e.value, int | float)
                and e.value < alpha
                for e in entries
            )
            if not valid or not significant or breached:
                bad(
                    "V7",
                    "ship needs a valid verdict, a readable effect, a cited p below alpha"
                    " and no breached guardrail",
                )

    joined = " ".join(s.text for s in sentences)
    for entry in ledger:
        if entry.key.startswith("finding.blocker."):
            rule_id = entry.key.rsplit(".", 1)[1]
            if rule_id not in joined:
                problems.append(
                    Problem(index=None, rule="V8", message=f"blocker {rule_id} is never mentioned")
                )
    return problems
