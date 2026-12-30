"""D15 and D16: the reasons and the actions that the gates allow.

The rows of the rules that the case can type are in tests/data/rules/gates.json and are run by
test_rules.py. Here are the rules that need a log (the events are put into the ledger of the case)
or a state of the gates that the case does not reach, which is put into the gates by hand, and the
rules that the rows do not reach: each place of a typed field, each part of the cause table, the
boundaries of the text shape of a reason and of the actions. A sentence is built by hand, and
each case says one thing and asserts the phrase that starts the problem line, which is what a row
of the rules asserts.
"""

from __future__ import annotations

import functools
from collections.abc import Sequence
from dataclasses import replace
from typing import Any

import pytest

from analyst_iv_diagnose.draft import DraftReport, Expect
from analyst_iv_diagnose.gates import Gates, allowed_actions
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.verify_reasons import check_reasons
from tests.recipes import LedgerRecipe, Put, apply
from tests.rules_harness import fixture
from tests.test_verify_gates import METRIC, OWN_IOS, check_entry, gates_of, refused, sentence

IOS = "platform=iOS"
RANGE_POSITION = make("range", metric=METRIC, win="W1", seg="all", stat="position")
# The entry of the relation of ev5 that a sentence of that event cites (D13).
IN_WINDOW = make("relation", metric=METRIC, win="W1", seg=IOS, ev="ev5", stat="in_window")

# The log that the case does not hold: a release that mentions an SDK, another that does not, a
# holiday and a tracking change.
EV1 = "ev1 | 2026-11-02 | release | platform=Android | Android 3.1: new menu layout"
EV5 = "ev5 | 2026-11-19 | release | platform=iOS | iOS 3.4: new tutorial and SDK update"
EV6 = "ev6 | 2026-11-26 | holiday | country=US | US Thanksgiving: the Thanksgiving holiday"
EV8 = "ev8 | 2026-11-03 | tracking_change | Sessions are counted again"
LOG = tuple(
    Put(location=make("event", ev=text.split(" | ")[0], stat="description"), text=text)
    for text in (EV1, EV5, EV6, EV8)
)

REASON = {
    "section": "reasons",
    "kind": "hypothesis",
    "segment": IOS,
    "cause_kind": "acquisition",
    "predicts": "new_players_move_with_movement",
    "check": "read_source acquisition_calendar",
}
RELEASE = REASON | {
    "event": "ev5",
    "cause_kind": "release_content",
    "predicts": "segment_holds_movement",
    "check": "read_source release_notes",
}
SDK = REASON | {
    "event": "ev5",
    "cause_kind": "instrumentation",
    "predicts": None,
    "check": "instrumentation_audit sdk_changelog",
}
SPLIT = {
    "section": "recommendations",
    "kind": "describes",
    "segment": IOS,
    "action": "investigate",
    "check": "split_by platform",
}
INVESTIGATE = REASON | {"section": "recommendations", "action": "investigate"}
PLAIN = {"section": "recommendations", "kind": "describes"}
SHAPED = "Fewer new iOS players is one hypothesis for the iOS fall of -12.07%."


def framed(fields: dict[str, Any]) -> str:
    """The text of an investigation in the frame of D16, for the check of its fields."""
    verb, _, source = fields["check"].partition(" ")
    if verb == "split_by":
        return f"Split the change by {source}: iOS fell 12.07%."
    return f"Read the {(source or verb).replace('_', ' ')} for iOS: iOS fell 12.07%."


@functools.cache
def held() -> Ledger:
    case = fixture("case")
    return apply(case.ledger, LedgerRecipe(put=LOG), windows=case.windows)


def said(
    cites: Sequence[str], *, gates: Gates | None = None, text: str | None = None, **fields: Any
) -> list[str]:
    """The problems of one sentence typed by hand on the case with the log put in, as
    `code message` lines. An investigation with a check is written in its frame."""
    ledger = held()
    if text is None:
        text = (
            framed(fields) if fields.get("action") == "investigate" and fields["check"] else SHAPED
        )
    report = DraftReport(sentences=(sentence(text, cites, ledger, **fields),))
    found = check_reasons(report, ledger, fixture("case").closed, gates or gates_of())
    return [f"{problem.code} {problem.message}" for problem in found]


