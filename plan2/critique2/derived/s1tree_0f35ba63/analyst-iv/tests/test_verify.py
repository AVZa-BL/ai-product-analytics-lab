"""Does the verifier, put together, catch what each of its rules is meant to catch on two real runs,
and does the draft step keep exactly the sentences that passed?

The two runs are real: Referee's committed export, whose verdict is invalid, and the clean synthetic
export, whose verdict is clear. Each comes with the ledger that the readers and Referee make of it
and with a draft written by hand that passes every rule (examples/replays). A tamper takes one such
draft and changes one thing in the draft, in the ledger or in the gates, and says which rule must
notice and in which sentence. The drafts are ours, so this shows that the rules are wired together
and fit the real entries, not that no other phrasing gets through. The model is a replay or a
script, so nothing here needs a key or the network.
"""

from __future__ import annotations

import functools
import json
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import pytest

from analyst_iv import verify_figures
from analyst_iv.computed import computed_facts
from analyst_iv.draft import MAX_CITES, MAX_PROBLEM_LINES, build_request, parse_report
from analyst_iv.gates import Gates, compute_gates
from analyst_iv.ledger import Fact, Ledger, build_ledger
from analyst_iv.proposers import Feedback, ProposerError, ProposerResponse, ReplayProposer, Request
from analyst_iv.readers.csv import read_csv
from analyst_iv.readers.text import read_text
from analyst_iv.referee_bridge import RefereeRun
from analyst_iv.report import Readout, escape_prose, missing_blockers, render_markdown
from analyst_iv.verify import DraftOutcome, run_draft, verify
from tests.clean_export import write_export
from tests.referee_runs import FIXTURE_DIR, clean_run, clean_spec, committed_run

ROOT = Path(__file__).resolve().parents[1]
BRIEFS = ROOT / "examples" / "briefs"
REPLAYS = ROOT / "examples" / "replays"
EXPORT = ("experiment_assignments.csv", "experiment_exposures.csv", "experiment_outcomes.csv")
# A figure that a model read from a dashboard: neither real run has a picture among its inputs.
IMAGE = Fact(
    label="Conversion rate (control)",
    text="4.6%",
    file="dashboard.png",
    location="top-right card",
    trust="read-from-image",
    value=4.6,
    unit="percent",
)

# ----------------------------------------------------------------------------- the two real runs


@dataclass(frozen=True)
class Case:
    """A real run: what Referee said, the ledger of what was read and said, the gates, and the
    hand-written replay of the draft that cites that ledger."""

    run: RefereeRun
    ledger: Ledger
    gates: Gates
    draft: Path


_EXPORTS: list[TemporaryDirectory[str]] = []  # kept here so that the generated folder lives on


@functools.cache
def case(name: str) -> Case:
    """The invalid run (the committed export) or the clean run (the generated 21-day export), with
    the ledger the door numbers: the brief first, then the three files, then Referee's entries."""
    if name == "invalid":
        brief, folder, run = "offer-page", FIXTURE_DIR, committed_run()
    else:
        _EXPORTS.append(TemporaryDirectory())
        brief, folder, run = "clean-offer", Path(_EXPORTS[-1].name), clean_run()
        write_export(folder, days=21)
    facts: list[Fact] = []
    for path in [BRIEFS / f"{brief}.md", *(folder / file for file in EXPORT)]:
        if path.suffix == ".csv":
            facts += read_csv(path.name, path.read_bytes()).facts
        else:
            facts += read_text(path.name, path.read_bytes())
    ledger = build_ledger(facts).extended(computed_facts(run))
    gates = compute_gates(run, randomisation_stated=True)
    return Case(run=run, ledger=ledger, gates=gates, draft=REPLAYS / f"{brief}.draft.json")


