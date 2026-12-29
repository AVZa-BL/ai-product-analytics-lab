"""A product action beyond the rows of the rules: the shapes of its two forms, the typed fields,
the order rule on the kept set, and what the report prints beside it.

The rows of tests/data/rules/reasons.json hold the example sentences of the contract that the case
can type; each case here changes one thing in one of them and asserts the phrase that starts the
problem line, as a row does. Nothing needs a network, a key or a model.
"""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
from analyst_iv.proposers import ReplayProposer

from analyst_iv_diagnose.draft import ACT_MARKERS, DraftReport, Expect, build_request
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.parameters import K_WEEKS, PARAMETERS
from analyst_iv_diagnose.report import Diagnosis, render_markdown
from analyst_iv_diagnose.tables import data_needs_line
from analyst_iv_diagnose.verify import run_draft
from analyst_iv_diagnose.verify_gates import check_gates
from analyst_iv_diagnose.verify_reasons import check_reasons
from tests.recipes import LedgerRecipe, Put, apply
from tests.rules_harness import Fixture, fixture, id_of, refusal, run, typed
from tests.test_verify_gates import METRIC, gates_of, sentence

DATA = Path(__file__).parent / "data" / "rules"
REASONS = json.loads((DATA / "reasons.json").read_text())
HOLDOUT = next(row for row in REASONS if row["id"] == "D16-order" and row["ok"])
FREE = next(row for row in REASONS if row["id"] == "D16-free" and row["ok"])
READ = next(row for row in json.loads((DATA / "gates.json").read_text()) if row["id"] == "D16")
ROLLBACK = {
    "text": HOLDOUT["text"].replace(
        "Run a holdout of iOS 3.4 for 10% of new iOS players for 2 weeks",
        "Run a rollback of iOS 3.4 and read the move within 14 days",
    ),
    "cites": [*HOLDOUT["cites"][:-2], 'parameters|name="within_days"|stat="list"'],
    "check": "rollback",
    "expect": {
        **HOLDOUT["expect"],
        "relation": "inside_range",
        "within_days": "14",
        "share_percent": "none",
        "duration_weeks": "none",
    },
}
LATER_WINDOW = {**ROLLBACK, "text": ROLLBACK["text"].replace("within 14", "within 28", 1)}
NO_TYPED_TEST = "D16 free text: check, predicts and expect"
ONE_CLAUSE = "D16 free text: the first clause names the event once"
CITE_5 = "D16 condition 5: cite"


def judged(row: dict[str, Any], changes: dict[str, Any], why: str | None) -> str | None:
    """Why the row, changed, does not meet what it asserts: a Pass when `why` is None."""
    changed = {**row, **changes, "ok": why is None, "why": why or ""}
    return refusal(changed, run(changed))