def d16(found: list[str], phrase: str | None) -> bool:
    """Whether the D16 lines are the one that starts with the phrase, or none for no phrase."""
    lines = [line for line in found if line.startswith("D16")]
    return lines == [] if phrase is None else len(lines) == 1 and lines[0].startswith(phrase)


@pytest.mark.parametrize(
    ("fields", "phrase"),
    [
        pytest.param(REASON, None, id="an-acquisition-declares-no-event"),
        pytest.param(RELEASE, None, id="a-release-reads-its-notes"),
        pytest.param(SDK, None, id="an-event-with-an-sdk-admits-an-instrumentation-hypothesis"),
        pytest.param(
            SDK | {"event": "ev8"}, None, id="a-tracking-change-is-an-instrumentation-event"
        ),
        pytest.param(
            SDK | {"event": "ev1"},
            "D15 instrumentation needs",
            id="an-event-without-an-instrumentation-word-does-not",
        ),
        pytest.param(
            SDK | {"event": None}, "D15 instrumentation needs", id="instrumentation-with-no-event"
        ),
        pytest.param(
            REASON | {"check": None},
            "D15 a hypothesis needs a check",
            id="a-hypothesis-has-a-check",
        ),
        pytest.param(
            RELEASE | {"check": "holdout"},
            "D15 product check in reasons",
            id="a-product-test-is-no-reason",
        ),
        pytest.param(
            INVESTIGATE | {"check": "rollback"},
            "D15 product check in an investigation",
            id="a-product-test-is-no-investigation",
        ),
        pytest.param(
            REASON | {"cause_kind": None},
            "D15 a hypothesis needs a cause kind",
            id="a-hypothesis-has-a-cause-kind",
        ),
        pytest.param(
            RELEASE | {"predicts": "new_players_move_with_movement"},
            "D15 predicts new_players_move_with_movement is not allowed for cause kind",
            id="a-prediction-that-the-cause-kind-does-not-allow",
        ),
        pytest.param(
            REASON | {"predicts": None}, None, id="no-prediction-is-allowed-for-every-cause-kind"
        ),
        pytest.param(
            REASON | {"check": "read_source release_notes"},
            "D15 check read_source release_notes is not an investigation of cause kind",
            id="a-source-of-another-cause-kind",
        ),
        pytest.param(
            SDK | {"check": "break_location_by_age"},
            "D15 check break_location_by_age is not an investigation of cause kind",
            id="an-instrumentation-hypothesis-has-no-break-location",
        ),
        pytest.param(
            REASON | {"event": "ev6", "cause_kind": "holiday", "check": "split_by country"},
            "D15 check split_by country is not an investigation of cause kind",
            id="a-holiday-is-not-split",
        ),
        pytest.param(
            SDK | {"check": "instrumentation_audit holiday_calendar"},
            "D15 check instrumentation_audit holiday_calendar is not an investigation",
            id="an-audit-of-a-source-that-is-not-audited",
        ),
        pytest.param(
            REASON | {"event": "ev5"},
            "D15 acquisition declares no event",
            id="an-acquisition-with-an-event",
        ),
        pytest.param(
            RELEASE | {"event": None},
            "D15 cause kind release_content declares an event",
            id="a-release-without-an-event",
        ),
        pytest.param(
            RELEASE | {"event": "ev6"},
            "D15 cause kind release_content does not match the event ev6",
            id="an-event-of-another-cause-kind",
        ),
    ],
)
def test_a_reason_is_typed_as_the_cause_table_says(
    fields: dict[str, Any], phrase: str | None
) -> None:
    found = said([OWN_IOS, IN_WINDOW], **fields)

    assert refused(found, phrase) if phrase else found == []