@dataclass
class Draft:
    """What is about to be verified: the answer that a hand-written replay gives, the ledger it
    cites and the gates it has to obey. A tamper changes one of the three."""

    case: Case
    answer: dict[str, Any]
    ledger: Ledger
    gates: Gates

    def sentence(self, fragment: str) -> dict[str, Any]:
        """The one sentence of the answer that has these words."""
        (found,) = [s for s in self.answer["sentences"] if fragment in s["text"]]
        return found

    def id(self, label: str) -> str:
        """The id of the one entry with this label: a draft cites ids, the test looks them up."""
        (found,) = [entry.id for entry in self.ledger if entry.label == label]
        return found

    def paragraph(self, fragment: str) -> str:
        """The id of the one paragraph of the brief that has these words."""
        (found,) = [
            entry.id
            for entry in self.ledger
            if entry.location.startswith("paragraph") and fragment in entry.text
        ]
        return found

    def at(self, code: str, sentence: dict[str, Any]) -> str:
        """How a problem line for this sentence begins: the parser numbers sentences from S1."""
        return f"[{code}] S{self.answer['sentences'].index(sentence) + 1}:"

    def lines(self) -> list[str]:
        """What the verifier says of the answer as it is now, as the repair loop would send it."""
        report = parse_report(json.dumps(self.answer))
        return [problem.line() for problem in verify(report, self.ledger, self.gates)]


def draft_of(name: str) -> Draft:
    found = case(name)
    replay = json.loads(found.draft.read_text(encoding="utf-8"))
    answer = replay["calls"][0]["answer"]
    return Draft(case=found, answer=answer, ledger=found.ledger, gates=found.gates)


def readout_of(found: Case, outcome: DraftOutcome) -> Readout:
    """The readout that a run would make of this outcome, around the real Referee run."""
    return Readout(
        status="trimmed" if outcome.dropped else "ok",
        inputs=(),
        ledger=found.ledger,
        questions=(),
        registered=(),
        data_map=None,
        assumptions=(),
        run=found.run,
        gates=found.gates,
        kept=outcome.kept,
        dropped=outcome.dropped,
        logs=(outcome.log,),
        replay_origin="hand-written",
        analyst_iv_version="0.1.0",
        referee_version=found.run.referee_version,
    )


# ----------------------------------------------------------------------------- the drafts pass


@pytest.mark.parametrize("name", ["invalid", "clean"])
def test_a_hand_written_draft_passes_every_rule_and_reaches_the_report(name: str) -> None:
    found = case(name)
    asked = draft_of(name).answer["sentences"]

    outcome = run_draft(found.ledger, found.gates, ReplayProposer.from_files([found.draft]))

    assert [s.text for s in outcome.kept.sentences] == [s["text"] for s in asked]
    assert outcome.dropped == ()
    assert [a.problems for a in outcome.log.attempts] == [()]  # no repair was needed
    markdown = render_markdown(readout_of(found, outcome))
    assert all(escape_prose(s.text) in markdown for s in outcome.kept.sentences)
    assert missing_blockers(markdown, found.run) == ()
    # The draft of the invalid run never recommends shipping; the draft of the clean run does.
    assert any(s.action == "ship" for s in outcome.kept.sentences) == (name == "clean")


# ----------------------------------------------------------------------------- the tamper table
# A tamper changes the draft, its ledger or its gates and returns what the verifier must say: for
# each problem, in order, how its line begins ("[V2] S1:") and a piece that names the offender.

Expected = list[tuple[str, str]]


def a_changed_number(d: Draft) -> Expected:
    s = d.sentence("Referee counted 997")
    s["text"] = s["text"].replace("997", "998")
    return [(d.at("V2", s), f"998 is not 997 ({d.id('players assigned, control')})")]


def a_dropped_cite(d: Draft) -> Expected:
    s = d.sentence("Referee counted 997")
    cite = d.id("players assigned, control")
    s["cites"].remove(cite)
    return [(d.at("V2", s), f"it is a figure of {cite}, which the sentence does not cite")]


def an_invented_id(d: Draft) -> Expected:
    s = d.sentence("Referee counted 997")
    s["cites"].append("E999")
    return [(d.at("V1", s), "E999 is not in the ledger")]


def an_image_figure_in_a_conclusion(d: Draft) -> Expected:
    d.ledger = d.ledger.extended([IMAGE])
    s = d.sentence("Referee's verdict on the results is invalid")
    s["cites"].append(d.id("Conversion rate (control)"))
    return [(d.at("V3", s), f"{s['cites'][-1]} was read from an image")]