@pytest.mark.parametrize(
    ("changes", "why"),
    [
        pytest.param(ROLLBACK, None, id="a-rollback-reads-the-move-within-days"),
        pytest.param(LATER_WINDOW, "D16 expect figure", id="a-window-the-support-line-lacks"),
        pytest.param(
            {"expect": {**HOLDOUT["expect"], "duration_weeks": "4"}},
            "D16 expect figure",
            id="a-duration-unlike-the-text",
        ),
        pytest.param(
            {"text": HOLDOUT["text"].replace("iOS 3.4", "iOS 3.2")},
            "D16 shape",
            id="another-event-than-the-declared-one",
        ),
        pytest.param(
            {"text": HOLDOUT["text"].replace("Run a holdout", "Run a ramp")},
            "D16 shape",
            id="another-check-than-the-typed-one",
        ),
        pytest.param(
            {"text": HOLDOUT["text"].replace(" for 10% of new iOS players", "")},
            "D16 shape",
            id="no-share",
        ),
        pytest.param(
            {"check": "ramp", "text": HOLDOUT["text"].replace("holdout", "ramp")},
            None,
            id="a-ramp-is-written-as-a-holdout-is",
        ),
        pytest.param(
            {"check": "experiment", "text": HOLDOUT["text"].replace("holdout", "experiment")},
            None,
            id="an-experiment-is-written-as-a-holdout-is",
        ),
        pytest.param(
            {"text": HOLDOUT["text"].replace("2 weeks;", "2 weeks and compare the groups;")},
            "D16 shape",
            id="the-shape-ends-where-its-statements-begin",
        ),
        pytest.param(
            {**ROLLBACK, "text": ROLLBACK["text"].replace("14 days;", "14 days and compare;")},
            "D16 shape",
            id="a-rollback-ends-where-its-statements-begin",
        ),
        pytest.param(
            {"text": HOLDOUT["text"].replace("new iOS players", "new iOS players that dislike it")},
            "D16 shape",
            id="a-story-in-the-scope-slot",
        ),
        pytest.param(
            {"text": HOLDOUT["text"].replace("new iOS players", "new Windows players")},
            "D16 shape",
            id="the-scope-of-another-segment",
        ),
        pytest.param(
            {"text": HOLDOUT["text"].replace("; the log", "; players leave it cold; the log")},
            "D16 typed test: a clause that is no frame or statement",
            id="a-clause-that-is-no-statement",
        ),
        pytest.param(
            {"expect": {**HOLDOUT["expect"], "metric": "none"}},
            "D16 expect metric",
            id="an-expectation-of-no-metric",
        ),
        pytest.param(
            {"expect": {**HOLDOUT["expect"], "segment": "platform=Android"}},
            "D16 expect segment",
            id="an-expectation-of-another-segment",
        ),
        pytest.param(
            {"expect": {**HOLDOUT["expect"], "relation": "inside_range"}},
            "D16 expect relation",
            id="a-holdout-reads-no-relation",
        ),
        pytest.param(
            {**ROLLBACK, "expect": {**ROLLBACK["expect"], "relation": "none"}},
            "D16 expect relation",
            id="a-rollback-reads-the-move-inside-the-range",
        ),
        pytest.param(
            {**ROLLBACK, "expect": {**ROLLBACK["expect"], "relation": "outside_range"}},
            "D16 expect relation",
            id="no-line-reads-outside-the-range",
        ),
        pytest.param(
            {"expect": {**HOLDOUT["expect"], "within_days": "14"}},
            "D16 expect within_days",
            id="a-holdout-reads-no-days",
        ),
        pytest.param(
            {**ROLLBACK, "expect": {**ROLLBACK["expect"], "share_percent": "10"}},
            "D16 expect share_percent",
            id="a-rollback-reads-no-share",
        ),
        pytest.param(
            {**ROLLBACK, "expect": {**ROLLBACK["expect"], "duration_weeks": "2"}},
            "D16 expect duration_weeks",
            id="a-rollback-reads-no-weeks",
        ),
        pytest.param(
            {"kind": "acts"}, "D16 a run_check is a hypothesis", id="a-run-check-is-a-hypothesis"
        ),
        pytest.param(
            {"cause_kind": "acquisition"}, "D16 cause kind", id="a-cause-of-another-kind"
        ),
        pytest.param({"event": "none"}, "D16 a product action declares an event", id="no-event"),
    ],
)
def test_a_typed_run_check_is_written_in_the_shape_of_its_check(
    changes: dict[str, Any], why: str | None
) -> None:
    assert judged(HOLDOUT, changes, why) is None


