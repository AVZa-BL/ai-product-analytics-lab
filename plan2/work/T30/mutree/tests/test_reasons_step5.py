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
        "within_days": "14",
        "share_percent": "none",
        "duration_weeks": "none",
    },
}
LATER_WINDOW = {**ROLLBACK, "text": ROLLBACK["text"].replace("within 14", "within 28", 1)}
NO_TYPED_TEST = "D16 free text: check, predicts and expect"
ONE_CLAUSE = "D16 free text: the first clause names the event once"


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
        pytest.param({"cause_kind": "acquisition"}, "D16 cause kind", id="a-cause-of-another-kind"),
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
    ],
)
def test_a_free_text_action_has_no_typed_test_one_first_clause_and_only_frames_after_it(
    changes: dict[str, Any], why: str | None
) -> None:
    assert judged(FREE, changes, why) is None


def test_a_rival_that_fits_needs_the_installs_statement_in_the_sentence() -> None:
    made = fixture("noretention")
    (rival,) = next(held for held in made.gates.events if held.ev == "ev5").rivals
    fits = replace(rival, fit=replace(rival.fit, state="fits"))
    gates = replace(
        made.gates,
        events=tuple(
            replace(held, rivals=(fits,)) if held.ev == "ev5" else held
            for held in made.gates.events
        ),
    )
    stated = HOLDOUT["text"].replace("; other", "; iOS installs fell 49.40%; other")
    missing = []
    for text in (HOLDOUT["text"], stated):
        report = typed({**HOLDOUT, "text": text})
        found = check_reasons(report, made.ledger, made.closed, gates)
        missing.append(any(p.message.startswith("installs statement") for p in found))

    assert missing == [True, False]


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
        *ACT_MARKERS,
    ):
        assert fragment in system, fragment