def a_hedged_number(d: Draft) -> Expected:
    s = d.sentence("Referee counted 997")
    s["text"] = s["text"].replace("997", "about 997")
    return [(d.at("V6", s), "997 is written with 'about'")]


def a_supported_reason_without_a_computed_cite(d: Draft) -> Expected:
    s = d.sentence("lies wholly above zero")
    s["cites"] = [d.paragraph("Two arms get 50%")]
    return [(d.at("V4", s), "a supported reason must cite at least one computed entry")]


def still_says_clear(*sentences: dict[str, Any]) -> None:
    """The draft was written for a verdict of clear and, in these sentences, says so."""
    for sentence in sentences:
        sentence["text"] += " Referee's verdict is clear."


def a_verdict_of_caution(d: Draft) -> Expected:
    run = clean_run(clean_spec(guardrail_tolerance=0.5))
    d.gates = compute_gates(run, randomisation_stated=True)
    cause, ship = d.sentence("led to"), d.sentence("Ship variant_b")
    still_says_clear(cause, ship)  # and the two sentences that say it are no longer true
    reason = (
        "ship is not allowed: Referee's verdict is caution and a warning is not on the allow-list"
    )
    clear = "verdict wording ('clear') does not match Referee's verdict, which is caution"
    return [(d.at("V9", cause), clear), (d.at("V7", ship), reason), (d.at("V9", ship), clear)]


def a_verdict_of_invalid(d: Draft) -> Expected:
    run = clean_run(clean_spec(guardrail_tolerance=0.3))
    d.gates = compute_gates(run, randomisation_stated=True)
    cause, ship = d.sentence("led to"), d.sentence("Ship variant_b")
    still_says_clear(cause, ship)
    invalid = "Referee's verdict is invalid"
    clear = "verdict wording ('clear') does not match Referee's verdict, which is invalid"
    return [
        (d.at("V5", cause), f"causal wording ('led to') is not allowed: {invalid}"),
        (d.at("V5", cause), f"claim is causal, which is not allowed: {invalid}"),
        (d.at("V9", cause), clear),
        (d.at("V7", ship), f"ship is not allowed: {invalid}"),
        (d.at("V9", ship), clear),
    ]


def a_wrong_verdict_word(d: Draft) -> Expected:
    s = d.sentence("Referee's verdict on the results is invalid")
    s["text"] = s["text"].replace("is invalid", "is clear")
    return [
        (
            d.at("V9", s),
            "verdict wording ('clear') does not match Referee's verdict, which is invalid",
        )
    ]


def a_causal_sentence_that_cites_no_effect(d: Draft) -> Expected:
    s = d.sentence("led to")
    s["cites"] = [d.paragraph("assigned to the arms at random")]  # no figure of the effect table
    return [(d.at("V5", s), "a causal reading cites no figure of Referee's effect table")]


TAMPERS: list[tuple[str, Callable[[Draft], Expected]]] = [
    ("invalid", a_changed_number),
    ("invalid", a_dropped_cite),
    ("invalid", an_invented_id),
    ("invalid", an_image_figure_in_a_conclusion),
    ("invalid", a_hedged_number),
    ("invalid", a_wrong_verdict_word),
    ("clean", a_supported_reason_without_a_computed_cite),
    ("clean", a_causal_sentence_that_cites_no_effect),
    ("clean", a_verdict_of_caution),
    ("clean", a_verdict_of_invalid),
]


@pytest.mark.parametrize(
    ("name", "tamper"), TAMPERS, ids=[tamper.__name__ for _, tamper in TAMPERS]
)
def test_the_verifier_catches_each_tampering(
    name: str, tamper: Callable[[Draft], Expected]
) -> None:
    d = draft_of(name)
    assert d.lines() == []  # the draft is clean before it is touched

    expected = tamper(d)
    lines = d.lines()

    assert len(lines) == len(expected), lines
    for line, (head, piece) in zip(lines, expected, strict=True):
        assert line.startswith(head) and piece in line, line