@pytest.mark.parametrize(
    ("changes", "why"),
    [
        pytest.param({"check": "holdout"}, NO_TYPED_TEST, id="check"),
        pytest.param({"predicts": "segment_holds_movement"}, NO_TYPED_TEST, id="predicts"),
        pytest.param({"expect": HOLDOUT["expect"]}, NO_TYPED_TEST, id="expect"),
        pytest.param(
            {"text": FREE["text"].replace("back the iOS 3.4 tutorial", "back the tutorial")},
            ONE_CLAUSE,
            id="the-first-clause-leaves-the-event-out",
        ),
        pytest.param(
            {"text": FREE["text"].replace("tutorial from", "tutorial of iOS 3.4 from")},
            ONE_CLAUSE,
            id="the-first-clause-names-it-twice",
        ),
        pytest.param(
            {"text": FREE["text"].replace("; the log may", "; the tutorial is poor; the log may")},
            "D16 free text: a clause that is no frame",
            id="a-clause-that-is-no-frame",
        ),
        pytest.param(
            {"text": FREE["text"].replace("the exposed group", "the issued group")},
            None,
            id="a-marker-is-a-word-not-a-part-of-one",
        ),
        pytest.param(
            {"text": FREE["text"].replace("Hold back the iOS 3.4", "Make the iOS 3.4")},
            "D16 free text: relative or purpose marker",
            id="a-marker-at-the-start-of-a-sentence",
        ),
        pytest.param(
            {"text": FREE["text"].replace("checked, and", "checked, so that a person acts, and")},
            "D16 free text: relative or purpose marker",
            id="a-marker-in-a-later-clause",
        ),
        pytest.param(
            {"cites": [cite for cite in FREE["cites"] if not cite.startswith("relation")]},
            "D13 the event's relation is not cited",
            id="no-entry-of-the-relation",
        ),
    ],
)
def test_a_free_text_action_has_no_typed_test_one_first_clause_and_only_frames_after_it(
    changes: dict[str, Any], why: str | None
) -> None:
    assert judged(FREE, changes, why) is None


# The checks that test each kind of event, as the cause table lists them.
TESTS = {
    "release": ("rollback", "holdout", "ramp", "experiment", "pause"),
    "experiment_ramp": ("rollback", "holdout", "ramp", "experiment"),
    "campaign": ("pause",),
}


@pytest.mark.parametrize(
    ("kind", "check"),
    [
        pytest.param(kind, check, id=f"{check}-of-a-{kind}")
        for kind in TESTS
        for check in TESTS["release"]
    ],
)
def test_a_product_check_tests_only_the_event_kinds_that_the_cause_table_lists(
    kind: str, check: str
) -> None:
    made = fixture("noretention")
    place = make("event", ev="ev5", stat="description")
    text = next(entry.text for entry in made.ledger if entry.location == place)
    put = Put(location=place, text=text.replace("| release |", f"| {kind} |"))
    ledger = apply(made.ledger, LedgerRecipe(put=(put,)), windows=made.windows)
    shaped = ROLLBACK if check in ("rollback", "pause") else HOLDOUT
    row = {
        **HOLDOUT,
        **shaped,
        "check": check,
        "cause_kind": "campaign" if kind == "campaign" else "release_content",
        "text": shaped["text"].replace(shaped["check"], check, 1),
    }
    report = typed(row)

    found = check_reasons(report, ledger, made.closed, made.gates)

    said = [f"{p.code} {p.message}" for p in found if p.where == report.sentences[-1].id]
    refused = [f"D16 the check {check} does not test a {kind}"]
    assert said == ([] if check in TESTS[kind] else refused)


def without(ending: str) -> list[str]:
    """The cites of the holdout row but the one that ends so."""
    return [cite for cite in HOLDOUT["cites"] if not cite.endswith(ending)]


@pytest.mark.parametrize(
    ("changes", "why"),
    [
        pytest.param({"cites": without('"overlaps"')}, CITE_5, id="no-overlaps"),
        pytest.param({"cites": without('"overlaps_in_scope"')}, CITE_5, id="no-in-scope"),
        pytest.param({"cites": without('"L"|stat="value"')}, CITE_5, id="no-L"),
        pytest.param({"cites": without('coverage|stat="caveat"')}, CITE_5, id="no-caveat"),
        pytest.param(
            {"cites": without('gate|ev="ev5"|stat="unread"')},
            "D16 the event's gate entry is not cited",
            id="no-gate-unread",
        ),
        pytest.param(
            {"text": HOLDOUT["text"].replace("2, 1 of them", "3, 1 of them")},
            "D16 condition 5: state",
            id="counts-that-the-cited-entries-do-not-print",
        ),
        pytest.param(
            {"text": HOLDOUT["text"].replace("partial window, ", "")},
            "D16 condition 6",
            id="the-first-unread-phrase-left-out",
        ),
    ],
)
def test_conditions_5_and_6_are_held_by_the_cites_and_the_words_of_the_sentence(
    changes: dict[str, Any], why: str
) -> None:
    assert judged(HOLDOUT, changes, why) is None