@pytest.mark.parametrize(
    ("text", "phrase"),
    [
        pytest.param(
            "A change in the iOS 3.4 tutorial is one hypothesis for the change of -2.08 pp in D1 "
            "retention of installs.",
            None,
            id="a-version-and-a-decimal-are-no-end-of-a-sentence",
        ),
        pytest.param(
            "Fewer new iOS players is one hypothesis for the fall from 21,310 to 18,740 players.",
            None,
            id="a-thousands-comma-is-no-clause",
        ),
        pytest.param(f" {SHAPED} \n", None, id="white-space-around-the-sentence-is-no-text"),
        pytest.param(SHAPED.removesuffix("."), "D15 shape", id="no-full-stop"),
        pytest.param(SHAPED.replace("%.", "%; it is the best one."), "D15 shape", id="a-semicolon"),
        pytest.param(SHAPED.replace(" of ", ": "), "D15 shape", id="a-colon"),
        pytest.param(SHAPED + " It is the best one.", "D15 shape", id="a-second-sentence"),
        pytest.param(
            SHAPED.replace("players", "players, the best one,"),
            "D15 shape",
            id="a-clause-in-the-subject",
        ),
        pytest.param(
            "Fewer new iOS players is one hypothesis for  .", "D15 shape", id="a-blank-object"
        ),
        pytest.param(
            SHAPED.replace("%.", " is one hypothesis for it."), "D15 shape", id="a-second-frame"
        ),
    ],
)
def test_a_reasons_sentence_is_a_subject_the_frame_an_object_and_a_full_stop(
    text: str, phrase: str | None
) -> None:
    found = said([OWN_IOS], text=text, **REASON)

    assert refused(found, phrase) if phrase else found == []


@pytest.mark.parametrize(
    ("fields", "placed"),
    [
        pytest.param(SPLIT, False, id="a-split-by-investigation"),
        pytest.param(SPLIT | {"check": "rollback"}, True, id="a-product-test-in-an-investigation"),
        pytest.param(SPLIT | {"action": None}, True, id="a-split-by-without-an-investigation"),
        pytest.param(
            SPLIT | {"predicts": "segment_holds_movement"}, True, id="a-prediction-in-a-description"
        ),
        pytest.param(
            {"section": "where", "kind": "accounts", "predicts": "segment_holds_movement"},
            True,
            id="a-prediction-in-an-account",
        ),
        pytest.param(
            {"section": "where", "kind": "describes", "cause_kind": "acquisition"},
            True,
            id="a-cause-kind-in-a-description",
        ),
        pytest.param(REASON, False, id="all-three-in-a-hypothesis"),
        pytest.param(
            {"kind": "acts", "action": "product_action", "cause_kind": "release_content"},
            False,
            id="a-cause-kind-in-an-action",
        ),
    ],
)
def test_a_typed_field_stands_only_in_its_place(fields: dict[str, Any], placed: bool) -> None:
    found = said([OWN_IOS], **fields)

    assert refused(found, "D15 placement") is placed


@pytest.mark.parametrize(
    ("action", "gate", "cites", "fields", "allowed"),
    [
        pytest.param(
            "monitor",
            {"position": "within"},
            [RANGE_POSITION],
            {},
            True,
            id="monitor-within",
        ),
        pytest.param("monitor", {}, [RANGE_POSITION], {}, False, id="no-monitor-beyond-all"),
        pytest.param(
            "fix_tracking",
            {"failed": ("rows_complete",)},
            [check_entry("rows_complete")],
            {},
            True,
            id="fix-tracking-after-a-failed-check",
        ),
        pytest.param(
            "fix_tracking",
            {},
            [check_entry("rows_complete")],
            {},
            False,
            id="no-fix-tracking-when-no-check-failed",
        ),
        pytest.param("investigate", {}, [OWN_IOS], SPLIT, True, id="investigate-beyond-all"),
        pytest.param(
            "investigate",
            {"position": "within"},
            [OWN_IOS],
            SPLIT,
            False,
            id="no-investigation-within",
        ),
        pytest.param(
            "run_check",
            {"offered": False},
            [OWN_IOS],
            RELEASE | {"check": "holdout", "section": "recommendations"},
            False,
            id="no-product-test-while-no-event-is-open",
        ),
    ],
)
def test_only_the_actions_that_the_gates_allow_are_taken(
    action: str, gate: dict[str, Any], cites: list[str], fields: dict[str, Any], allowed: bool
) -> None:
    gates = gates_of(**{key: value for key, value in gate.items() if key != "offered"})
    if not gate.get("offered", True):  # the case has ev5 open: shut every event
        gates = replace(gates, events=tuple(replace(e, open=False) for e in gates.events))
        gates = replace(gates, actions=allowed_actions(gates))
    found = said(cites, gates=gates, **(fields | {"action": action}))

    assert refused(found, f"D16 action {action} is not allowed") is not allowed


