import json

import pytest

from analyst_iv.draft import draft_report
from analyst_iv.ledger import Ledger
from analyst_iv.proposers import ProposerError, ReplayProposer


def ledger():
    led = Ledger()
    led.add(key="referee.verdict", label="v", value="invalid", source="r", trust="computed")  # E1
    led.add(key="effect.readable", label="r", value=False, source="r", trust="computed")  # E2
    led.add(key="assigned.control", label="n", value=997, source="r", trust="computed")  # E3
    led.add(key="finding.blocker.RES-001", label="SRM", value="SRM", source="r", trust="computed")
    return led  # the last entry is E4


def item(text, *cites, section="observations", **extra):
    base = {
        "section": section, "text": text, "cites": list(cites),
        "kind": None, "test": None, "action": None,
    }  # fmt: skip
    return {**base, **extra}


GOOD = [
    item("RES-001 flags a sample ratio mismatch.", "E4"),
    item("Control had 997 players.", "E3"),
]
BAD = item("Control had 998 players.", "E3")


def test_a_clean_first_answer_is_kept_whole():
    result = draft_report(ledger(), ReplayProposer({"draft": [{"sentences": GOOD}]}))
    assert result.complete and len(result.kept) == 2 and result.repairs_used == 0


def test_a_failing_sentence_is_repaired_on_the_second_attempt():
    replay = ReplayProposer({"draft": [{"sentences": [*GOOD, BAD]}, {"sentences": GOOD}]})
    result = draft_report(ledger(), replay)
    assert result.complete and result.repairs_used == 1


def test_when_repairs_run_out_failing_sentences_are_dropped_and_listed():
    replay = ReplayProposer({"draft": [{"sentences": [*GOOD, BAD]}] * 3})
    result = draft_report(ledger(), replay, repairs=2)
    assert not result.complete
    assert [s.text for s in result.kept] == [g["text"] for g in GOOD]
    assert [s.text for s, _ in result.dropped] == [BAD["text"]]
    assert "V2" in result.dropped[0][1][0]


def test_an_unmentioned_blocker_is_reported_not_invented():
    only = [item("Control had 997 players.", "E3")]
    result = draft_report(ledger(), ReplayProposer({"draft": [{"sentences": only}] * 3}), repairs=2)
    assert result.uncovered == ("RES-001",) and not result.complete


# Model output is hostile: none of these may raise, hang or be accepted.
HOSTILE = [
    "",  # a refusal or a missing text block reaches the loop as empty text
    "not json",
    "[" * 200_000,  # RecursionError inside the JSON parser
    "[]",
    '{"sentences": 5}',
    '{"sentences": [1]}',
    json.dumps({"sentences": [item("x", "E3", section="summary")]}),
    json.dumps({"sentences": [item("x", "E3", cites="E3")]}),
    json.dumps({"sentences": [item("x", "E3", cites=[3])]}),
    json.dumps({"sentences": [item(7, "E3")]}),
    json.dumps({"sentences": [item("x", "E3", kind="maybe")]}),
    json.dumps({"sentences": [{"section": "observations"}]}),
    json.dumps({"sentences": [item("x" * 1_000_000, "E3")]}),
    json.dumps({"sentences": [item("x", *["E3"] * 1000)]}),
    json.dumps({"sentences": [item("x", "E3")] * 5000}),
]


@pytest.mark.parametrize("bad", HOSTILE)
def test_unusable_output_is_a_failed_attempt_that_a_repair_can_fix(bad):
    replay = ReplayProposer({"draft": [bad, {"sentences": GOOD}]})
    result = draft_report(ledger(), replay)
    assert result.complete and result.repairs_used == 1


@pytest.mark.parametrize("bad", HOSTILE)
def test_unusable_output_after_all_repairs_is_an_error_not_a_pass(bad):
    with pytest.raises(ProposerError, match="JSON"):
        draft_report(ledger(), ReplayProposer({"draft": [bad] * 3}), repairs=2)