INSTALLS = (
    "; iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 "
    "days, first on 2026-11-23; other"
)


@pytest.mark.parametrize(
    ("row", "fit", "stated", "prior", "problems"),
    [
        pytest.param(HOLDOUT, "fits", False, True, ["installs statement"], id="fits-unstated"),
        pytest.param(HOLDOUT, "fits", True, True, [], id="fits-stated"),
        pytest.param(FREE, "fits", True, True, [], id="fits-stated-in-free-text"),
        pytest.param(HOLDOUT, "does_not_fit", False, False, [], id="does-not-fit-needs-nothing"),
    ],
)
def test_a_rival_that_fits_needs_the_installs_statement_and_one_that_does_not_needs_nothing(
    row: dict[str, Any], fit: str, stated: bool, prior: bool, problems: list[str]
) -> None:
    made = fixture("noretention")
    (rival,) = next(held for held in made.gates.events if held.ev == "ev5").rivals
    held = replace(rival, fit=replace(rival.fit, state=fit))
    gates = replace(
        made.gates,
        events=tuple(
            replace(gate, rivals=(held,)) if gate.ev == "ev5" else gate
            for gate in made.gates.events
        ),
    )
    text = row["text"].replace("; other", INSTALLS) if stated else row["text"]
    report = typed({**row, "text": text, "prior": row["prior"] if prior else []})

    found = check_reasons(report, made.ledger, made.closed, gates)

    assert [p.message.split(":")[0] for p in found if p.code == "D16"] == problems


def test_a_reason_that_reads_the_source_is_no_investigation_before_the_action() -> None:
    made = fixture("noretention")
    (action,) = typed({**HOLDOUT, "prior": []}).sentences
    reason = replace(
        action,
        id="S0",
        section="reasons",
        text="iOS acquisition is one hypothesis for the iOS fall.",
        kind="hypothesis",
        event=None,
        cause_kind="acquisition",
        predicts=None,
        check="read_source acquisition_calendar",
        action=None,
        expect=None,
    )

    report = DraftReport(sentences=(reason, action))
    found = check_reasons(report, made.ledger, made.closed, made.gates)

    assert [p.message[:11] for p in found if p.where == action.id and p.code == "D16"] == [
        "condition 7"
    ]


def written(made: Fixture, row: dict[str, Any]) -> dict[str, Any]:
    """One sentence as the model answers: the typed fields of the row and its cites as ids."""
    fields = ("section", "kind", "text", "metric", "windows", "segment", "event", "age")
    fields += ("cause_kind", "predicts", "check", "action")
    return {key: row[key] for key in fields} | {
        "cites": [id_of(made.ledger, cite) for cite in row["cites"]],
        "expect": row["expect"] or dict.fromkeys(HOLDOUT["expect"], "none"),
    }


def test_a_dropped_investigation_takes_the_action_that_rests_on_it_with_it() -> None:
    made = fixture("noretention")
    outcomes = {}
    for name, figure in (("kept", "12.07%"), ("dropped", "12.08%")):
        reading = {**READ, "text": READ["text"].replace("12.07%", figure)}
        answer = json.dumps({"sentences": [written(made, reading), written(made, HOLDOUT)]})
        outcome = run_draft(
            made.ledger, made.gates, made.closed, ReplayProposer({"draft": [answer]}), max_repairs=0
        )
        outcomes[name] = (
            [s.id for s in outcome.kept.sentences],
            [(d.sentence.id, sorted({p.code for p in d.problems})) for d in outcome.dropped],
        )

    assert outcomes["kept"] == (["S1", "S2"], [])
    assert outcomes["dropped"] == ([], [("S1", ["D2"]), ("S2", ["D16"])])