# ----------------------------------------------------------------------------- long lists


def alone(name: str, **changes: Any) -> Draft:
    """The draft of a real run with its first sentence only, changed as a looping or hostile model
    would write it."""
    d = draft_of(name)
    d.answer["sentences"] = [{**d.answer["sentences"][0], **changes}]
    return d


def cites_forty_pictures(d: Draft) -> dict[str, Any]:
    """A conclusion that cites forty figures read from a picture, which only an observation may."""
    d.ledger = d.ledger.extended([IMAGE] * 40)
    ids = [entry.id for entry in d.ledger.entries[-40:]]
    return {
        "section": "conclusions",
        "text": "Referee analysed every assigned player.",
        "cites": ids,
    }


CITED = {
    "the-same-entry-two-thousand-times": (lambda d: [d.ledger.entries[0].id] * 2_000, "repeats", 1),
    "forty-entries": (
        lambda d: [e.id for e in d.ledger.entries[:40]],
        "cites 40 entries",
        MAX_CITES,
    ),
}


@pytest.mark.parametrize("name", CITED)
def test_a_long_list_of_cites_is_read_by_the_rules_one_entry_at_a_time_and_twelve_at_most(
    monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    cites, said, read = CITED[name]
    d = alone("clean", text="Referee analysed every assigned player.")
    d.answer["sentences"][0]["cites"] = cites(d)
    scanned = {"entries": 0}
    real = verify_figures.entry_figures

    def counting(text: str, value: Any, unit: Any) -> Any:
        scanned["entries"] += 1
        return real(text, value, unit)

    monkeypatch.setattr(verify_figures, "entry_figures", counting)

    lines = d.lines()

    # The cites rule reads the list as written; no other rule reads an entry twice or a 13th one.
    assert len(lines) == 1 and said in lines[0], lines[:2]
    assert scanned["entries"] == read


def figures(count: int) -> str:
    return " ".join(str(1000 + 7 * n) for n in range(count))  # none is a figure of an entry


def foreign_words(count: int) -> str:
    """Words of a Latin letter and a Cyrillic one that no look-alike table maps (U+050D)."""
    return " ".join("\u050d" + "x" * (1 + n % 7) + "y" * (n // 7) for n in range(count))


# (what the sentence is, the rule, how many of its lines, a piece of the last of them): a rule that
# makes a line for each figure, id or word says the first MAX_PROBLEM_LINES and counts the rest.
LONG_LISTS = [
    pytest.param(
        "clean",
        {"text": figures(50)},
        "V2",
        MAX_PROBLEM_LINES + 1,
        "and 30 more",
        id="a-line-for-each-figure",
    ),
    pytest.param(
        "clean",
        {"section": "reasons", "label": "hypothesis", "text": "Nobody knows.", "test": figures(50)},
        "V2",
        MAX_PROBLEM_LINES + 1,
        "and 30 more",
        id="a-line-for-each-figure-of-the-test",
    ),
    pytest.param(
        "clean",
        {"text": "a third of the players, " * 50},
        "V2",
        MAX_PROBLEM_LINES + 1,
        "and 30 more",
        id="a-line-for-each-quantity-in-words",
    ),
    pytest.param(
        "clean",
        {"text": " ".join(f"E{200 + n}" for n in range(50))},
        "V1",
        MAX_PROBLEM_LINES + 1,
        "and 30 more",
        id="a-line-for-each-id-written-in-the-text",
    ),
    pytest.param(
        "clean",
        cites_forty_pictures,
        "V3",
        MAX_CITES,
        "was read from an image, so it can be cited only in an observation",
        id="a-line-for-each-picture-cited-but-twelve-at-most",
    ),
    pytest.param(
        "invalid",
        {"text": "It is because " * 500},
        "V5",
        1,
        "causal wording ('because') is not allowed",
        id="a-causal-word-written-five-hundred-times-is-listed-once",
    ),
    pytest.param(
        "invalid",
        {"text": "We will launch it. " * 500},
        "V7",
        1,
        "ship wording ('launch') is not allowed",
        id="a-ship-word-written-five-hundred-times-is-listed-once",
    ),
    pytest.param(
        "invalid",
        {"text": foreign_words(50)},
        "V5",
        1,
        " and 30 more), which can hide a causal word",
        id="the-words-that-mix-alphabets-are-listed-twenty-at-most",
    ),
    pytest.param(
        "invalid",
        {"text": foreign_words(MAX_PROBLEM_LINES)},
        "V5",
        1,
        foreign_words(MAX_PROBLEM_LINES).split()[-1] + "'), which can hide a causal word",
        id="twenty-words-that-mix-alphabets-are-listed-with-no-rest-counted",
    ),
    pytest.param(
        "invalid",
        {"text": foreign_words(MAX_PROBLEM_LINES + 1)},
        "V5",
        1,
        " and 1 more), which can hide a causal word",
        id="the-word-after-the-twenty-is-counted-too",
    ),
]


@pytest.mark.parametrize(("name", "changes", "code", "count", "last"), LONG_LISTS)
def test_a_rule_that_makes_a_line_for_each_figure_id_or_word_says_the_first_and_counts_the_rest(
    name: str, changes: Any, code: str, count: int, last: str
) -> None:
    d = alone(name)
    d.answer["sentences"][0].update(changes(d) if callable(changes) else changes)
    lines = [line for line in d.lines() if line.startswith(f"[{code}] ")]

    assert len(lines) == count, lines[-2:]
    assert last in lines[-1], lines[-1][-200:]
    assert max(map(len, lines)) < 600  # a line holds at most twenty words, not all of them


# ----------------------------------------------------------------------------- repair, then drop


class Scripted:
    """A model that answers with the next text of its script (the last one again when it runs out)
    and keeps every request and every feedback it was sent."""

    def __init__(self, *texts: str) -> None:
        self.texts = texts
        self.sent: list[tuple[Request, Feedback | None]] = []

    def propose(self, request: Request, feedback: Feedback | None) -> ProposerResponse:
        self.sent.append((request, feedback))
        return ProposerResponse(text=self.texts[min(len(self.sent), len(self.texts)) - 1])


def text_of(d: Draft) -> str:
    return json.dumps(d.answer)


def the_draft() -> str:
    return text_of(draft_of("invalid"))


def with_a_wrong_number() -> str:
    d = draft_of("invalid")
    a_changed_number(d)
    return text_of(d)


def with_two_sentences_that_fail() -> str:
    """The second sentence breaks V1 and V2; the last, a recommendation, breaks V1, V2 and V7."""
    d = draft_of("invalid")
    second = d.sentence("chi-square of 42.2387")
    second["text"] = second["text"].replace("42.2387", "42.2388")
    second["cites"].append("E999")
    last = d.sentence("Rerun the test")
    last.update(text="Ship the offer to 999 players.", cites=["E999"], action="ship")
    return text_of(d)


def with_a_sentence_that_is_too_long() -> str:
    """The first sentence says the same thing over again, until it has more than 400 characters."""
    d = draft_of("invalid")
    first = d.sentence("Referee counted 997")
    first["text"] += " It is the same count of players again and again." * 9
    return text_of(d)


def with_nothing_that_passes() -> str:
    """Every sentence says it will launch the offer, which the invalid verdict does not allow."""
    d = draft_of("invalid")
    for sentence in d.answer["sentences"]:
        sentence["text"] = "We will launch the offer."
    return text_of(d)


# The invalid draft has eleven sentences, so that S1 can be told from S10 and S11.
ALL = [f"S{n}" for n in range(1, 12)]
BOTH = {"S2": ["V1", "V2"], "S11": ["V1", "V2", "V7"]}
TOO_LONG = {"S1": ["SCHEMA"]}


@pytest.mark.parametrize(
    ("script", "options", "calls", "dropped"),
    [
        # round 1 has a wrong number and the repair mends it: nothing is dropped
        ((with_a_wrong_number, the_draft), {}, 2, {}),
        # nothing mends it: after the two repairs that the default allows, what fails is dropped
        ((with_two_sentences_that_fail,), {}, 3, BOTH),
        # a sentence over 400 characters costs only that sentence, not the whole answer
        ((with_a_sentence_that_is_too_long,), {}, 3, TOO_LONG),
        # no repair is allowed and every sentence fails: dropped at once, an empty report is valid
        ((with_nothing_that_passes,), {"max_repairs": 0}, 1, dict.fromkeys(ALL, ["V7"])),
    ],
    ids=[
        "repaired-in-round-1",
        "dropped-after-two-repairs",
        "a-sentence-that-is-too-long",
        "nothing-is-left",
    ],
)
def test_a_failing_sentence_is_repaired_or_dropped_and_listed(
    script: tuple[Callable[[], str], ...],
    options: dict[str, int],
    calls: int,
    dropped: dict[str, list[str]],
) -> None:
    found = case("invalid")
    model = Scripted(*(make() for make in script))
    seen: list[Any] = []

    outcome = run_draft(found.ledger, found.gates, model, on_attempt=seen.append, **options)

    attempts = outcome.log.attempts
    assert len(model.sent) == calls == len(attempts)
    assert seen == list(attempts)  # the progress callback saw every attempt
    # The draft is asked for from this ledger, under these gates.
    assert model.sent[0][0] == build_request(found.ledger, found.gates)
    # A repair round sends the lines that the verifier found in the round before, and no others.
    sent = [feedback.problems for _, feedback in model.sent[1:] if feedback is not None]
    assert sent == [tuple(p.line() for p in earlier.problems) for earlier in attempts[:-1]]
    assert all(sent)
    # What is dropped is listed with the rules it broke, in answer order; ids are not renumbered.
    listed = [(item.sentence.id, [p.code for p in item.problems]) for item in outcome.dropped]
    assert listed == list(dropped.items())
    assert [s.id for s in outcome.kept.sentences] == [sid for sid in ALL if sid not in dropped]
    assert verify(outcome.kept, found.ledger, found.gates) == ()


@pytest.mark.parametrize(
    "answer", ["this is not JSON", '{"sentences": []}'], ids=["not-json", "no-sentence"]
)
def test_a_draft_that_cannot_be_read_is_refused_and_nothing_is_kept(answer: str) -> None:
    found = case("invalid")
    model = Scripted(answer)

    with pytest.raises(ProposerError, match="wrong structure after 3 attempt"):
        run_draft(found.ledger, found.gates, model)

    assert len(model.sent) == 3  # repaired twice, then refused


def test_a_sentence_that_still_fails_cannot_reach_the_report(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    found = case("invalid")
    # A drop step that forgets to drop, which is what a bug in it would look like.
    monkeypatch.setattr("analyst_iv.verify.drop_failed", lambda report, problems: (report, ()))

    with pytest.raises(RuntimeError, match=r"\[V2\] S1"):
        run_draft(found.ledger, found.gates, Scripted(with_a_wrong_number()), max_repairs=0)


# ----------------------------------------------------------------------------- V8 after the drops


def test_a_dropped_sentence_cannot_remove_a_blocker_mention() -> None:
    rule_id = "RES-001"
    d = draft_of("invalid")
    (naming,) = [s for s in d.answer["sentences"] if rule_id in s["text"]]  # the only mention
    naming["cites"].append("E999")  # so that it fails V1 and is dropped

    outcome = run_draft(d.ledger, d.gates, Scripted(text_of(d)), max_repairs=0)

    assert [item.sentence.text for item in outcome.dropped] == [naming["text"]]
    assert not any(rule_id in s.text for s in outcome.kept.sentences)
    markdown = render_markdown(readout_of(d.case, outcome))
    assert escape_prose(naming["text"]) not in markdown
    # Referee's own finding is printed whatever the draft says, so the blocker is still named.
    lines = markdown.split("\n")
    assert any(line.startswith(f"- {rule_id} (") for line in lines)
    assert missing_blockers(markdown, d.case.run) == ()
    # And the check is live on this final text: take the finding's line out and V8 names it.
    kept = "\n".join(line for line in lines if not line.startswith(f"- {rule_id} ("))
    assert missing_blockers(kept, d.case.run) == (rule_id,)