@pytest.mark.parametrize(
    ("fields", "failed", "phrase"),
    [
        pytest.param(SPLIT, (), None, id="a-split-by-is-a-description"),
        pytest.param(
            SPLIT | {"cause_kind": "acquisition"},
            (),
            "D16 a split_by investigation is kind describes",
            id="a-split-by-with-a-cause-kind",
        ),
        pytest.param(
            INVESTIGATE | {"check": "split_by platform"},
            (),
            "D16 a split_by investigation is kind describes",
            id="a-split-by-that-is-a-hypothesis",
        ),
        pytest.param(
            INVESTIGATE | {"check": "split_by platform", "cause_kind": None, "predicts": None},
            (),
            "D16 a split_by investigation is kind describes",
            id="a-split-by-that-is-a-hypothesis-with-no-cause-kind",
        ),
        pytest.param(
            SPLIT | {"predicts": "segment_holds_movement"},
            (),
            "D16 a split_by investigation is kind describes",
            id="a-split-by-with-a-prediction",
        ),
        pytest.param(INVESTIGATE, (), None, id="a-read-source-is-a-hypothesis"),
        pytest.param(
            SPLIT | {"check": "read_source acquisition_calendar"},
            (),
            "D16 an investigation that is not a split_by is a hypothesis",
            id="a-read-source-that-is-a-description",
        ),
        pytest.param(
            SPLIT | {"check": None},
            (),
            "D16 an investigation that is not a split_by is a hypothesis",
            id="an-investigation-with-no-check",
        ),
        pytest.param(
            SPLIT,
            ("definition_or_tracking_change",),
            "D16 after a failed definition_or_tracking_change only",
            id="no-split-by-after-a-changed-definition",
        ),
        pytest.param(
            INVESTIGATE | {"check": "break_location_by_age"},
            ("definition_or_tracking_change",),
            "D16 after a failed definition_or_tracking_change only",
            id="no-break-location-after-a-changed-definition",
        ),
        pytest.param(
            INVESTIGATE, ("definition_or_tracking_change",), None, id="a-read-source-is-still-read"
        ),
        pytest.param(
            SDK | {"section": "recommendations", "action": "investigate"},
            ("definition_or_tracking_change",),
            None,
            id="an-audit-is-still-run",
        ),
    ],
)
def test_an_investigation_is_typed_as_a_split_by_or_as_a_hypothesis(
    fields: dict[str, Any], failed: tuple[str, ...], phrase: str | None
) -> None:
    found = said([OWN_IOS], gates=gates_of(failed=failed), **fields)

    assert d16(found, phrase)


EXPECTATION = Expect(
    metric=METRIC,
    segment="all",
    relation="none",
    within_days="none",
    share_percent="none",
    duration_weeks="none",
)


@pytest.mark.parametrize(
    ("action", "fields", "typed"),
    [
        pytest.param("provide_data", {}, False, id="provide-data-with-no-typed-field"),
        *(
            pytest.param(action, {"cause_kind": "acquisition"}, True, id=f"{action}-with-a-cause")
            for action in ("provide_data", "rerun_when_complete", "fix_tracking", "monitor")
        ),
        pytest.param(
            "provide_data", {"expect": EXPECTATION}, True, id="provide-data-with-an-expectation"
        ),
    ],
)
def test_an_action_that_mends_or_asks_takes_no_cause_kind_and_no_expectation(
    action: str, fields: dict[str, Any], typed: bool
) -> None:
    found = said([OWN_IOS], **(PLAIN | fields | {"action": action}))

    assert refused(found, f"D16 the typed fields of {action} are none") is typed


def test_a_problem_names_the_sentence_that_has_it() -> None:
    ledger = held()
    clean = sentence(framed(SPLIT), [OWN_IOS], ledger, id="S1", **SPLIT)
    faulty = sentence("x", [OWN_IOS], ledger, id="S2", **(SPLIT | {"check": "rollback"}))

    found = check_reasons(
        DraftReport(sentences=(clean, faulty)), ledger, fixture("case").closed, gates_of()
    )

    assert {problem.where for problem in found} == {"S2"}
    assert {problem.code for problem in found} == {"D15", "D16"}
