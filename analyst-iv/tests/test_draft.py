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
    assert result.repairs_used == 2 and result.model == "replay"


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
    # a missing key is a failed attempt, never a KeyError
    *[json.dumps({"sentences": [{k: v for k, v in item("x", "E3").items() if k != key}]})
      for key in ("section", "text", "cites", "kind", "test", "action")],
    json.dumps({"sentences": [item("x", "E3", test=5)]}),
    json.dumps({"sentences": [item("x", "E3", test="t" * 2001)]}),
    json.dumps({"sentences": [item("x", "E3", action="a" * 501)]}),
    json.dumps({"sentences": [item("x", "E3" + "0" * 19)]}),
    # anything outside ASCII plus basic typography: controls, invisibles, look-alikes
    *[json.dumps({"sentences": [item(f"Control{c}had 997 players.", "E3")]})
      for c in ("\n", "\x00", "\u200b", "\u202e", "\ud800", "\ue000", "\u034f", "\ufe0f",
                "\u2028", "\u1160", "\xa0", "\xb2", "e\u0301", "\uff23")],
    json.dumps({"sentences": [item("x", "E3", section="reasons", kind="hypothesis", test="a\nb")]}),
    json.dumps({"sentences": [item("x", "E3", action="ship\u200b")]}),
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


class Recorder:
    """Answers with canned text and keeps every request."""

    def __init__(self, *texts):
        self.inner, self.requests = ReplayProposer({"draft": list(texts)}), []

    def propose(self, request):
        self.requests.append(request.content[0]["text"])
        return self.inner.propose(request)


def test_the_repair_prompt_names_each_failure_with_its_sentence_and_the_blocker_rule():
    rec = Recorder({"sentences": [BAD]}, {"sentences": GOOD})
    draft_report(ledger(), rec)
    second = rec.requests[1]
    assert "sentence 0" in second and BAD["text"] in second and "V2" in second
    assert "V8" in second and "RES-001" in second


def test_a_hostile_answer_cannot_inflate_the_repair_prompt():
    big = {"sentences": [item("Control had 998 players. " + "y" * 1900, "E3")] * 200}
    rec = Recorder(big, {"sentences": GOOD})
    draft_report(ledger(), rec)
    assert len(rec.requests[1]) < 30_000


def test_a_blocker_mentioned_only_in_a_dropped_sentence_is_uncovered():
    lost = item("RES-001 saw 998 players.", "E3", "E4")
    result = draft_report(ledger(), ReplayProposer({"draft": [{"sentences": [lost]}] * 3}))
    assert result.kept == () and result.uncovered == ("RES-001",)


def reason(test, **extra):
    return item("Why.", "E3", section="reasons", kind="hypothesis", test=test, **extra)


def run_with(*sentences, repairs=2):
    replay = ReplayProposer({"draft": [{"sentences": [*GOOD, *sentences]}] * (repairs + 1)})
    return draft_report(ledger(), replay, repairs=repairs)


@pytest.mark.parametrize("test", ["Ship it.", "About 997 players.", "Roughly 4 days of data."])
def test_a_hypothesis_test_may_not_say_ship_or_approximate(test):
    assert [s.text for s, _ in run_with(reason(test)).dropped] == ["Why."]


@pytest.mark.parametrize(
    "test",
    ["Compare week-2 retention between arms.", "Check whether the redirect caused the mismatch.",
     "Check 997 players.", "Wait \u2013 then re-count\u2026"],
)  # fmt: skip
def test_a_hypothesis_test_is_a_plan_so_numbers_and_causes_and_typography_are_fine(test):
    assert run_with(reason(test)).complete


def test_the_whole_ascii_range_is_plain_text():
    drop = {ord(c): None for c in "~0123456789"}  # no numbers, no ~N
    ascii_text = "".join(map(chr, range(0x20, 0x7F))).translate(drop)
    assert run_with(item("Control had 997 players. " + ascii_text + " ~ ok", "E3")).complete


def test_a_stray_test_on_an_observation_is_not_checked():
    assert run_with(item("Control had 997 players.", "E3", test="Ship it.")).complete


def test_a_parse_failure_names_the_sentence_field_and_character():
    bad = {"sentences": [*GOOD, item("Control\u034fhad 997 players.", "E3")]}
    with pytest.raises(ProposerError, match=r"sentence 2: text contains U\+034F"):
        draft_report(ledger(), ReplayProposer({"draft": [bad]}), repairs=0)


def test_blocker_lines_survive_the_listing_cap():
    many = [item("Control had 998 players.", "E3")] * 40
    rec = Recorder({"sentences": many}, {"sentences": GOOD})
    draft_report(ledger(), rec)
    assert "V8" in rec.requests[1] and "and 11 more" in rec.requests[1]


@pytest.mark.parametrize(("sentences", "complete"), [(GOOD, True), ([*GOOD, BAD], False)])
def test_zero_repairs_means_one_attempt(sentences, complete):
    replay = ReplayProposer({"draft": [{"sentences": sentences}]})
    result = draft_report(ledger(), replay, repairs=0)
    assert result.complete is complete and result.repairs_used == 0


def test_a_negative_repair_count_is_refused():
    with pytest.raises(ValueError, match="repairs"):
        draft_report(ledger(), ReplayProposer({"draft": []}), repairs=-1)