@pytest.mark.parametrize(
    ("text", "gates", "refused"),
    [
        pytest.param("iOS 3.4 precedes the onset of iOS by 4 days.", {"position": "within"}, True),
        pytest.param("iOS 3.4 precedes the onset of iOS by 4 days.", {"n": 3}, True),
        pytest.param("iOS 3.4 precedes the onset of iOS by 4 days.", {}, False),
        pytest.param("iOS 3.4 is one of 6 listed events.", {"position": "within"}, True),
        pytest.param("iOS 3.4 is dated 2026-11-19.", {"position": "within"}, False),
    ],
    ids=["f3-at-within", "f3-short-history", "f3-beyond-all", "f4-at-within", "f1-at-within"],
)
def test_an_event_frame_that_places_the_event_before_the_onset_needs_a_move_beyond_all(
    text: str, gates: dict[str, Any], refused: bool
) -> None:
    made = fixture("case")
    cite = make("event", ev="ev5", stat="description")
    held = sentence(text, [cite], made.ledger, section="where", event="ev5")

    found = check_gates(DraftReport(sentences=(held,)), made.ledger, gates_of(**gates))

    assert any(p.message.startswith("event frame needs beyond_all") for p in found) is refused


def printed_lines(made: Fixture, event: str) -> list[str]:
    expect = Expect(
        metric=METRIC,
        segment="platform=iOS",
        relation="outside_range",
        within_days="none",
        share_percent="10",
        duration_weeks="2",
    )
    cite = make("event", ev=event, stat="description")
    run_check = sentence(
        HOLDOUT["text"],
        [cite],
        made.ledger,
        kind="hypothesis",
        segment="platform=iOS",
        event=event,
        cause_kind="release_content",
        check="holdout",
        action="run_check",
        expect=expect,
    )
    diagnosis = Diagnosis(
        header=made.header,
        records=(),
        ledger=made.ledger,
        computed=None,
        gates=made.gates,
        closed=made.closed,
        kept=DraftReport(sentences=(run_check,)),
        dropped=(),
        questions=(),
        logs=(),
        parameters=PARAMETERS,
        no_model=False,
        replay_origin="hand-written",
    )
    return render_markdown(diagnosis).split("\n")


def test_a_run_check_of_an_open_event_is_followed_by_support_data_needs_and_gate_lines() -> None:
    lines = printed_lines(fixture("noretention"), "ev5")

    at = next(n for n, line in enumerate(lines) if line.startswith("  - support:"))
    assert lines[at] == (
        "  - support: Daily active players for platform=iOS is higher in the holdout than in the "
        "exposed group after 2 weeks, with 10% of the scope held out"
    )
    assert lines[at + 1] == data_needs_line("holdout")
    assert lines[at + 2] == "" and lines[at + 3].startswith("ev5 iOS 3.4 (release, scope")


def test_a_run_check_of_a_closed_event_prints_neither_support_nor_data_needs() -> None:
    lines = printed_lines(fixture("noretention"), "ev2")

    assert not [line for line in lines if line.startswith(("  - support:", "  - data needs:"))]


@pytest.mark.parametrize(
    ("check", "k_weeks", "line"),
    [
        *(
            pytest.param(
                check,
                weeks,
                f"  - data needs: a series of the scope for {7 * weeks} days before the action "
                "and the days after it",
                id=f"{check}-{weeks}",
            )
            for check in ("rollback", "pause")
            for weeks in (K_WEEKS, 2)
        ),
        *(
            pytest.param(
                check,
                K_WEEKS,
                "  - data needs: the exposed and the held-out counts of the scope, and the "
                "metric, per day",
                id=check,
            )
            for check in ("holdout", "ramp", "experiment")
        ),
    ],
)
def test_the_data_needs_line_is_written_from_the_typed_check(
    check: str, k_weeks: int, line: str
) -> None:
    assert data_needs_line(check, k_weeks=k_weeks) == line


def test_the_prompt_tells_the_shapes_the_order_and_the_markers_that_code_checks() -> None:
    made = fixture("noretention")
    system = build_request(made.ledger, made.gates, made.closed).system

    for fragment in (
        "Run a <check> of <event name> for <share>% of <scope> for <weeks> weeks",
        "Run a <check> of <event name> and read the move within <days> days",
        "the log may be incomplete",
        "an investigate sentence",
        "<scope> is `new <value> players`",
        "the relation inside_range for a rollback or a pause and none for any other check",
        *ACT_MARKERS,
    ):
        assert fragment in system, fragment
