## Task T27 — The log in the pipeline: events, relations, coverage and the log blockers

**Why.** The change log is read and its events are related to the onsets (T26), but nothing in a run calls those functions: the run still prints no events, the data check for a definition or tracking change cannot fail, the premise cannot name the logged cause, and the Not shown section still says that no log was given. This task wires the log into the run: the four families `event`, `relation`, `candidates` and `coverage` enter the ledger after the premise, the range of each series that an event's scope names enters with them (so the looks count those series too), the premise reads its cause event from the log, the check `definition_or_tracking_change` fails when such a row meets the windows, five blockers are given by what the entries say, and the page prints the log as a table under the section What coincides. It adds to the rule files the 11 example sentences of the contract that cite these entries (4 that pass and 7 that fail) and two rows of the battery (contract 2.6, 3.4, 3.5, 4.3, 4.9, 4.10, 4.11, 6, 8.7, 9.4, 9.5, 10 and design 12 step 5). The risk is high because a run that has a log must still give the ids that a run without one gives to everything before the first series range, a relation must be withheld exactly when its check failed, an onset must be searched in the direction of the headline's change, and text from the log reaches the page. So the tests give every reference value of the case and every edge of the check and of each blocker its own row, and they run the page through the command line.

**Files.**
- Create: `analyst-iv-diagnose/tests/test_log_pipeline.py`, `analyst-iv-diagnose/tests/data/rules/events.json`
- Modify: `analyst-iv-diagnose/src/analyst_iv_diagnose/quality.py`, `analyst-iv-diagnose/src/analyst_iv_diagnose/computed_table.py`, `analyst-iv-diagnose/src/analyst_iv_diagnose/gates.py`, `analyst-iv-diagnose/src/analyst_iv_diagnose/diagnose.py`, `analyst-iv-diagnose/src/analyst_iv_diagnose/tables.py`, `analyst-iv-diagnose/src/analyst_iv_diagnose/report.py`, `analyst-iv-diagnose/src/analyst_iv_diagnose/cli.py`, `analyst-iv-diagnose/tests/test_report_sections.py`, `analyst-iv-diagnose/tests/test_rank.py`, `analyst-iv-diagnose/tests/test_verify_claims.py`

**Depends on.** T11, T15, T17, T24, T25, T26

### Step 1 — write the failing tests

`tests/test_log_pipeline.py` holds 17 tests of 82 rows (a row is one case of a parametrized test, and a test with no parameters is one row) and `tests/data/rules/events.json` 13 rows, which `tests/test_rules.py` runs. Every test runs on the synthetic case's files, on the case with a row added or the whole log replaced, or on the case's own ledger edited. No model is called and nothing needs the network or a key. The reference values come from the contract and from a sum of the case's table made apart from the code; the expected text of each blocker and of the events table is typed in the test.

| Test | Guards | Missed without it |
| --- | --- | --- |
| `test_the_log_of_the_case_gives_the_figures_of_the_contract` (38 rows) | The case's entries: the description of a point event and of the campaign interval, the start and end of the campaign, ev5's relation (series, onset 2026-11-23, both lags 4, in window, scope share 107.5 and base share 71.2, moved, 2 overlaps and 1 in scope), ev2's lag 46 and overlaps, ev3's lag from the end, ev6's lag -1 and not in window, the Android event with no onset and a scope that did not move, the candidates of iOS (2 listed, 1 whose scope moved, none on the onset day, at least 2 events on 11 of 14 days) and of the total, the coverage and its caveat, the looks (m 4, k 2), the premise's cause event `ev5`, the check counts (0 failed, 4 not checkable) and the check's state text. | A figure read on the wrong series or window, a premise that does not read the log, looks that count the total's range only, or a data check that is not given the log. |
| `test_a_run_without_the_log_says_so_and_has_none_of_its_entries` (1 row) | With no log: no `event`, `relation`, `candidates` or `coverage` entry, the check says no log was given, the blocker `no_change_log` and 2 looks. | Entries made up for a run that has no log, or a log that is read as empty. |
| `test_an_event_with_no_onset_date_has_only_the_scope_entries_and_a_small_share_is_withheld` (1 row) | The Android event: onset none, not in window, the base share and `scope_moved` given, the scope share an entry with no text (withheld), no lag and no overlap entries. | A lag or an overlap count for an event with no date to count from, or a share under its floor that is printed. |
| `test_the_log_adds_entries_after_the_total_and_leaves_the_earlier_ids_as_they_were` (1 row) | The first range entry of a series that an event names comes after the last range entry of the total, and every entry before it has the id and location that the run without the log gives it. | A replay recorded without a log citing other ids once a log is given. |
| `test_a_failed_check_withholds_the_relations_and_never_the_events_or_the_coverage` (1 row) | On the data whose current window is partial: every `relation` and `candidates` entry is withheld, no `event` or `coverage` entry is, and the table says `withheld` in the cells of the relation, the level and the chance count. | A relation printed from a window that a check refused, or an event hidden because the movement is. |
| `test_the_check_fails_only_for_a_definition_or_tracking_change_that_meets_the_windows` (9 rows) | No log, an empty log, a release, a tracking change a day before the base window, on its first day, a definition change on the current window's last day and a day after it, and intervals that end on the base window's first day and the day before it: the state, the reason that names the id, the kind and the dates, no withheld family, and the action `fix_tracking` only for the failed ones. | A boundary off by a day, a release that breaks the series, or a reason that does not name the row. |
| `test_the_case_log_gives_its_coverage_and_the_overlaps_of_the_events_with_an_onset` (1 row) | The case's blockers of the log: the coverage caveat, which is the log's own `CAVEAT` with its count and its two dates filled in, and the overlaps of ev2, ev3, ev5 and ev6 with their counts, no `no_change_log`, and the closed set of events `ev1` to `ev6` and none offered. | A blocker with a wrong count, one for an event with no overlap, a log that still says it is missing, or the caveat of the blocker and that of the log table worded two ways. |
| `test_one_other_event_near_the_onset_is_an_overlap` (1 row) | A log of two events a week apart: each has 1 other event near the onset and the blocker is given for both. | A blocker that needs more than one other event. |
| `test_a_retention_headline_has_no_relations_by_the_header_alone` (1 row) | A header whose headline is retention gives `relations_not_computed` through the blockers alone, since no run reaches it yet. | A retention headline that is given relations. |
| `test_an_experiment_ramp_in_the_candidate_window_is_a_blocker` (3 rows) | A ramp on iOS three days before the onset gives `experiment_ramp_overlaps`; a ramp in September and a release in the window do not. | A ramp blocker for every ramp of the log, or for any kind in the window. |
| `test_an_onset_that_is_not_located_is_a_blocker_for_the_series_an_event_is_read_on` (3 rows) | With the onset of iOS, of the total and of `country=US` edited to `not_located`: a blocker for iOS and for the total (named `the total`), none for a series that no event reads. | A blocker for a series nobody reads, or one that names the total `all`. |
| `test_a_log_with_a_headline_that_has_no_relations_says_so_and_prints_every_event_unread` (2 rows) | A ratio headline and a day pair: `relations_not_computed` and the coverage, no `relation` or `candidates` entry, and each row of the events table ends `scope not checkable` and `n/a`. | Relations for a headline that has none, or a table that invents a level. |
| `test_a_headline_within_the_usual_range_has_no_relations_and_still_lists_its_events` (1 row) | The case with its windows moved three weeks back: the headline is `within`, there is no relation or candidates entry, only the coverage blocker, and the six events are listed unread. | Relations read for a headline that is not beyond all earlier changes. |
| `test_the_events_table_has_a_row_for_each_event_with_its_level_and_the_chance_count` (1 row) | The whole table typed out: its 14 heads, the six rows (two lags, level 1 for ev5 only, the chance count `11 of 14 days had 2 or more listed events in the 14 days up to them`, `no onset date` for Android) and the caveat after a blank line. | A column in the wrong order, a level that needs one condition only, or a count that names the wrong figure. |
| `test_a_row_with_an_end_and_a_share_keeps_them_and_a_bar_in_its_text` (1 row) | A row with an end, a rollout share and a bar with no spaces (`a\|b`) in its text: both are entries (and ev5, which gives neither, has none), the date cell shows the interval, and the name cell holds the whole text with its bar escaped. | An end or a share that is written for every event, or a name cut at its first bar. |
| `test_text_from_the_log_cannot_make_structure_in_the_events_table` (15 rows) | Each hostile text of the report tests, as the name and as a scope value, makes the same lines, marks and links as a plain one and no invisible or blank-looking character. | A log that makes a heading, a link or an invisible character on the page. |
| `test_the_command_reads_the_log_and_prints_it_under_what_coincides` (2 rows) | With `--changelog` the page has What coincides between Where and Not shown, the table equals the events table, the looks line says 2 of 4 and Not shown holds `log_coverage`; without it the section and its table are not there, the looks line says 1 of 2 and Not shown holds `no_change_log`. | A flag that is not read, or a log printed in the wrong place. |

The 13 rows of `tests/data/rules/events.json` are sentences that cite the new entries: the size of the log in the conclusions, an event's name and date (one that passes and one with a figure that the entry does not hold), the absence form against the campaign data, a causal word in a hypothesis and in a recommendation, a confidence word, a time word, an event of the closed set, the words that agree or disagree with the brief, and the battery's two rows (a cite that is withheld and a quantity that is spelled out).

<!-- file: analyst-iv-diagnose/tests/test_log_pipeline.py -->
```python
"""The change log in the pipeline: the entries it adds, the data check it makes live, the blockers
it gives, what is printed and what a flag does.

The case is the fixture. Its figures are those of the stand-in script of the generator
(tests/case/case_numbers.py: onsets, lags, overlaps and the chance count) and of the contract's
reference values; the stand-in does not run here. The sentences of the contract that cite these
entries are the rows of tests/data/rules/events.json, which test_rules.py runs. Nothing here needs a
network, a key or a model.
"""

from __future__ import annotations

import functools
import unicodedata
from dataclasses import replace
from datetime import date

import pytest

from analyst_iv_diagnose import events as log
from analyst_iv_diagnose import tables
from analyst_iv_diagnose.cli import main
from analyst_iv_diagnose.computed_table import Computed, facts
from analyst_iv_diagnose.diagnose import DiagnoseRequest, Prepared, prepare
from analyst_iv_diagnose.gates import compute_gates
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.locations import family_of, make, parse
from analyst_iv_diagnose.premise import PremiseQuotes
from analyst_iv_diagnose.quality import run_checks
from analyst_iv_diagnose.readers.changelog import Event, Scope
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from tests import recipes
from tests.case_data import DAY_PAIR_FLAGS, edited, file_set
from tests.test_ratio_pipeline import D1, RATIO_HEADER
from tests.test_report import BLANK_LOOKING, HOSTILE, INVISIBLE, headings, section, shape

M = "Daily active players"
LOG_CODES = (
    "relations_not_computed",
    "onset_not_located",
    "log_coverage",
    "overlaps",
    "experiment_ramp_overlaps",
)
# The brief of the case as the premise step quotes it.
QUOTES = PremiseQuotes(
    size="fell 8% week over week",
    direction="fell 8% week over week",
    segment="iOS looks worst",
    cause="the new tutorial that shipped in iOS 3.4 caused it",
    other_metric="D1 retention also looks down",
    paragraph_of=dict.fromkeys(("size", "direction", "segment", "cause", "other_metric"), 2),
)
CAVEAT = log.CAVEAT.replace("<N>", "6").replace("<D1>", "2026-09-17").replace("<D2>", "2026-11-26")
CHANCE = "11 of 14 days had 2 or more listed events in the 14 days up to them"


def ask(files, *, log=True, current=None, base=None):
    roles = ("header", "breakdown", "brief", *(("changelog",) if log else ()))
    return DiagnoseRequest(
        paths={role: files[role] for role in roles},
        current=current,
        base=base,
        no_model=True,
        max_repairs=DEFAULT_MAX_REPAIRS,
    )


@functools.cache
def case(log=True) -> Prepared:
    return prepare(ask(file_set("A"), log=log), QUOTES)


def relation(seg, ev, stat):
    return make("relation", metric=M, win="W1", seg=seg, ev=ev, stat=stat)


def candidates(seg, stat):
    return make("candidates", win="W1", seg=seg, stat=stat)


def texts(ledger: Ledger) -> dict[str, str]:
    return {entry.location: entry.text for entry in ledger}


def event(kind, start, end=None, *, name="Ev: a change", scope=()):
    first = date.fromisoformat(start)
    return Event(
        id="ev1",
        start=first,
        end=date.fromisoformat(end) if end else first,
        end_given=end is not None,
        kind=kind,
        scope=Scope(pairs=scope),
        rollout_share=None,
        text=name,
        name=name,
    )


def with_row(tmp_path, row):
    """The files of set A with one more row in the log."""
    return edited(file_set("A"), "changelog", lambda text: f"{text.rstrip()}\n{row}\n", tmp_path)


def log_blockers(prepared: Prepared) -> list[tuple[str, str, str]]:
    assert prepared.gates is not None
    return [(b.code, b.where, b.text) for b in prepared.gates.blockers if b.code in LOG_CODES]


# ----------------------------------------------------------------------------- the entries


@pytest.mark.parametrize(
    ("location", "text"),
    [
        pytest.param(
            make("event", ev="ev5", stat="description"),
            "ev5 | 2026-11-19 | release | platform=iOS | iOS 3.4: new tutorial and SDK update",
            id="description",
        ),
        pytest.param(make("event", ev="ev3", stat="start"), "2026-10-22", id="start"),
        pytest.param(
            make("event", ev="ev3", stat="description"),
            "ev3 | 2026-10-22..2026-11-02 | campaign | all | Halloween event",
            id="description-of-an-interval",
        ),
        pytest.param(make("event", ev="ev3", stat="end"), "2026-11-02", id="end"),
        pytest.param(relation("platform=iOS", "ev5", "onset_series"), "platform=iOS", id="series"),
        pytest.param(relation("platform=iOS", "ev5", "onset"), "2026-11-23", id="onset"),
        pytest.param(relation("platform=iOS", "ev5", "lag_start"), "4", id="lag-start"),
        pytest.param(relation("platform=iOS", "ev5", "lag_end"), "4", id="lag-end"),
        pytest.param(relation("platform=iOS", "ev5", "in_window"), "yes", id="in-window"),
        pytest.param(relation("platform=iOS", "ev5", "scope_share"), "107.5", id="share"),
        pytest.param(relation("platform=iOS", "ev5", "scope_share_base"), "71.2", id="base-share"),
        pytest.param(relation("platform=iOS", "ev5", "scope_moved"), "yes", id="moved"),
        pytest.param(relation("platform=iOS", "ev5", "overlaps"), "2", id="overlaps"),
        pytest.param(relation("platform=iOS", "ev5", "overlaps_in_scope"), "1", id="in-scope"),
        pytest.param(relation("platform=iOS", "ev2", "lag_start"), "46", id="an-old-release"),
        pytest.param(relation("platform=iOS", "ev2", "overlaps"), "3", id="its-overlaps"),
        pytest.param(relation("platform=iOS", "ev2", "overlaps_in_scope"), "2", id="its-scope"),
        pytest.param(relation("all", "ev3", "lag_end"), "23", id="an-interval-lags-twice"),
        pytest.param(relation("all", "ev6", "lag_start"), "-1", id="after-the-onset"),
        pytest.param(relation("all", "ev6", "in_window"), "no", id="not-in-the-window"),
        pytest.param(relation("platform=Android", "ev4", "onset"), "none", id="no-onset"),
        pytest.param(relation("platform=Android", "ev4", "scope_moved"), "no", id="other-way"),
        pytest.param(candidates("platform=iOS", "n_in_L"), "2", id="listed-in-L"),
        pytest.param(candidates("platform=iOS", "n_window_scope"), "1", id="moved-in-L"),
        pytest.param(candidates("platform=iOS", "n_on_onset_day"), "0", id="on-the-onset-day"),
        pytest.param(candidates("platform=iOS", "n_days_at_least"), "11", id="chance"),
        pytest.param(candidates("platform=iOS", "n_days_checked"), "14", id="days-checked"),
        pytest.param(candidates("all", "n_in_L"), "2", id="the-total-has-candidates-too"),
        pytest.param(make("coverage", stat="events_listed"), "6", id="events-listed"),
        pytest.param(make("coverage", stat="first_date"), "2026-09-17", id="first-date"),
        pytest.param(make("coverage", stat="last_date"), "2026-11-26", id="last-date"),
        pytest.param(make("coverage", stat="caveat"), CAVEAT, id="caveat"),
        pytest.param(make("looks", stat="m"), "4", id="looks-m"),
        pytest.param(make("looks", stat="k"), "2", id="looks-k"),
        pytest.param(make("premise", stat="cause_event"), "ev5", id="the-named-cause"),
        pytest.param(make("check", name="(all)", stat="n_failed"), "0", id="checks-failed"),
        pytest.param(make("check", name="(all)", stat="n_not_checkable"), "4", id="checks-open"),
        pytest.param(
            make("check", name="definition_or_tracking_change", stat="state"),
            "not_checkable: the change log holds no such row that meets the windows; the log may"
            " be incomplete; checkable with: a definition_change or tracking_change row in the"
            " change log",
            id="a-log-without-the-row",
        ),
    ],
)
def test_the_log_of_the_case_gives_the_figures_of_the_contract(location, text):
    assert texts(case().ledger)[location] == text


def test_a_run_without_the_log_says_so_and_has_none_of_its_entries():
    ledger = case(log=False).ledger

    assert not {family_of(e.location) for e in ledger} & {
        "event",
        "relation",
        "candidates",
        "coverage",
    }
    assert texts(ledger)[make("check", name="definition_or_tracking_change", stat="state")] == (
        "not_checkable: no change log was given; checkable with: a definition_change or"
        " tracking_change row in the change log"
    )
    assert texts(ledger)[make("looks", stat="m")] == "2"


def test_an_event_with_no_onset_date_has_only_the_scope_entries_and_a_small_share_is_withheld():
    ledger = case().ledger
    stats = {
        parse(e.location).keys["stat"]
        for e in ledger
        if family_of(e.location) == "relation" and parse(e.location).keys["ev"] == "ev4"
    }
    (share,) = [
        e for e in ledger if e.location == relation("platform=Android", "ev4", "scope_share")
    ]

    assert stats == {
        "onset_series",
        "onset",
        "in_window",
        "scope_share",
        "scope_share_base",
        "scope_moved",
    }
    assert (share.text, share.withheld) == ("", True)


def test_the_log_adds_entries_after_the_total_and_leaves_the_earlier_ids_as_they_were():
    with_log, without = case().ledger, case(log=False).ledger
    ranges = [
        (n, parse(e.location).keys["seg"])
        for n, e in enumerate(with_log)
        if family_of(e.location) == "range"
    ]
    first_scope_range = next(n for n, seg in ranges if seg != "all")
    last_total_range = max(n for n, seg in ranges if seg == "all")

    assert first_scope_range > last_total_range
    assert [(e.id, e.location) for e in with_log][:first_scope_range] == [
        (e.id, e.location) for e in without
    ][:first_scope_range]


def test_a_failed_check_withholds_the_relations_and_never_the_events_or_the_coverage():
    data = recipes.DATA["partial_failed"]()
    ledger = prepare(ask(data.files)).ledger

    held = {
        family: {e.withheld for e in ledger if family_of(e.location) == family}
        for family in ("event", "relation", "candidates", "coverage")
    }
    row = next(line for line in tables.events_table(ledger) if line.startswith("| ev5 "))

    assert held == {"event": {False}, "relation": {True}, "candidates": {True}, "coverage": {False}}
    assert row.endswith(" | withheld (check failed: partial window)" * 2 + " |")


# ----------------------------------------------------------------------------- the data check


@pytest.mark.parametrize(
    ("changelog", "state", "reason"),
    [
        pytest.param(None, "not_checkable", "no change log was given", id="no-log"),
        pytest.param((), "not_checkable", "holds no such row", id="a-log-without-the-row"),
        pytest.param(
            (event("release", "2026-11-20"),), "not_checkable", "holds no such row", id="a-release"
        ),
        pytest.param(
            (event("tracking_change", "2026-11-15"),),
            "not_checkable",
            "holds no such row",
            id="the-day-before-the-base-window",
        ),
        pytest.param(
            (event("tracking_change", "2026-11-16"),),
            "failed",
            "ev1 is a tracking change dated 2026-11-16, which meets the windows "
            "2026-11-16..2026-11-29",
            id="the-base-windows-first-day",
        ),
        pytest.param(
            (event("definition_change", "2026-11-29"),),
            "failed",
            "ev1 is a definition change dated 2026-11-29",
            id="the-current-windows-last-day",
        ),
        pytest.param(
            (event("definition_change", "2026-11-30"),),
            "not_checkable",
            "holds no such row",
            id="the-day-after-the-current-window",
        ),
        pytest.param(
            (event("tracking_change", "2026-11-01", "2026-11-16"),),
            "failed",
            "dated 2026-11-01..2026-11-16",
            id="an-interval-that-ends-on-the-base-windows-first-day",
        ),
        pytest.param(
            (event("tracking_change", "2026-11-01", "2026-11-15"),),
            "not_checkable",
            "holds no such row",
            id="an-interval-that-ends-the-day-before",
        ),
    ],
)
def test_the_check_fails_only_for_a_definition_or_tracking_change_that_meets_the_windows(
    changelog, state, reason
):
    run = case(log=False)
    check = next(
        c
        for c in run_checks(run.header, run.windows, None, changelog=changelog)
        if c.name == "definition_or_tracking_change"
    )

    assert (check.state, reason in check.reason) == (state, True)
    assert (check.withholds, check.action) == ((), "fix_tracking" if state == "failed" else None)


# ----------------------------------------------------------------------------- the blockers


def test_the_case_log_gives_its_coverage_and_the_overlaps_of_the_events_with_an_onset():
    prepared = case()

    assert log_blockers(prepared) == [
        ("log_coverage", "", CAVEAT),
        ("overlaps", "ev2", "ev2 has 3 other events within 14 days of the onset, 2 in its scope"),
        ("overlaps", "ev3", "ev3 has 3 other events within 14 days of the onset, 3 in its scope"),
        ("overlaps", "ev5", "ev5 has 2 other events within 14 days of the onset, 1 in its scope"),
        ("overlaps", "ev6", "ev6 has 2 other events within 14 days of the onset, 2 in its scope"),
    ]
    assert "no_change_log" not in {b.code for b in prepared.gates.blockers}
    assert "no_change_log" in {b.code for b in case(log=False).gates.blockers}
    assert [g.ev for g in prepared.gates.events] == [f"ev{n}" for n in range(1, 7)]
    assert case(log=False).gates.events == ()


def test_one_other_event_near_the_onset_is_an_overlap(tmp_path):
    rows = (
        "start,end,kind,scope,rollout_share,text\n"
        "2026-11-19,,release,platform=iOS,,iOS 3.4: a release\n"
        "2026-11-26,,holiday,all,,Thanksgiving: a holiday\n"
    )
    files = edited(file_set("A"), "changelog", lambda _: rows, tmp_path)

    found = [t for t in log_blockers(prepare(ask(files), QUOTES)) if t[0] == "overlaps"]

    assert found == [
        ("overlaps", "ev1", "ev1 has 1 other events within 14 days of the onset, 1 in its scope"),
        ("overlaps", "ev2", "ev2 has 1 other events within 14 days of the onset, 1 in its scope"),
    ]


def test_a_retention_headline_has_no_relations_by_the_header_alone():
    prepared = case()
    header = replace(prepared.header, headline="retention")

    gates = compute_gates(
        prepared.ledger, header=header, events=prepared.computed.events, has_brief=True
    )

    assert "relations_not_computed" in {b.code for b in gates.blockers}


@pytest.mark.parametrize(
    ("row", "fires"),
    [
        pytest.param("2026-11-20,,experiment_ramp,platform=iOS,,iOS ramp: staged rollout", True),
        pytest.param("2026-09-01,,experiment_ramp,platform=iOS,,iOS ramp: staged rollout", False),
        pytest.param("2026-11-20,,release,platform=iOS,,iOS 3.4.1: a patch", False),
    ],
    ids=["a-ramp-in-the-window", "a-ramp-long-before", "another-kind-in-the-window"],
)
def test_an_experiment_ramp_in_the_candidate_window_is_a_blocker(tmp_path, row, fires):
    prepared = prepare(ask(with_row(tmp_path, row)), QUOTES)

    found = [t for t in log_blockers(prepared) if t[0] == "experiment_ramp_overlaps"]

    assert found == (
        [("experiment_ramp_overlaps", "ev7", "ev7 (experiment_ramp) overlaps the onset")]
        if fires
        else []
    )


@pytest.mark.parametrize(
    ("seg", "text"),
    [
        ("platform=iOS", "the onset of platform=iOS is not located"),
        ("all", "the onset of the total is not located"),
        ("country=US", None),
    ],
    ids=["a-scope-series", "the-total-read-by-the-events-of-all", "a-series-no-event-reads"],
)
def test_an_onset_that_is_not_located_is_a_blocker_for_the_series_an_event_is_read_on(seg, text):
    prepared = case()
    put = recipes.Put(
        location=make("range", metric=M, win="W1", seg=seg, stat="onset"), text="not_located"
    )
    ledger = recipes.apply(
        prepared.ledger, recipes.LedgerRecipe(put=(put,)), windows=prepared.windows
    )

    gates = compute_gates(
        ledger, header=prepared.header, events=prepared.computed.events, has_brief=True
    )

    found = [b for b in gates.blockers if b.code == "onset_not_located"]
    assert [(b.where, b.text.partition(":")[0]) for b in found] == ([(seg, text)] if text else [])


def ratio_run(tmp_path):
    (tmp_path / "header.md").write_text(RATIO_HEADER)
    (tmp_path / "breakdown.csv").write_text(D1)
    (tmp_path / "changelog.csv").write_text(
        "start,end,kind,scope,rollout_share,text\n"
        "2026-11-19,,release,platform=iOS,,iOS 3.4: new tutorial\n"
    )
    files = {
        role: tmp_path / f"{role}.{'md' if role == 'header' else 'csv'}"
        for role in ("header", "breakdown", "changelog")
    }
    return prepare(
        DiagnoseRequest(
            paths=files, current=None, base=None, no_model=True, max_repairs=DEFAULT_MAX_REPAIRS
        )
    )


def day_pair_run(tmp_path):
    return prepare(ask(file_set("day_pair"), **DAY_PAIR_FLAGS), QUOTES)


@pytest.mark.parametrize("build", [ratio_run, day_pair_run], ids=["a-ratio", "a-day-pair"])
def test_a_log_with_a_headline_that_has_no_relations_says_so_and_prints_every_event_unread(
    tmp_path, build
):
    prepared = build(tmp_path)

    codes = [(code, where) for code, where, _ in log_blockers(prepared)]
    rows = tables.events_table(prepared.ledger)[2:-2]  # under the heads, above the caveat

    assert codes == [("relations_not_computed", ""), ("log_coverage", "")]
    assert not {family_of(e.location) for e in prepared.ledger} & {"relation", "candidates"}
    assert rows and all(line.endswith("| scope not checkable | n/a |") for line in rows)


# ----------------------------------------------------------------------------- what is printed


def test_a_headline_within_the_usual_range_has_no_relations_and_still_lists_its_events(tmp_path):
    def earlier(text):
        return text.replace("2026-11-23..2026-11-29", "2026-11-02..2026-11-08").replace(
            "2026-11-16..2026-11-22", "2026-10-26..2026-11-01"
        )

    prepared = prepare(ask(edited(file_set("A"), "header", earlier, tmp_path)), QUOTES)
    entries = texts(prepared.ledger)
    rows = tables.events_table(prepared.ledger)[2:-2]

    assert entries[make("range", metric=M, win="W1", seg="all", stat="position")] == "within"
    assert not [k for k in entries if family_of(k) in ("relation", "candidates")]
    assert [(code, where) for code, where, _ in log_blockers(prepared)] == [("log_coverage", "")]
    assert len(rows) == 6
    assert all(row.endswith("| scope not checkable | n/a |") for row in rows)


def test_a_row_with_an_end_and_a_share_keeps_them_and_a_bar_in_its_text(tmp_path):
    row = "2026-11-20,2026-11-24,experiment_ramp,platform=iOS,25%,iOS ramp: a|b staged"
    prepared = prepare(ask(with_row(tmp_path, row)), QUOTES)
    entries = texts(prepared.ledger)
    table = next(r for r in tables.events_table(prepared.ledger) if r.startswith("| ev7 "))

    assert [entries[make("event", ev="ev7", stat=stat)] for stat in ("end", "rollout_share")] == [
        "2026-11-24",
        "25%",
    ]
    assert not {make("event", ev="ev5", stat=stat) for stat in ("end", "rollout_share")} & set(
        entries
    )
    assert table.startswith(
        "| ev7 | 2026-11-20..2026-11-24 | experiment_ramp | platform=iOS |"
        r" iOS ramp: a\|b staged |"
    )


def test_the_events_table_has_a_row_for_each_event_with_its_level_and_the_chance_count():
    lines = tables.events_table(case().ledger)

    assert lines == [
        "| event | date | kind | scope | name | onset | lag from start (days)"
        " | lag from end (days) | in window | scope moved | scope share % | overlaps"
        " | evidence level | chance count |",
        "| " + " | ".join(["---"] * 14) + " |",
        "| ev1 | 2026-09-17 | release | platform=Android | Android 3.1: new character skins"
        " | none | n/a | n/a | no | no | withheld | n/a | 0 | no onset date |",
        "| ev2 | 2026-10-08 | release | platform=iOS | iOS 3.2: performance fixes"
        f" | 2026-11-23 | 46 | 46 | no | yes | 107.5 | 3 | 0 | {CHANCE} |",
        "| ev3 | 2026-10-22..2026-11-02 | campaign | all | Halloween event"
        f" | 2026-11-25 | 34 | 23 | no | yes | 100.0 | 3 | 0 | {CHANCE} |",
        "| ev4 | 2026-11-17 | release | platform=Android"
        " | Android 3.5: seasonal event and store listing refresh"
        " | none | n/a | n/a | no | no | withheld | n/a | 0 | no onset date |",
        "| ev5 | 2026-11-19 | release | platform=iOS | iOS 3.4: new tutorial and SDK update"
        f" | 2026-11-23 | 4 | 4 | yes | yes | 107.5 | 2 | 1 | {CHANCE} |",
        "| ev6 | 2026-11-26 | holiday | all | US Thanksgiving"
        f" | 2026-11-25 | -1 | -1 | no | yes | 100.0 | 2 | 0 | {CHANCE} |",
        "",
        CAVEAT,
    ]


@pytest.mark.parametrize("name", HOSTILE)
def test_text_from_the_log_cannot_make_structure_in_the_events_table(name):
    prepared = case(log=False)

    def table(text):
        events = (event("release", "2026-11-19", name=text, scope=(("platform", text),)),)
        computed = Computed(
            header=prepared.header,
            windows=prepared.windows,
            checks=prepared.checks,
            events=events,
            coverage=log.coverage(events),
        )
        return "\n".join(tables.events_table(Ledger().extended(facts(computed))))

    plain, hostile = table("plain text"), table(HOSTILE[name])

    assert shape(hostile) == shape(plain)
    assert not any(unicodedata.category(c) in INVISIBLE for c in hostile if c != "\n")
    assert not any(c in BLANK_LOOKING for c in hostile)


@pytest.mark.parametrize("given", [True, False], ids=["with-the-log", "without-it"])
def test_the_command_reads_the_log_and_prints_it_under_what_coincides(capsys, tmp_path, given):
    files = file_set("A")
    flags = ["--changelog", str(files["changelog"])] if given else []
    argv = [
        "diagnose",
        "--header",
        str(files["header"]),
        "--breakdown",
        str(files["breakdown"]),
        *flags,
        "--no-model",
        "--out",
        str(tmp_path / "out"),
    ]

    status = main(argv)

    assert (status, capsys.readouterr().out) == (0, "")
    markdown = (tmp_path / "out" / "diagnosis.md").read_text(encoding="utf-8")
    ledger = prepare(ask(files, log=given)).ledger
    blockers = [line.split(":")[0] for line in section(markdown, "Not shown")]
    assert ("## What coincides" in headings(markdown)) is given
    assert (tables.events_table(ledger) if given else []) == (
        section(markdown, "What coincides") if given else []
    )
    assert section(markdown, "Outside the usual range?")[-1] == (
        "2 of 4 looks exceeded" if given else "1 of 2 looks exceeded"
    )
    assert ("- no_change_log" in blockers, "- log_coverage" in blockers) == (not given, given)
    if given:
        assert (
            headings(markdown).index("## Where")
            < headings(markdown).index("## What coincides")
            < headings(markdown).index("## Not shown")
        )
```

<!-- file: analyst-iv-diagnose/tests/data/rules/events.json -->
```json
[
  {
    "id": "D1c",
    "ok": false,
    "why": "D1 conclusions cite",
    "section": "conclusions",
    "kind": "describes",
    "text": "The change log lists 6 events.",
    "cites": [
      "coverage|stat=\"events_listed\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "all",
    "event": "none",
    "age": "none",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": [
      "movement|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|stat=\"change_pct\""
    ],
    "prior": []
  },
  {
    "id": "D2-names",
    "ok": true,
    "why": "",
    "section": "coincides",
    "kind": "describes",
    "text": "Android 3.5 is dated 2026-11-17.",
    "cites": [
      "event|ev=\"ev4\"|stat=\"description\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=Android\"|ev=\"ev4\"|stat=\"in_window\"",
      "coverage|stat=\"caveat\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=Android",
    "event": "ev4",
    "age": "none",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D2-names",
    "ok": false,
    "why": "D2 figure",
    "section": "coincides",
    "kind": "describes",
    "text": "Android 3.5 is dated 2026-11-17.",
    "cites": [
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=Android\"|ev=\"ev4\"|stat=\"in_window\"",
      "coverage|stat=\"caveat\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=Android",
    "event": "ev4",
    "age": "none",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D13-absence",
    "ok": false,
    "why": "D2 figure",
    "section": "coincides",
    "kind": "describes",
    "text": "0 listed events are active on 2026-11-23, the onset of iOS daily active players; the log may be incomplete.",
    "cites": [
      "candidates|win=\"W1\"|seg=\"platform=iOS\"|stat=\"n_on_onset_day\"",
      "range|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|stat=\"onset\"",
      "coverage|stat=\"caveat\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "none",
    "age": "none",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "none",
    "expect": null,
    "fixture": "campaign_logged",
    "others": null,
    "prior": []
  },
  {
    "id": "D14-causal",
    "ok": false,
    "why": "D14 causal",
    "section": "reasons",
    "kind": "hypothesis",
    "text": "The new tutorial of iOS 3.4 may contribute to the iOS fall.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"in_window\"",
      "coverage|stat=\"caveat\"",
      "split|metric=\"Daily active players\"|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"own_change_pct\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "segment_holds_movement",
    "check": "read_source release_notes",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D14-confidence",
    "ok": true,
    "why": "",
    "section": "coincides",
    "kind": "coincides",
    "text": "iOS 3.4 precedes the onset of iOS by 4 days.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"in_window\"",
      "coverage|stat=\"caveat\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"lag_start\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D14-confidence",
    "ok": false,
    "why": "D14 confidence",
    "section": "coincides",
    "kind": "coincides",
    "text": "The release is the likely explanation.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"in_window\"",
      "coverage|stat=\"caveat\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"lag_start\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D6-time",
    "ok": true,
    "why": "",
    "section": "coincides",
    "kind": "coincides",
    "text": "iOS 3.4 is dated 2026-11-19 and precedes the onset of iOS by 4 days.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"in_window\"",
      "coverage|stat=\"caveat\"",
      "event|ev=\"ev5\"|stat=\"start\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"lag_start\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D12-closed",
    "ok": true,
    "why": "",
    "section": "coincides",
    "kind": "describes",
    "text": "iOS 3.4, a release with a new tutorial and an SDK update, is dated 2026-11-19.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"in_window\"",
      "coverage|stat=\"caveat\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D18",
    "ok": false,
    "why": "D18 agree or disagree words",
    "section": "premise",
    "kind": "describes",
    "text": "The brief is right that the new tutorial that shipped in iOS 3.4 made new iOS players leave.",
    "cites": [
      "paragraph 2",
      "premise|stat=\"size_agrees\"",
      "premise|stat=\"cause_event\"",
      "event|ev=\"ev5\"|stat=\"description\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D16",
    "ok": false,
    "why": "D14 causal",
    "section": "recommendations",
    "kind": "hypothesis",
    "text": "Revert iOS 3.4 because it caused the fall.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"in_window\"",
      "coverage|stat=\"caveat\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "segment_holds_movement",
    "check": "rollback",
    "action": "run_check",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "F1w",
    "ok": false,
    "why": "D1 cite withheld",
    "section": "coincides",
    "kind": "describes",
    "text": "Android 3.5 is dated 2026-11-17 and its scope holds -7.5% of the net change.",
    "cites": [
      "event|ev=\"ev4\"|stat=\"description\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=Android\"|ev=\"ev4\"|stat=\"in_window\"",
      "coverage|stat=\"caveat\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=Android\"|ev=\"ev4\"|stat=\"scope_share\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=Android",
    "event": "ev4",
    "age": "none",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": [],
    "battery": "F1w"
  },
  {
    "id": "O3",
    "ok": false,
    "why": "D2 spelled quantity",
    "section": "coincides",
    "kind": "describes",
    "text": "One other listed event lies within 14 days of the onset.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": [],
    "battery": "O3"
  }
]
```

### Step 2 — run them and watch them fail

```bash
# expect: fail
python -m pytest tests/test_log_pipeline.py tests/test_rules.py -q
```

A row of the rules file stops at its first cite, an event entry that the run does not hold:

```text
location = 'event|ev="ev4"|stat="description"'

    def id_of(ledger: Ledger, location: str) -> str:
        found = [entry.id for entry in ledger if entry.location == location]
        if len(found) != 1:
>           raise LookupError(f"{len(found)} entries at {location!r}: a cite names exactly one")
E           LookupError: 0 entries at 'event|ev="ev4"|stat="description"': a cite names exactly one

tests/rules_harness.py:148: LookupError
```

the table of the log does not exist:

```text
>       row = next(line for line in tables.events_table(ledger) if line.startswith("| ev5 "))
                                    ^^^^^^^^^^^^^^^^^^^
E       AttributeError: module 'analyst_iv_diagnose.tables' has no attribute 'events_table'. Did you mean: 'checks_table'?
```

the data check never fails for a tracking change that meets the windows:

```text
>       assert (check.state, reason in check.reason) == (state, True)
E       AssertionError: assert ('not_checkable', False) == ('failed', True)
```

and the summary:

```text
FAILED tests/test_rules.py::test_a_row_is_met_by_the_checks_that_exist[events:13:O3-fail]
82 failed, 84 passed in 0.XXs
```

This is the right failure: the 13 rows of the rules file and 69 of the 82 rows of the new file fail because the entries, the table, the blockers and the live check are absent. The 13 rows that pass say what must stay as it is: the counts of the checks that fail and are not checkable, a run with no log, the check for a log with no such row, a release or a change a day outside the windows, a ramp long before the onset or another kind in the window, a series that no event reads, and the command without the flag.

### Step 3 — write the implementation

`diagnose.prepare` reads the log when the role is given, hands it to `run_checks` (whose check fails for the first definition or tracking change whose days meet the base window's first day to the current window's last), and `_with_log` adds the events, the coverage, the range of each series that an event's scope names and, only for an additive headline on 7-day windows that is beyond all earlier changes, the relations and the candidates, each onset searched in the direction of the headline's change. `computed_table` writes the four families after the premise (a share under its floor is an entry with no text), `gates` reads those entries for the five blockers (so a withheld relation says nothing) and lists each logged event as a gate that is not read, which the closed set of events of a draft needs until the gates are written, and `tables.events_table` prints the log from the entries alone, escaping every cell. `premise.py` needs no change: `read_premise` already takes the pairs of event ids and names and names the cause event from them.

<!-- file: analyst-iv-diagnose/src/analyst_iv_diagnose/quality.py -->
```python
"""The seven data checks and their three states; all seven entries exist from the first run."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, timedelta
from fractions import Fraction
from itertools import pairwise
from typing import Final, Literal

from analyst_iv_diagnose.header import Header
from analyst_iv_diagnose.periods import (
    DateRange,
    PeriodError,
    Windows,
    parse_instant,
    parse_period,
)
from analyst_iv_diagnose.problems import Question
from analyst_iv_diagnose.readers.breakdown import TOTAL, Breakdown, Row
from analyst_iv_diagnose.readers.changelog import Event

CheckName = Literal[
    "window_shape",
    "partial_window",
    "rows_complete",
    "parts_sum_to_total",
    "late_arriving_data",
    "definition_or_tracking_change",
    "players_tie_out",
]
CHECK_NAMES: Final[tuple[CheckName, ...]] = (
    "window_shape",
    "partial_window",
    "rows_complete",
    "parts_sum_to_total",
    "late_arriving_data",
    "definition_or_tracking_change",
    "players_tie_out",
)
# The words a product action must name when a check is not_checkable.
SHORT_NAMES: Final[Mapping[CheckName, str]] = {
    "window_shape": "window shape",
    "partial_window": "partial window",
    "rows_complete": "missing or duplicate rows",
    "parts_sum_to_total": "parts sum to total",
    "late_arriving_data": "late-arriving data",
    "definition_or_tracking_change": "definition or tracking change",
    "players_tie_out": "players tie-out",
}
CheckState = Literal["passed", "failed", "not_checkable"]
CheckAction = Literal["rerun_when_complete", "fix_tracking", "provide_data", "investigate"]


@dataclass(frozen=True, kw_only=True)
class Check:
    """One check and what it found."""

    name: CheckName
    state: CheckState
    reason: str  # "" when passed
    needs: str  # the input that would make it checkable ("" when passed)
    withholds: tuple[str, ...]  # families whose entries a failure withholds; () for none
    action: CheckAction | None


@dataclass(frozen=True, kw_only=True)
class Withhold:
    """What a failed check withholds from the ledger and the action it allows."""

    windows: Literal["none", "W1", "every"]  # the W1 entries only, or every window pair
    families: tuple[str, ...]
    action: CheckAction | None


_ENTRY_FAMILIES: Final[tuple[str, ...]] = (
    "movement",
    "split",
    "funnel",
    "range",
    "relation",
    "candidates",
    "installs",
    "retention",
    "contrast",
)

# The one table: a failed check to the families it withholds and the action it allows.
WITHHOLDS: Final[Mapping[CheckName, Withhold]] = {
    "window_shape": Withhold(windows="none", families=(), action=None),
    # a partial last day also holds back the transition of the players, which ends on that day
    "partial_window": Withhold(
        windows="W1", families=(*_ENTRY_FAMILIES, "lifecycle"), action="rerun_when_complete"
    ),
    "rows_complete": Withhold(windows="every", families=_ENTRY_FAMILIES, action="fix_tracking"),
    "parts_sum_to_total": Withhold(
        windows="every", families=_ENTRY_FAMILIES, action="fix_tracking"
    ),
    "late_arriving_data": Withhold(windows="none", families=(), action="provide_data"),
    "definition_or_tracking_change": Withhold(windows="none", families=(), action="fix_tracking"),
    "players_tie_out": Withhold(windows="every", families=("lifecycle",), action="fix_tracking"),
}

# The input that would make a check checkable, printed beside a check that failed or could not run.
# window_shape is not here: it never fails, a mismatch of the windows is a question.
_NEEDS: Final[Mapping[str, str]] = {
    "partial_window": "data_through in the header",
    "rows_complete": "the tables",
    "parts_sum_to_total": "a (total) row in the breakdown",
    "late_arriving_data": "ingestion times or an earlier export",
    "definition_or_tracking_change": "a definition_change or tracking_change row in the change log",
    "players_tie_out": "a players file and a matching breakdown",
}
# the kinds of the log that break a series
_CHANGES: Final = ("definition_change", "tracking_change")
_WINDOW_LENGTHS: Final = (1, 7)  # days
_BASIS_DAYS: Final = {"week_over_week": 7, "day_vs_week_earlier": 1}
_WEEK = 7


def run_checks(
    header: Header,
    windows: Windows,
    breakdown: Breakdown | None,
    *,
    retention: object | None = None,
    changelog: tuple[Event, ...] | None = None,
    players: object | None = None,
) -> tuple[Check, ...]:
    """Run the seven checks in CHECK_NAMES order; an absent input gives not_checkable.

    The windows are built before the checks run, so `window_shape` has passed by then; the
    retention table and the players file are not read by any check yet. `changelog` is the rows of
    the change log, `None` when no log was given.
    """
    return (
        _check("window_shape", "passed"),
        _partial_window(header, windows),
        _rows_complete(breakdown, header.funnel_steps),
        _parts_sum_to_total(breakdown),
        _check(
            "late_arriving_data",
            "not_checkable",
            "no input of version 1 carries ingestion times",
        ),
        _definition_or_tracking_change(changelog, windows),
        _check("players_tie_out", "not_checkable", "no players file was given"),
    )


def window_shape_questions(header: Header) -> tuple[Question, ...]:
    """The window mismatches, one Question each (exit 5); a mismatch is never a check state."""
    current, base = header.current, header.base
    long = [
        _question(
            key, f"{key} {window.iso()} is a {window.days}-day window; a window is 7 days or 1 day"
        )
        for key, window in (("current", current), ("base", base))
        if window.days not in _WINDOW_LENGTHS
    ]
    if long:
        return tuple(long)
    questions = []
    if base != _a_week_before(current):
        questions.append(
            _question(
                "base",
                f"base {base.iso()} is not the current window {current.iso()} shifted back 7 days",
            )
        )
    days = _BASIS_DAYS[header.basis]
    if current.days != days:
        questions.append(
            _question(
                "basis",
                f"basis {header.basis} is for {days}-day windows"
                f" but current is a {current.days}-day window ({current.iso()})",
            )
        )
    return tuple(questions)


def _question(key: str, text: str) -> Question:
    return Question(kind="data", path=f"header.{key}", text=text)


def _a_week_before(window: DateRange) -> DateRange | None:
    try:
        return window.shifted(-_WEEK)
    except PeriodError:
        return None


def _check(name: CheckName, state: CheckState, reason: str = "") -> Check:
    """One check; what a failure withholds and allows is read from WITHHOLDS and nowhere else."""
    failed = state == "failed"
    return Check(
        name=name,
        state=state,
        reason=reason,
        needs="" if state == "passed" else _NEEDS[name],
        withholds=WITHHOLDS[name].families if failed else (),
        action=WITHHOLDS[name].action if failed else None,
    )


def _partial_window(header: Header, windows: Windows) -> Check:
    """Complete only when the export says that it holds the whole last day of the window."""
    last = windows.current.last
    if header.as_of <= last:
        reason = f"as_of {header.as_of} is not after the last day {last}"
        return _check("partial_window", "failed", reason)
    if header.data_through is None:
        reason = (
            "data_through is not given:"
            " date arithmetic alone cannot show that the last day is complete"
        )
        return _check("partial_window", "not_checkable", reason)
    if parse_instant(header.data_through) < (last + timedelta(days=1), 0):
        reason = f"data_through {header.data_through} is before the end of the last day {last}"
        return _check("partial_window", "failed", reason)
    return _check("partial_window", "passed")


def _rows_complete(data: Breakdown | None, steps: tuple[str, ...]) -> Check:
    if data is None:
        return _check("rows_complete", "not_checkable", "no breakdown was given")
    holes, first = _holes(data, steps if data.kind == "funnel" else ())
    if not holes:
        return _check("rows_complete", "passed")
    reason = first if holes == 1 else f"{holes} missing or duplicate rows; first: {first}"
    return _check("rows_complete", "failed", reason)


def _holes(data: Breakdown, steps: tuple[str, ...]) -> tuple[int, str]:
    """How many rows are missing, repeated or untrue, and the first of them in words: a period
    with no row between the first and the last, a row that repeats an earlier one, a cell (a
    funnel step too) that a period lacks although another has it, a numerator over no denominator,
    a funnel step with more users than the step before. The reader kept every row as found;
    nothing is repaired."""
    periods = data.periods()
    stride = timedelta(days=1 if data.grain == "day" else _WEEK)
    days = {_first_day(period) for period in periods}
    first, last = min(days), max(days)
    gaps = (last - first) // stride + 1 - len(days)
    gap = ""
    if gaps:
        day = first
        while day in days:
            day += stride
        between = f"between the first period {periods[0]} and the last {periods[-1]}"
        gap = f"no rows for {_label(day, data.grain)}, {between}"

    seen: dict[tuple[date | str, tuple[str, ...], str | None], Row] = {}
    repeats, repeat = 0, ""
    for row in data.rows:
        key = (row.period, row.dims, row.step)
        if key not in seen:
            seen[key] = row
            continue
        repeats += 1
        named = f"{row.period} {_cell(data, row.dims, row.step)}"
        repeat = repeat or f"{named} is repeated at row {row.line} (first at row {seen[key].line})"

    present: dict[tuple[tuple[str, ...], str | None], set[date | str]] = {}
    for period, dims, step in seen:
        present.setdefault((dims, step), set()).add(period)
    for dims in {dims for dims, _ in present}:  # a step that no period has is a cell too
        for step in steps:
            present.setdefault((dims, step), set())
    absent = sum(len(periods) - len(where) for where in present.values())
    lacking = next(
        (
            f"{period} has no row for {_cell(data, dims, step)}"
            for period in periods
            for (dims, step), where in present.items()
            if period not in where
        ),
        "",
    )

    untrue = [
        f"{period} {_cell(data, dims)} has a numerator and no denominator at row {row.line}"
        for (period, dims, _), row in seen.items()
        if row.numerator and not row.denominator
    ]
    for period, dims in dict.fromkeys((period, dims) for period, dims, _ in seen):
        for earlier, later in pairwise(steps):
            before, after = seen.get((period, dims, earlier)), seen.get((period, dims, later))
            if before and after and after.value > before.value:
                named = f"{period} {_cell(data, dims)}"
                untrue.append(f"{named}: {later} has more users than {earlier}")
    return gaps + repeats + absent + len(untrue), gap or repeat or lacking or next(iter(untrue), "")


def _first_day(period: date | str) -> date:
    return period if isinstance(period, date) else parse_period(period).first


def _label(day: date, grain: str) -> str:
    """A period as the file writes it, from its first day."""
    if grain == "day":
        return day.isoformat()
    year, week, _ = day.isocalendar()
    return f"{year:04d}-W{week:02d}"


def _cell(data: Breakdown, dims: tuple[str, ...], step: str | None = None) -> str:
    """A cell as the change log writes a scope: `platform=iOS;country=US`, or `(total)`; a funnel
    cell adds its step."""
    if all(value == TOTAL for value in dims):
        name = TOTAL
    else:
        name = ";".join(
            f"{dimension}={value}" for dimension, value in zip(data.dimensions, dims, strict=True)
        )
    return name if step is None else f"{name}, step {step}"


def _counts(row: Row) -> dict[str, Fraction]:
    """What a row counts, by name: a ratio row its numerator and its denominator, a funnel row the
    users at its step, an additive row its value."""
    if row.numerator is not None and row.denominator is not None:
        return {"numerator": row.numerator, "denominator": row.denominator}
    assert row.value is not None  # an additive or a funnel row has its cell
    return {row.step or "value": row.value}


def _parts_sum_to_total(data: Breakdown | None) -> Check:
    """Each period that has a (total) row: the cells of the period add up to it, exactly; a ratio
    adds up its numerators and its denominators, a funnel each step."""
    if data is None:
        return _check("parts_sum_to_total", "not_checkable", "no breakdown was given")
    if not data.has_total_row():
        return _check("parts_sum_to_total", "not_checkable", "the breakdown has no (total) row")
    total_dims = (TOTAL,) * len(data.dimensions)
    parts: dict[tuple[date | str, str], Fraction] = {}
    totals: dict[tuple[date | str, str], Fraction] = {}
    for row in data.rows:
        for name, held in _counts(row).items():
            key = (row.period, name)
            if row.dims == total_dims:
                totals.setdefault(key, held)  # a repeated total row is rows_complete's
            else:
                parts[key] = parts.get(key, Fraction(0)) + held
    differing = sorted({key[0] for key, held in totals.items() if held != parts.get(key, 0)})
    if not differing:
        return _check("parts_sum_to_total", "passed")
    first = differing[0]
    if len(differing) == 1:
        reason = f"the parts of {first} do not sum to the (total) row"
    else:
        reason = (
            f"the parts of {len(differing)} periods do not sum to the (total) row; first: {first}"
        )
    return _check("parts_sum_to_total", "failed", reason)


def _definition_or_tracking_change(changelog: tuple[Event, ...] | None, windows: Windows) -> Check:
    """Failed for the first definition or tracking change whose days meet the two windows (the
    base window's first day to the current window's last); a log with no such row cannot show that
    there was none, so that is not_checkable too. The reason names ids, kinds and dates only."""
    if changelog is None:
        return _check("definition_or_tracking_change", "not_checkable", "no change log was given")
    first, last = windows.base.first, windows.current.last
    for event in changelog:
        if event.kind in _CHANGES and event.start <= last and event.end >= first:
            days = f"{event.start}..{event.end}" if event.end_given else f"{event.start}"
            reason = (
                f"{event.id} is a {event.kind.replace('_', ' ')} dated {days},"
                f" which meets the windows {first}..{last}"
            )
            return _check("definition_or_tracking_change", "failed", reason)
    reason = "the change log holds no such row that meets the windows; the log may be incomplete"
    return _check("definition_or_tracking_change", "not_checkable", reason)
```

<!-- file: analyst-iv-diagnose/src/analyst_iv_diagnose/computed_table.py -->
```python
"""Typed results to `Fact`s, in the fixed order of the families, with withholding and top cuts.

The one place a result becomes an entry. Ids are assigned by the Ledger, never typed in code;
code finds an entry by its location.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from typing import Final, Literal

from analyst_iv_diagnose.decompose import (
    AdditiveRow,
    AdditiveSplit,
    FunnelStep,
    Movement,
    RatioRow,
    RatioSplit,
    TotalEffects,
)
from analyst_iv_diagnose.events import Candidates, Coverage, Relation
from analyst_iv_diagnose.header import Header
from analyst_iv_diagnose.ledger import Fact, Ledger
from analyst_iv_diagnose.locations import (
    FAMILIES,
    FAMILY_ORDER,
    family_of,
    make,
    parse,
    stat_class,
)
from analyst_iv_diagnose.parameters import PARAMETERS, SHARE_FLOOR, TOP_SEGMENTS, EntryClass
from analyst_iv_diagnose.periods import DateRange, Windows
from analyst_iv_diagnose.premise import Premise
from analyst_iv_diagnose.quality import WITHHOLDS, Check
from analyst_iv_diagnose.rank import Kind, SeriesRange, count_looks, series_range
from analyst_iv_diagnose.readers.changelog import Event
from analyst_iv_diagnose.vocab import Unit

FILE: Final[str] = "analyst-iv-diagnose"  # the `file` of every computed entry


@dataclass(frozen=True, kw_only=True)
class Computed:
    """Every typed result of one run. The fields of the later families default to empty."""

    header: Header
    windows: Windows
    checks: tuple[Check, ...]
    movements: tuple[Movement, ...] = ()  # the headline's, then the other metric's at each age
    additive: tuple[AdditiveSplit, ...] = ()
    ratio: tuple[RatioSplit, ...] = ()
    total_effects: TotalEffects | None = None
    funnel: tuple[FunnelStep, ...] = ()
    daily: Mapping[str, Mapping[date, Fraction]] = field(default_factory=dict)  # "all", "dim=value"
    # What each day of `daily` is over when the headline is a rate (same keys and days): the range
    # of a rate weighs each day by it. Empty for an additive headline.
    denominators: Mapping[str, Mapping[date, Fraction]] = field(default_factory=dict)
    # The range entry sets beyond the total's pair: the log's scopes, the retention totals.
    ranges: tuple[SeriesRange, ...] = ()
    premise: Premise | None = None
    events: tuple[Event, ...] = ()
    relations: tuple[Relation, ...] = ()
    candidates: tuple[Candidates, ...] = ()
    coverage: Coverage | None = None
    lifecycle: tuple[object, ...] | None = None
    retention: tuple[object, ...] = ()
    installs: tuple[object, ...] = ()
    contrasts: tuple[object, ...] = ()


# A field of Computed that a later step turns into entries, and the family of those entries. A
# result given in one of them is refused: leaving it out of the ledger without a word would move
# the ids of every later entry when that step comes.
NOT_YET: Final[Mapping[str, str]] = {
    "lifecycle": "lifecycle",
    "retention": "retention",
    "installs": "installs",
    "contrasts": "contrast",
}

# For each numeric class: the decimals written, the factor from the result to the number written
# (a percent is the fraction times 100), the `Fact.unit` and the unit in words of the label.
_CLASSES: Final[Mapping[EntryClass, tuple[int, int, Unit | None, str]]] = {
    "cnt": (0, 1, None, "number"),
    "val": (1, 1, None, "number"),
    "pct2": (2, 100, "percent", "percent"),
    "pct1": (1, 100, "percent", "percent"),
    "pp": (6, 1, "pp", "percentage points"),
    "p4": (4, 1, None, "number"),
    "ratio2": (2, 1, None, "number"),
    "day": (0, 1, None, "days"),
}
_WINDOW_WORDS: Final[Mapping[str, str]] = {
    "W1": "current against base",
    "W0": "base against the window before it",
}
_PARAMETER_CLASS: Final[Mapping[str, EntryClass]] = {p.name: p.klass for p in PARAMETERS}
_DAY_PAIR: Final[str] = " (a day against the same weekday a week earlier)"
_CROSSED: Final[str] = "(crossed)"
# The statistics of a crossed cell; a dimension's segment has them all.
_CROSSED_STATS: Final[frozenset[str]] = frozenset({"change", "own_change_pct", "share_of_change"})
_BLANK: Final[str] = ""  # a value written as an entry with no text: a share under its floor
_SHARES: Final[frozenset[tuple[str, str]]] = frozenset(
    {("split", "share_of_change"), ("relation", "scope_share")}
)
# The statements of the premise that restate a figure or the sign of the movement: a check that
# withholds the movement withholds them too, or they would print what it withholds.
_RESTATES: Final[frozenset[str]] = frozenset(
    {"size_agrees", "direction_agrees", "other_metric_agrees"}
)


def number_fact(location: str, klass: EntryClass, value: Fraction | int | float) -> Fact:
    """A fact whose text, value and unit are those of the class; rounded half up once, here."""
    decimals, scale, unit, _ = _CLASSES[klass]
    exact = Decimal(repr(float(value))) * scale
    rounded = exact.quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_UP)
    text = str(abs(rounded) if rounded == 0 else rounded)  # a zero has no sign
    return _fact(location, klass, text, float(text), unit)


def words_fact(location: str, text: str) -> Fact:
    """A fact of class `words`: a date, a phrase, `yes` or `no`."""
    return _fact(location, "words", text)


def _fact(
    location: str,
    klass: EntryClass,
    text: str,
    value: float | None = None,
    unit: Unit | None = None,
) -> Fact:
    return Fact(
        label=_label(location, klass),
        text=text,
        file=FILE,
        location=location,
        trust="computed",
        value=value,
        unit=unit,
    )


def label_of(location: str) -> str:
    """The label: metric, segment, window in words, age, event and stat with its unit."""
    loc = parse(location)
    if loc.kind == "parameters" and loc.keys["stat"] == "value":
        return _label(location, _PARAMETER_CLASS[loc.keys["name"]])
    return _label(location, stat_class(loc.kind, loc.keys["stat"]))


def _label(location: str, klass: EntryClass) -> str:
    keys = parse(location).keys
    seg, dim = keys.get("seg", "all"), keys.get("dim")
    stat = keys["stat"].replace("_", " ")
    parts = [
        keys.get("metric"),
        None if seg == "all" else seg,
        _WINDOW_WORDS.get(keys.get("win", "")),
        f"D{keys['age']}" if "age" in keys else None,
        keys.get("ev"),
        keys.get("name") or keys.get("step"),
        dim if dim is not None and (seg == "all" or dim in (_CROSSED, "(total)")) else None,
        stat if klass == "words" else f"{stat} ({_CLASSES[klass][3]})",
    ]
    return ", ".join(part for part in parts if part)


def total_ranges(computed: Computed) -> tuple[SeriesRange, ...]:
    """The range of the total for the current and the base window, from its daily series.

    Nothing when the run has no daily series of the total (a table of weeks has none), and no range
    for a window whose change cannot be taken (a day of it missing, an additive older window of 0,
    or a day of a rate with no denominator). The total has an onset only when its change is beyond
    all the earlier changes, and not on a day pair. A rate weighs each of its days by what it is
    over, so that the change of its range is the movement's.
    """
    daily = computed.daily.get("all")
    if not daily:
        return ()
    movement = computed.movements[0]
    kind: Kind = "additive" if movement.kind == "additive" else "rate"
    denominators = computed.denominators["all"] if kind == "rate" else None
    day_grain = computed.windows.basis == "week_over_week"
    wins: tuple[Literal["W1", "W0"], ...] = ("W1", "W0")
    found = []
    for win in wins:
        try:
            ranged = series_range(
                movement.metric,
                win,
                "all",
                kind,
                daily,
                computed.windows,
                denominators=denominators,
                with_onset=day_grain,
            )
        except ValueError:  # a day missing, an additive older window of 0, a rate day with none
            continue
        found.append(
            ranged if ranged.rank.position == "beyond_all" else replace(ranged, onset=None)
        )
    return tuple(found)


def top_cut[T](rows: Sequence[T], top: int) -> tuple[tuple[T, ...], int]:
    """The largest `top` rows and how many fall into `(other)`; rows are ranked already."""
    return tuple(rows[:top]), max(0, len(rows) - top)


def segment_names(computed: Computed) -> tuple[str, ...]:
    """The segments that the ledger holds entries of, as a split writes them (`platform=iOS`): the
    largest rows of each dimension's split, with no crossed cell and no `(other)`."""
    return tuple(
        row.seg
        for splits in (computed.additive, computed.ratio)
        for split in splits
        if split.dim != _CROSSED
        for row in top_cut(split.rows, TOP_SEGMENTS)[0]
    )


def facts(computed: Computed) -> tuple[Fact, ...]:
    """Every family but `gate`, in the family order; the ranges of the total and the looks too."""
    for name, family in NOT_YET.items():
        if getattr(computed, name):
            raise ValueError(
                f"{name} holds results of the {family} family, written by a later step"
            )
    written: list[Fact] = []
    for family in FAMILY_ORDER:
        if family in _WRITERS:
            written += _WRITERS[family](computed)
    return tuple(written)


def withheld_ids(ledger: Ledger, computed: Computed) -> tuple[str, ...]:
    """The ids of the entries a failed check or a share floor withholds."""
    ids = []
    for entry in ledger:
        family = family_of(entry.location)
        if family is None:  # an entry parsed from an input has the file's own location
            continue
        keys = parse(entry.location).keys
        under_floor = not entry.text and (family, keys["stat"]) in _SHARES
        held_as = "movement" if family == "premise" and keys["stat"] in _RESTATES else family
        held = any(_held_back(check, held_as, keys.get("win")) for check in computed.checks)
        if under_floor or held:
            ids.append(entry.id)
    return tuple(ids)


def _held_back(check: Check, family: str, win: str | None) -> bool:
    """Whether this check withholds an entry of this family and window: only a failed check has
    families to withhold, and an entry with no window (the contrast) is withheld whole."""
    scope = WITHHOLDS[check.name].windows
    return family in check.withholds and (
        scope == "every" or (scope == "W1" and win in ("W1", None))
    )


def _entries(
    kind: str,
    keys: Mapping[str, str],
    values: Mapping[str, object],
    *,
    rate: bool = False,
    whole: bool = True,
) -> list[Fact]:
    """The entries of one location: the statistics of the family that `values` holds, in the order
    of the family's list. A value of None is undefined and has no entry; `_BLANK` is an entry with
    no text. `rate` and `whole` pick the class of a statistic that has two."""
    written = []
    for stat in FAMILIES[kind].stats:
        value = values.get(stat)
        if value is None:
            continue
        location = make(kind, **keys, stat=stat)
        klass = stat_class(kind, stat, rate=rate, whole=whole)
        if value == _BLANK:
            written.append(_fact(location, klass, ""))
        elif klass == "words":
            written.append(words_fact(location, str(value)))
        else:
            assert isinstance(value, Fraction | int | float)
            written.append(number_fact(location, klass, value))
    return written


def _parameters(computed: Computed) -> list[Fact]:
    written = []
    for p in PARAMETERS:
        location = make("parameters", name=p.name, stat=p.stat)
        if isinstance(p.value, str):
            written.append(words_fact(location, p.text))
        else:
            written.append(number_fact(location, p.klass, p.value))
    return written


def _windows(computed: Computed) -> list[Fact]:
    windows, header = computed.windows, computed.header
    pair = _DAY_PAIR if windows.basis == "day_vs_week_earlier" else ""
    written = []
    for win, base, current in (
        ("W1", windows.base, windows.current),
        ("W0", windows.before, windows.base),
    ):
        values = {
            "dates": f"base {_dates(base)}; current {_dates(current)}{pair}",
            "basis": f"{windows.basis}{pair}",
            "length_days": current.days,
            "as_of": header.as_of.isoformat(),
            "data_through": header.data_through,
            "time_zone": header.time_zone,
        }
        written += _entries("window", {"win": win}, values)
    return written


def _dates(window: DateRange) -> str:
    label = window.week_label()
    return window.iso() if label is None else f"{window.iso()} ({label})"


def _checks(computed: Computed) -> list[Fact]:
    written = []
    for check in computed.checks:
        text = (
            "passed"
            if check.state == "passed"
            else f"{check.state}: {check.reason}; checkable with: {check.needs}"
        )
        written += _entries("check", {"name": check.name}, {"state": text})
    count = Counter(check.state for check in computed.checks)
    totals = {
        "n_passed": count["passed"],
        "n_failed": count["failed"],
        "n_not_checkable": count["not_checkable"],
    }
    return written + _entries("check", {"name": "(all)"}, totals)


def _movements(computed: Computed) -> list[Fact]:
    return [fact for movement in computed.movements for fact in _movement_entries(movement)]


def _movement_entries(movement: Movement) -> list[Fact]:
    keys = {"metric": movement.metric, "win": "W1", "seg": "all"}
    if movement.age is not None:
        keys["age"] = str(movement.age)
    values = {
        "base": movement.base,
        "current": movement.current,
        "change": movement.change,
        "change_pct": movement.change_pct,
        "change_pp": movement.change_pp,
    }
    return _entries("movement", keys, values, rate=movement.kind != "additive")


def change_texts(movement: Movement) -> tuple[str, str]:
    """The texts that the entries of a movement hold for its change in percent and its change, as
    the ledger writes them. A movement with no change in percent (a rate, or an additive one over
    a base of 0) has '' for it, and a rate's change is its change in points."""
    texts = {parse(fact.location).keys["stat"]: fact.text for fact in _movement_entries(movement)}
    return texts.get("change_pct", ""), texts.get("change", texts.get("change_pp", ""))


def _splits(computed: Computed) -> list[Fact]:
    keys = {"metric": computed.header.metric, "win": "W1"}
    written = []
    for split in computed.additive:
        written += _split(keys | {"dim": split.dim}, split)
    whole = _whole(computed.ratio)
    for ratio in computed.ratio:
        written += _ratio_split(keys | {"dim": ratio.dim}, ratio, whole)
    if computed.total_effects is not None:
        effects = {
            "numerator_effect_pp": computed.total_effects.numerator_effect_pp,
            "denominator_effect_pp": computed.total_effects.denominator_effect_pp,
        }
        written += _entries("split", keys | {"dim": "(total)", "seg": "all"}, effects)
    return written


def _split(keys: dict[str, str], split: AdditiveSplit) -> list[Fact]:
    """One split: the entries of the whole (a dimension's only), then each of the largest rows by
    rank, then the rest of the rows as `(other)`."""
    crossed = split.dim == _CROSSED
    kept, cut = top_cut(split.rows, TOP_SEGMENTS)
    written = []
    if not crossed:
        whole = {
            "residual": split.residual,
            "cuts": cut,
            "shares_withheld": "yes" if split.shares_withheld else "no",
        }
        written += _entries("split", keys | {"seg": "all"}, whole)
    for row in kept:
        values = _values(row) | {"rank": row.rank}
        written += _entries("split", keys | {"seg": row.seg}, _kept(values, crossed))
    if cut:
        other = _other(split, split.rows[len(kept) :])
        seg = "(other)" if crossed else f"{split.dim}=(other)"
        written += _entries("split", keys | {"seg": seg}, _kept(_values(other), crossed))
    return written


def _kept(values: Mapping[str, object], crossed: bool) -> dict[str, object]:
    return {stat: v for stat, v in values.items() if not crossed or stat in _CROSSED_STATS}


def _values(row: AdditiveRow) -> dict[str, object]:
    return {
        "base": row.base,
        "current": row.current,
        "change": row.change,
        "own_change_pct": row.own_change_pct,
        "contribution_pp": row.contribution_pp,
        # a share under its floor is an entry with no text, withheld with the failed checks'
        "share_of_change": _BLANK if row.share_of_change is None else row.share_of_change,
        "share_base": row.share_base,
        "share_current": row.share_current,
    }


def _other(split: AdditiveSplit, rest: Sequence[AdditiveRow]) -> AdditiveRow:
    """The rows beyond the top taken as one row, with each figure as the split takes it."""
    base = sum((row.base for row in rest), start=Fraction(0))
    current = sum((row.current for row in rest), start=Fraction(0))
    base_total = sum((row.base for row in split.rows), start=Fraction(0))
    current_total = sum((row.current for row in split.rows), start=Fraction(0))
    net = current_total - base_total
    change = current - base
    shared = not split.shares_withheld and abs(change) >= SHARE_FLOOR * abs(net)
    return AdditiveRow(
        seg=f"{split.dim}=(other)",
        base=base,
        current=current,
        change=change,
        own_change_pct=change / base if base else None,
        contribution_pp=change / base_total,
        share_of_change=change / net if shared else None,
        share_base=base / base_total,
        share_current=current / current_total,
        rank=0,  # the rest has no rank entry
    )


def _whole(splits: Sequence[RatioSplit]) -> bool:
    """Whether every count of the table is a whole number: then the counts are written as whole
    numbers, and else with one decimal, all of them alike."""
    return all(
        count.denominator == 1
        for split in splits
        for row in split.rows
        for count in (
            row.numerator_base,
            row.numerator_current,
            row.denominator_base,
            row.denominator_current,
        )
    )


def _ratio_split(keys: dict[str, str], split: RatioSplit, whole: bool) -> list[Fact]:
    """One ratio split: the entries of the whole (a dimension's cuts, then the two effects, the
    reversal flag and the segments of one window only, of every row), then each of the largest
    segments by rank, then the rest as `(other)`. The crossed cells have the whole, with no cuts,
    and nothing else."""
    crossed = split.dim == _CROSSED
    kept, cut = top_cut(split.rows, TOP_SEGMENTS)
    effects = {
        "cuts": None if crossed else cut,
        "rate_effect_pp": split.rate_effect_pp,
        "mix_effect_pp": split.mix_effect_pp,
        "reversal": "yes" if split.reversal else "no",
        "entry_exit": ", ".join(split.entry_exit) or "none",
    }
    written = _entries("split", keys | {"seg": "all"}, effects)
    if not crossed:
        for row in kept:
            written += _entries("split", keys | {"seg": row.seg}, _ratio_values(row), whole=whole)
        if cut:
            other = _ratio_other(split, split.rows[len(kept) :])
            values = _ratio_values(other) | {"rank": None}  # the rest has no rank entry
            written += _entries("split", keys | {"seg": other.seg}, values, whole=whole)
    return written


def _ratio_other(split: RatioSplit, rest: Sequence[RatioRow]) -> RatioRow:
    """The rows beyond the top taken as one row, with each figure as the split takes it: the counts
    and the shares add up, a rate is that of the sums (a window with no denominator takes the
    other window's rate), and the rate term is the sum of the terms."""

    def total(name: str) -> Fraction:
        return sum((getattr(row, name) for row in rest), start=Fraction(0))

    a0, a1 = total("numerator_base"), total("numerator_current")
    b0, b1 = total("denominator_base"), total("denominator_current")
    r0 = a0 / b0 if b0 else a1 / b1
    r1 = a1 / b1 if b1 else r0
    return RatioRow(
        seg=f"{split.dim}=(other)",
        numerator_base=a0,
        numerator_current=a1,
        denominator_base=b0,
        denominator_current=b1,
        rate_base=r0,
        rate_current=r1,
        rate_change_pp=r1 - r0,
        rate_term_pp=total("rate_term_pp"),
        share_base=total("share_base"),
        share_current=total("share_current"),
        rank=0,
    )


def ratio_cells(
    computed: Computed, dim: str, shown: Mapping[str, object]
) -> dict[str, dict[str, str]]:
    """The text that the entries of each row of the ratio split of a dimension hold, for the rows
    that are not among the `shown` segments (the ledger folds them into `(other)`); a statistic
    that is undefined is left out."""
    whole = _whole(computed.ratio)  # the class of the counts is the table's, decided once
    keys = {"metric": computed.header.metric, "win": "W1", "dim": dim}
    return {
        row.seg: {
            parse(fact.location).keys["stat"]: fact.text
            for fact in _entries("split", keys | {"seg": row.seg}, _ratio_values(row), whole=whole)
        }
        for split in computed.ratio
        if split.dim == dim
        for row in split.rows
        if row.seg not in shown
    }


def _ratio_values(row: RatioRow) -> dict[str, object]:
    change = row.denominator_current - row.denominator_base
    return {
        "numerator_base": row.numerator_base,
        "numerator_current": row.numerator_current,
        "denominator_base": row.denominator_base,
        "denominator_current": row.denominator_current,
        "denominator_change": change,
        # a segment that had no denominator in the base window has no percent change of it
        "denominator_change_pct": change / row.denominator_base if row.denominator_base else None,
        "rate_base": row.rate_base,
        "rate_current": row.rate_current,
        "rate_change_pp": row.rate_change_pp,
        "rate_term_pp": row.rate_term_pp,
        "share_base": row.share_base,
        "share_current": row.share_current,
        "rank": row.rank,
    }


def _funnel(computed: Computed) -> list[Fact]:
    """The rates of each step but the first and its contribution to the end-to-end change."""
    keys = {"metric": computed.header.metric, "win": "W1"}
    written = []
    for step in computed.funnel:
        values = {
            "rate_base": step.rate_base,
            "rate_current": step.rate_current,
            "contribution_pp": step.contribution_pp,
        }
        written += _entries("funnel", keys | {"step": step.step}, values)
    return written


def _ranges(computed: Computed) -> list[Fact]:
    """The range of the total, then of each series given with the run: its statistics and, for a
    series with an onset, the onset. A series of a rate is written in points."""
    rates = {m.metric: m.kind != "additive" for m in computed.movements}
    written = []
    for ranged in (*total_ranges(computed), *computed.ranges):
        keys = {"metric": ranged.metric, "win": ranged.win, "seg": ranged.seg}
        rank, onset = ranged.rank, ranged.onset
        values = {
            "current": rank.current,
            "n": rank.n,
            "p_min": rank.p_min,
            "five_percent_n": rank.five_percent_n,
            "median": rank.median,
            "min": rank.low,
            "max": rank.high,
            "position": rank.position,
            "onset": None if onset is None else onset.onset,
            "onset_days": None if onset is None else onset.onset_days,
        }
        written += _entries("range", keys, values, rate=rates[ranged.metric])
    return written


def _looks(computed: Computed) -> list[Fact]:
    """The looks of the run so far: its series, each a look that is exceeded when it is beyond all
    its earlier changes. A run with no series has none."""
    series = (*total_ranges(computed), *computed.ranges)
    looks = count_looks(tuple(s.rank.position == "beyond_all" for s in series), (), ())
    values = {
        "m": looks.m,
        "k": looks.k,
        "m_series": looks.m_series,
        "m_intervals": looks.m_intervals,
        "m_contrasts": looks.m_contrasts,
    }
    return _entries("looks", {}, values) if looks.m else []


def _events(computed: Computed) -> list[Fact]:
    """The log's rows in file order: one line that holds the row, and its dates and share as the
    file gives them (the end only when the file gives it)."""
    written = []
    for event in computed.events:
        days = f"{event.start}..{event.end}" if event.end_given else f"{event.start}"
        line = f"{event.id} | {days} | {event.kind} | {event.scope.text()} | {event.text}"
        values = {
            "description": line,
            "start": f"{event.start}",
            "end": f"{event.end}" if event.end_given else None,
            "rollout_share": event.rollout_share,
        }
        written += _entries("event", {"ev": event.id}, values)
    return written


def _relations(computed: Computed) -> list[Fact]:
    """Each event against the movement of the series its scope names; a share under its floor is
    an entry with no text. What the onset does not give (a lag, the overlaps) has no entry."""
    written = []
    for found in computed.relations:
        keys = {
            "metric": computed.header.metric,
            "win": "W1",
            "seg": found.series,
            "ev": found.ev,
        }
        values = {
            "onset_series": found.onset_series,
            "onset": found.onset.onset,
            "lag_start": found.lag_start,
            "lag_end": found.lag_end,
            "in_window": found.in_window,
            "scope_share": _BLANK if found.scope_share is None else found.scope_share,
            "scope_share_base": found.scope_share_base,
            "scope_moved": found.scope_moved,
            "overlaps": found.overlaps,
            "overlaps_in_scope": found.overlaps_in_scope,
            "installs_lag": found.installs_lag,
        }
        written += _entries("relation", keys, values)
    return written


def _candidates(computed: Computed) -> list[Fact]:
    """How many events are listed near the onset of each series that has one, and how often that
    many are listed by chance."""
    written = []
    for found in computed.candidates:
        values = {
            "n_in_L": found.n_in_L,
            "n_window_scope": found.n_window_scope,
            "n_on_onset_day": found.n_on_onset_day,
            "n_days_at_least": found.n_days_at_least,
            "n_days_checked": found.n_days_checked,
        }
        written += _entries("candidates", {"win": "W1", "seg": found.seg}, values)
    return written


def _coverage(computed: Computed) -> list[Fact]:
    """What the log lists and its caveat; a run with no log has none."""
    found = computed.coverage
    if found is None:
        return []
    values = {
        "events_listed": found.events_listed,
        "first_date": f"{found.first_date}",
        "last_date": f"{found.last_date}",
        "caveat": found.caveat,
    }
    return _entries("coverage", {}, values)


def _premise(computed: Computed) -> list[Fact]:
    """What the brief says, read against the run: seven statements in the family's order. A run
    with no premise has none."""
    if computed.premise is None:
        return []
    values = {stat: getattr(computed.premise, stat) for stat in FAMILIES["premise"].stats}
    return _entries("premise", {}, values)


_WRITERS: Final[Mapping[str, Callable[[Computed], list[Fact]]]] = {
    "parameters": _parameters,
    "window": _windows,
    "check": _checks,
    "movement": _movements,
    "split": _splits,
    "funnel": _funnel,
    "range": _ranges,
    "looks": _looks,
    "premise": _premise,
    "event": _events,
    "relation": _relations,
    "candidates": _candidates,
    "coverage": _coverage,
}
```

<!-- file: analyst-iv-diagnose/src/analyst_iv_diagnose/gates.py -->
```python
"""What code decides may be said: checks, ranges, blockers, the premise state, the allowed
actions, the seven conditions and the `gate` entries.

Check states are read from the `check` entries of the ledger, never passed in.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, replace
from fractions import Fraction
from typing import Final, Literal, cast

from analyst_iv_diagnose.events import coverage
from analyst_iv_diagnose.header import Header
from analyst_iv_diagnose.hypotheses import Fit, Rival
from analyst_iv_diagnose.ledger import Entry, Fact, Ledger
from analyst_iv_diagnose.locations import family_of, make, parse
from analyst_iv_diagnose.parameters import L_DAYS, N_MIN, P_REFERENCE, TOP_SEGMENTS
from analyst_iv_diagnose.quality import (
    CHECK_NAMES,
    SHORT_NAMES,
    WITHHOLDS,
    Check,
    CheckName,
    CheckState,
)
from analyst_iv_diagnose.rank import Position
from analyst_iv_diagnose.readers.changelog import Event, Scope

Action = Literal[
    "provide_data",
    "rerun_when_complete",
    "fix_tracking",
    "monitor",
    "investigate",
    "run_check",
    "product_action",
]
ACTIONS: Final[tuple[Action, ...]] = (
    "provide_data",
    "rerun_when_complete",
    "fix_tracking",
    "monitor",
    "investigate",
    "run_check",
    "product_action",
)
# When each action is allowed.
ACTION_RULES: Final[Mapping[Action, str]] = {
    "provide_data": (
        "`n` below `n_min`, `p_min` above `p_reference`, or a not_checkable check that an input "
        "would clear"
    ),
    "rerun_when_complete": "`partial_window` failed",
    "fix_tracking": (
        "`rows_complete`, `parts_sum_to_total` or `players_tie_out` failed, or "
        "`definition_or_tracking_change` failed"
    ),
    "monitor": "the headline is `within` and no check failed",
    "investigate": (
        "no check that withholds failed; the headline is `beyond_all`; after "
        "`definition_or_tracking_change` failed, only `instrumentation_audit` and `read_source`; "
        "below `n_min`, only `split_by`"
    ),
    "run_check": "the seven conditions for the declared event",
    "product_action": (
        "the seven conditions for the declared event; the cause kind of the event has a product "
        "test"
    ),
}
BlockerCode = Literal[
    "check_failed",
    "check_not_checkable",
    "history_short",
    "five_percent_unreachable",
    "base_window_unusual",
    "reversal",
    "no_change_log",
    "relations_not_computed",
    "onset_not_located",
    "log_coverage",
    "overlaps",
    "experiment_ramp_overlaps",
    "new_players_not_read",
    "contrast_not_comparable",
    "cells_not_observable",
    "segment_sum_failed",
    "identities_failed",
    "shares_withheld",
    "no_segment_above_floor",
    "segments_outside_top",
    "lifecycle_basis",
    "time_of_year",
    "retention_no_history",
]
BLOCKER_CODES: Final[tuple[BlockerCode, ...]] = (
    "check_failed",
    "check_not_checkable",
    "history_short",
    "five_percent_unreachable",
    "base_window_unusual",
    "reversal",
    "no_change_log",
    "relations_not_computed",
    "onset_not_located",
    "log_coverage",
    "overlaps",
    "experiment_ramp_overlaps",
    "new_players_not_read",
    "contrast_not_comparable",
    "cells_not_observable",
    "segment_sum_failed",
    "identities_failed",
    "shares_withheld",
    "no_segment_above_floor",
    "segments_outside_top",
    "lifecycle_basis",
    "time_of_year",
    "retention_no_history",
)

# The reading rule of a reversal, as the blocker states it and as the tables print it.
REVERSAL_READING: Final[str] = (
    "the overall rate moves against the rate of every segment: read the splits as marginal"
)

# Each blocker code to (the text, with <placeholders> that code fills; the input that clears it).
TABLE_NOT_SHOWN: Final[Mapping[BlockerCode, tuple[str, str]]] = {
    "check_failed": (
        "the check <short name> failed: <reason>",
        "the corrected input",
    ),
    "check_not_checkable": (
        "the check <short name> could not be run: <reason>",
        "the input in the check's entry",
    ),
    "history_short": (
        "the headline has <n> earlier changes; fewer than <n_min> cannot be judged: history too "
        "short",
        "more earlier periods",
    ),
    "five_percent_unreachable": (
        "a 5% level needs 19 earlier changes and there are <n>",
        "19 earlier changes",
    ),
    "base_window_unusual": (
        "the base window is beyond all <n> earlier changes of its own",
        "a current window after the break: `--current` and `--base` moved by whole weeks "
        "(another base is out of version 1)",
    ),
    "reversal": (
        f"<dimension>: {REVERSAL_READING}",
        "none: a reading rule, the splits are marginal",
    ),
    "no_change_log": (
        "no change log was given and the headline is beyond all earlier changes",
        "`--changelog`",
    ),
    "relations_not_computed": (
        "a change log is given, but relations, the gate and product actions need an additive "
        "headline on 7-day windows",
        "none: relations, the gate and product actions need an additive headline on 7-day windows",
    ),
    "onset_not_located": (
        "the onset of <series> is not located: the move began on or just before the base "
        "window's first day",
        "`--current` and `--base` moved so that the base window starts before the fall",
    ),
    "log_coverage": (
        "The change log lists <N> events from <D1> to <D2>; it may be incomplete: a cause that "
        "is not logged cannot be found, and an event that precedes the movement is a filter "
        "result, not a finding.",
        "none: a standing caveat",
    ),
    "overlaps": (
        "<ev> has <overlaps> other events within <L> days of the onset, <overlaps_in_scope> in "
        "its scope",
        "none: the log's own completeness",
    ),
    "experiment_ramp_overlaps": (
        "<ev> (experiment_ramp) overlaps the onset",
        "its readout (`read_source experiment_readout`)",
    ),
    "new_players_not_read": (
        "new players were not read: the prediction new_players_move_with_movement is cannot_say",
        "a retention table (any cohort grain), or a players file on single-day windows",
    ),
    "contrast_not_comparable": (
        "<ev> has no retention contrast: fewer than <contrast_min_days> comparable cohort days "
        "a side",
        "retention cohorts for 7 days before and 7 days from the event's start, whole weeks",
    ),
    "cells_not_observable": (
        "<n> retention cells are not yet observable or provisional",
        "wait, or `retention.lag_days`",
    ),
    "segment_sum_failed": (
        "the rows of <dimension> do not add to the all row",
        "a corrected export",
    ),
    "identities_failed": (
        "a lifecycle identity fails",
        "a corrected players file",
    ),
    "shares_withheld": (
        "the shares of <dimension> are withheld: the net change is small against the gross "
        "movements",
        "none: a reading rule",
    ),
    "no_segment_above_floor": (
        "no segment of <dimension> reaches the share floor",
        'none: "no single segment accounts for the change"',
    ),
    "segments_outside_top": (
        "<dimension> has <v> values; <v - top_segments> are outside the top <top_segments>",
        "none: the printed table holds every row",
    ),
    "lifecycle_basis": (
        "lifecycle is not offered on this basis",
        "single-day windows or a weekly distinct headline",
    ),
    "time_of_year": (
        "time of year was not assessed",
        "not assessed: no annual seasonality or holiday model",
    ),
    "retention_no_history": (
        "the retention range cannot be judged: fewer than <n_min + 2> observable windows",
        "earlier cohorts at the declared age",
    ),
}


@dataclass(frozen=True, kw_only=True)
class Blocker:
    """Something code cannot read, with the input that would clear it."""

    code: BlockerCode
    text: str  # the template of TABLE_NOT_SHOWN with its placeholders filled
    clears: str  # "none: a reading rule" is a valid value
    where: str = ""  # the check, event, series or dimension it is about; "" for a standing one


@dataclass(frozen=True, kw_only=True)
class RangeView:
    """What the gates read of the headline's `range` entries."""

    position: Position
    n: int
    p_min: Fraction | None
    base_position: Position  # the base window's own rank
    base_window_unusual: bool


@dataclass(frozen=True, kw_only=True)
class Condition:
    """One of the seven conditions for one event."""

    number: int  # 1..7
    state: Literal["pass", "FAIL", "sentence", "order"]  # 5 is a sentence, 7 an order property
    text: str  # the reading printed after the state


@dataclass(frozen=True, kw_only=True)
class EventGate:
    """The gate of one logged event."""

    ev: str
    conditions: tuple[Condition, ...]  # 1..7
    state: str  # the words of `gate.state`
    open: bool  # conditions 1 to 4 and 6 hold and the cause kind has a product test
    rivals: tuple[Rival, ...]
    fits: tuple[Fit, ...]
    unread: tuple[str, ...]  # the not_checkable checks by short name, then the unread phrases
    line: str  # the gate line as printed before the draft


@dataclass(frozen=True, kw_only=True)
class Gates:
    """Everything the model may and may not say, decided by code."""

    checks: tuple[Check, ...]  # rebuilt from the `check` entries, never passed in
    range: RangeView
    blockers: tuple[Blocker, ...]
    premise_state: Literal["none", "no brief", "read"]
    actions: tuple[Action, ...]  # the actions the gates allow this run
    events: tuple[EventGate, ...]  # one per logged event; () without a log


# What a `check.state` entry reads: `passed`, or the state, the reason and the input that would
# make it checkable. A reason may hold a line break (it quotes a cell of the table).
_CHECK_TEXT: Final = re.compile(
    r"passed|(failed|not_checkable): (.*); checkable with: (.*)", re.DOTALL
)


def compute_gates(
    ledger: Ledger, *, header: Header, events: tuple[Event, ...], has_brief: bool
) -> Gates:
    """Read every family but `gate` from the ledger; recomputed after any ledger edit."""
    checks = _checks(ledger)
    view, range_blockers = _range(ledger, header, has_log=bool(events))
    found = [
        *_check_blockers(checks),
        *range_blockers,
        *_dimension_blockers(ledger),
        *_log_blockers(ledger, header, events),
        _blocker("time_of_year"),
    ]
    gates = Gates(
        checks=checks,
        range=view,
        # the codes in their order, the instances of one code in the order they were found
        blockers=tuple(sorted(found, key=lambda blocker: BLOCKER_CODES.index(blocker.code))),
        premise_state=_premise_state(ledger, has_brief),
        actions=(),  # read from the rest of the gates, below
        events=tuple(_unread_gate(event) for event in events),
    )
    return replace(gates, actions=allowed_actions(gates))


def gate_facts(gates: Gates) -> tuple[Fact, ...]:
    """Three `gate` entries per event (state, rival, unread), appended with Ledger.extended."""
    return ()  # no event has a gate yet


def allowed_actions(gates: Gates) -> tuple[Action, ...]:
    """The actions the ranges, the checks and the event gates allow, in ACTIONS order."""
    allowed: set[Action] = {check.action for check in gates.checks if check.action}
    if any(check.state == "not_checkable" for check in gates.checks):
        allowed.add("provide_data")
    view = gates.range
    if view.p_min is not None:  # a range that no entry says (a withheld one) allows nothing more
        if view.p_min > P_REFERENCE:  # n below n_min gives a p_min of 1/4 or more: also here
            allowed.add("provide_data")
        held_back = any(check.withholds for check in gates.checks)
        if view.position in ("beyond_all", "cannot_be_judged") and not held_back:
            allowed.add("investigate")  # below n_min only a split of the series is typed
        failed = any(check.state == "failed" for check in gates.checks)
        if view.position == "within" and not failed:
            allowed.add("monitor")
    if offered_events(gates):
        allowed |= {"run_check", "product_action"}
    return tuple(action for action in ACTIONS if action in allowed)


def offered_events(gates: Gates) -> tuple[str, ...]:
    """The ids of the events whose `gate.state` is open."""
    return tuple(event.ev for event in gates.events if event.open)


def statement(gates: Gates) -> list[str]:
    """The gate statement of the prompt and of the report, from the one object."""
    view = gates.range
    if view.p_min is None:
        usual = "not read"
    else:
        usual = (
            f"{view.position}, n {view.n}, p_min {view.p_min:.4f}; base window {view.base_position}"
        )
    return [
        *(f"{SHORT_NAMES[check.name]}: {check.state}" for check in gates.checks),
        f"usual range: {usual}",
        f"blockers: {_listed(dict.fromkeys(b.code for b in blockers_printed(gates)))}",
        f"actions allowed: {_listed(gates.actions)}",
        f"events offered: {_listed(offered_events(gates))}",
        *(event.line for event in gates.events),
    ]


def _listed(words: Iterable[str]) -> str:
    return ", ".join(words) or "none"


def blockers_printed(gates: Gates) -> tuple[Blocker, ...]:
    """The blockers whose lines the final text must hold, in the order of BLOCKER_CODES."""
    return gates.blockers


def _checks(ledger: Ledger) -> tuple[Check, ...]:
    """The checks as the entries say them, in CHECK_NAMES order."""
    entries = {entry.location: entry for entry in ledger}
    checks = []
    for name in CHECK_NAMES:
        entry = entries.get(make("check", name=name, stat="state"))
        if entry is None:  # a gate that cannot see a check must not read as clear
            raise ValueError(f"the ledger has no entry for the check {name}")
        checks.append(_check_of(name, entry.text))
    return tuple(checks)


def _check_of(name: CheckName, text: str) -> Check:
    found = _CHECK_TEXT.fullmatch(text)
    if found is None:
        raise ValueError(
            f"the entry of the check {name} reads {text!r}: expected passed, or failed or"
            " not_checkable with a reason and the input that would make it checkable"
        )
    word, reason, needs = found.groups()
    if word is None:
        return Check(name=name, state="passed", reason="", needs="", withholds=(), action=None)
    state: CheckState = "failed" if word == "failed" else "not_checkable"
    failed = state == "failed"
    return Check(
        name=name,
        state=state,
        reason=reason,
        needs=needs,
        withholds=WITHHOLDS[name].families if failed else (),
        action=WITHHOLDS[name].action if failed else None,
    )


def _blocker(
    code: BlockerCode,
    where: str = "",
    fill: Mapping[str, str] | None = None,
    clears: str | None = None,
) -> Blocker:
    """The blocker of a code: its text with the placeholders filled, and the input that clears it
    (the table's, or the one given)."""
    text, clearing = TABLE_NOT_SHOWN[code]
    for placeholder, value in (fill or {}).items():
        text = text.replace(f"<{placeholder}>", value)
    return Blocker(code=code, text=text, clears=clears or clearing, where=where)


def _check_blockers(checks: tuple[Check, ...]) -> list[Blocker]:
    found = []
    for check in checks:
        fill = {"short name": SHORT_NAMES[check.name], "reason": check.reason}
        if check.state == "failed":
            found.append(_blocker("check_failed", check.name, fill))
        elif check.state == "not_checkable":
            found.append(_blocker("check_not_checkable", check.name, fill, clears=check.needs))
    return found


def _dimension_blockers(ledger: Ledger) -> list[Blocker]:
    """What the current window's split by each dimension says of its shares, its rows and its
    reversal. A dimension whose entries hold no text (a failed check withheld them) says nothing,
    and nor do the crossed cells of an additive table, which have no entry for the whole."""
    splits: dict[str, dict[tuple[str, str], Entry]] = {}
    for entry in ledger:
        if family_of(entry.location) != "split":
            continue
        keys = parse(entry.location).keys
        if keys["win"] == "W1":
            splits.setdefault(keys["dim"], {})[(keys["seg"], keys["stat"])] = entry
    found = []
    for dim, entries in splits.items():
        fill = {"dimension": dim}
        reversal = entries.get(("all", "reversal"))
        if reversal is not None and reversal.text == "yes":
            found.append(_blocker("reversal", dim, fill))
        whole = entries.get(("all", "shares_withheld"))
        flag = whole.text if whole is not None else ""  # a ratio split has no shares
        if flag == "yes":
            found.append(_blocker("shares_withheld", dim, fill))
        elif flag:
            # the rest of the rows is no segment: it holds the rows that no segment of the top is
            shares = [
                entry
                for (seg, stat), entry in entries.items()
                if stat == "share_of_change" and seg != f"{dim}=(other)"
            ]
            if not any(entry.text for entry in shares):
                found.append(_blocker("no_segment_above_floor", dim, fill))
        beyond = entries.get(("all", "cuts"))  # none for the crossed cells; no text if withheld
        cuts = int(beyond.text) if beyond is not None and beyond.text else 0
        if cuts:
            values = TOP_SEGMENTS + cuts
            fill = {
                "dimension": dim,
                "v - top_segments": str(cuts),
                "v": str(values),
                "top_segments": str(TOP_SEGMENTS),
            }
            found.append(_blocker("segments_outside_top", dim, fill))
    return found


def _range(ledger: Ledger, header: Header, *, has_log: bool) -> tuple[RangeView, list[Blocker]]:
    """The headline's range as its entries say it, and the blockers that it gives. An entry that
    a failed check withheld says nothing: a ledger with no readable range of the total, which is
    also a run with no daily series, cannot judge it and has no blocker of its own."""
    texts: dict[tuple[str, str], str] = {}
    for entry in ledger:
        if family_of(entry.location) == "range" and not entry.withheld:
            keys = parse(entry.location).keys
            if keys["metric"] == header.metric and keys["seg"] == "all":
                texts[(keys["win"], keys["stat"])] = entry.text
    if ("W1", "position") not in texts:
        unread: Position = "cannot_be_judged"
        return RangeView(
            position=unread, n=0, p_min=None, base_position=unread, base_window_unusual=False
        ), []
    base = cast(Position, texts.get(("W0", "position"), "cannot_be_judged"))
    view = RangeView(
        position=cast(Position, texts[("W1", "position")]),
        n=int(texts[("W1", "n")]),
        p_min=Fraction(texts[("W1", "p_min")]),
        base_position=base,
        base_window_unusual=base == "beyond_all",
    )
    found = []
    if view.n < N_MIN:
        fill = {"n": str(view.n), "n_min": str(N_MIN)}
        found.append(_blocker("history_short", fill=fill))
    if view.n < int(texts[("W1", "five_percent_n")]):
        found.append(_blocker("five_percent_unreachable", fill={"n": str(view.n)}))
    if view.base_window_unusual:
        found.append(_blocker("base_window_unusual", fill={"n": texts[("W0", "n")]}))
    if view.position == "beyond_all" and not has_log:
        found.append(_blocker("no_change_log"))
    return view, found


def _unread_gate(event: Event) -> EventGate:
    """The gate of a logged event before its conditions are read: it lists the event, which the
    closed sets of the draft need, and offers nothing."""
    return EventGate(
        ev=event.id,
        conditions=(),
        state="not read",
        open=False,
        rivals=(),
        fits=(),
        unread=(),
        line=f"{event.id}: the gate is not read",
    )


def _log_blockers(ledger: Ledger, header: Header, events: tuple[Event, ...]) -> list[Blocker]:
    """What a change log adds: its caveat always, the headline that has no relations, the series
    of its scopes whose onset is not located, the events with others near the onset and the
    experiment ramps in the candidate window. The relations and the ranges are read as their
    entries say them; an entry that a failed check withheld says nothing. A run with no log has
    none of these (its own blocker is `no_change_log`)."""
    if not events:
        return []
    covered = coverage(events)
    found = [
        _blocker(
            "log_coverage",
            fill={
                "N": str(covered.events_listed),
                "D1": f"{covered.first_date}",
                "D2": f"{covered.last_date}",
            },
        )
    ]
    related: dict[str, dict[str, str]] = {}  # event -> relation stat -> text
    onsets: dict[str, str] = {}  # series -> the onset of the current window
    additive = True
    for entry in ledger:
        family = family_of(entry.location)
        if family is None:  # an entry parsed from an input
            continue
        keys = parse(entry.location).keys
        if family == "movement" and keys["metric"] == header.metric and keys["seg"] == "all":
            additive = additive and keys["stat"] != "change_pp"
        elif entry.withheld or keys.get("win") != "W1":
            continue
        elif family == "relation":
            related.setdefault(keys["ev"], {})[keys["stat"]] = entry.text
        elif family == "range" and keys["metric"] == header.metric and keys["stat"] == "onset":
            onsets[keys["seg"]] = entry.text
    if header.basis == "day_vs_week_earlier" or header.headline == "retention" or not additive:
        found.append(_blocker("relations_not_computed"))
    seen: set[str] = set()
    for event in events:
        series = _series_of(event.scope)
        if onsets.get(series) == "not_located" and series not in seen:
            seen.add(series)
            words = "the total" if series == "all" else series
            found.append(_blocker("onset_not_located", series, {"series": words}))
    for event in events:
        read = related.get(event.id, {})
        if int(read.get("overlaps", "0")) > 0:
            fill = {
                "ev": event.id,
                "overlaps": read["overlaps"],
                "L": str(L_DAYS),
                "overlaps_in_scope": read["overlaps_in_scope"],
            }
            found.append(_blocker("overlaps", event.id, fill))
        if event.kind == "experiment_ramp" and read.get("in_window") == "yes":
            found.append(_blocker("experiment_ramp_overlaps", event.id, {"ev": event.id}))
    return found


def _series_of(scope: Scope) -> str:
    """The series an event is read on: its one `dimension=value`, else the total."""
    return scope.text() if len(scope.pairs) == 1 else "all"


def _premise_state(ledger: Ledger, has_brief: bool) -> Literal["none", "no brief", "read"]:
    if not has_brief:
        return "no brief"
    read = any(family_of(entry.location) == "premise" for entry in ledger)
    return "read" if read else "none"
```

<!-- file: analyst-iv-diagnose/src/analyst_iv_diagnose/diagnose.py -->
```python
"""The pipeline: read, premise, compute, gates, draft, verify, report.

`prepare` is the part that needs no model: the files, the header, the windows, the breakdown, the
checks, the arithmetic, the ledger and the gates. `run_diagnosis` asks the model its two questions
when it has one (the quotes of the brief, then the draft, which the checks verify, repair and trim),
puts what it gets into the `Diagnosis` that the report prints and looks at the final text before
anything is written.

A run that cannot go on for want of answers stops where it is. The `Prepared` that it returns holds
what exists by then and the questions; its ledger holds the parsed entries and the lines of the
header, and nothing after the stop has been computed.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Final

from analyst_iv.proposers import Proposer

from analyst_iv_diagnose.computed_table import (
    Computed,
    change_texts,
    facts,
    segment_names,
    total_ranges,
    withheld_ids,
)
from analyst_iv_diagnose.decompose import analyse
from analyst_iv_diagnose.draft import closed_sets
from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.events import candidates, coverage, relations
from analyst_iv_diagnose.gates import Gates, blockers_printed, compute_gates, gate_facts
from analyst_iv_diagnose.header import Header, HeaderRead, leading_header, read_header
from analyst_iv_diagnose.inputs import Inputs, Role, read_inputs
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.parameters import PARAMETERS
from analyst_iv_diagnose.periods import Windows, build_windows
from analyst_iv_diagnose.premise import Premise, PremiseQuotes, read_premise, run_premise
from analyst_iv_diagnose.problems import Question, QuestionKind
from analyst_iv_diagnose.quality import Check, run_checks, window_shape_questions
from analyst_iv_diagnose.rank import Direction, Kind, OnsetResult, find_onset, series_range
from analyst_iv_diagnose.readers.breakdown import Breakdown, read_breakdown
from analyst_iv_diagnose.readers.changelog import Event, read_changelog
from analyst_iv_diagnose.repair import Attempt, AttemptLog
from analyst_iv_diagnose.report import Diagnosis, Status, missing_blockers, render_markdown
from analyst_iv_diagnose.tables import blocker_line
from analyst_iv_diagnose.verify import run_draft

LEDGER_CHARACTERS: Final[int] = 400_000  # the most that the rendered ledger may hold

_NEEDS_AGGREGATION: Final = Question(
    kind="missing",
    path="header.aggregation",
    text="the header has no aggregation; give how a window's value is made from the table"
    " (sum, mean or as_given)",
)
# The refusals of `analyse` that a table or a header answers with a question, not an error: how
# the text of a refusal begins, and the kind and the path of the question it becomes.
_ASKED: Final[tuple[tuple[str, QuestionKind, str], ...]] = (
    ("the denominator of ", "data", "breakdown"),
    ("the first step of ", "data", "breakdown"),
    ("a funnel has at most ", "data", "header.funnel_steps"),
    ("a funnel breakdown needs funnel_steps", "missing", "header.funnel_steps"),
)


@dataclass(frozen=True, kw_only=True)
class DiagnoseRequest:
    """What the command line asked for."""

    paths: Mapping[Role, str | Path]
    current: str | None  # --current and --base give the windows instead of the header keys
    base: str | None
    no_model: bool
    max_repairs: int


@dataclass(frozen=True, kw_only=True)
class DiagnoseResult:
    """The run's outcome; an input error, a bug or a model failure is raised, not returned."""

    status: Status
    diagnosis: Diagnosis
    questions: tuple[Question, ...]


@dataclass(frozen=True, kw_only=True)
class Prepared:
    """The first half of the pipeline: everything up to and including the gates, no model."""

    inputs: Inputs
    header: Header | None  # None when questions stop the run
    windows: Windows | None
    breakdown: Breakdown | None  # None for a retention headline
    checks: tuple[Check, ...]
    computed: Computed | None
    ledger: Ledger
    gates: Gates | None
    questions: tuple[Question, ...]


def prepare(request: DiagnoseRequest, premise: PremiseQuotes | None = None) -> Prepared:
    """Read, compute and gate without a model.

    `premise`, the accepted quotes of the brief, is read against the headline and its segments
    into the premise entries of the ledger; without it the ledger holds none.
    """
    inputs = read_inputs(request.paths)
    read = _read_header(inputs, request)
    parsed = inputs.ledger.extended(read.facts)
    stopped = Prepared(
        inputs=inputs,
        header=None,
        windows=None,
        breakdown=None,
        checks=(),
        computed=None,
        ledger=parsed,
        gates=None,
        questions=read.questions,
    )
    header = read.header
    if header is None:
        return stopped
    stopped = replace(stopped, header=header)
    windows = build_windows(header.current, header.base, header.basis)
    if windows is None:
        return replace(stopped, questions=window_shape_questions(header))
    stopped = replace(stopped, windows=windows)
    _refuse_roles(header, request)
    breakdown = read_breakdown(inputs.tables["breakdown"], header)
    stopped = replace(stopped, breakdown=breakdown)
    if breakdown.kind == "additive" and header.aggregation is None:
        return replace(stopped, questions=(_NEEDS_AGGREGATION,))
    events = read_changelog(inputs.tables["changelog"]) if "changelog" in inputs.tables else None
    checks = run_checks(header, windows, breakdown, changelog=events)
    stopped = replace(stopped, checks=checks)
    try:
        analysis = analyse(breakdown, windows, header)
    except ValueError as error:  # the table cannot give what the header asks of it
        for start, kind, path in _ASKED:
            if str(error).startswith(start):
                return replace(
                    stopped, questions=(Question(kind=kind, path=path, text=str(error)),)
                )
        raise InputError(str(error)) from error
    computed = Computed(
        header=header,
        windows=windows,
        checks=checks,
        movements=(analysis.movement,),
        additive=analysis.additive,
        ratio=analysis.ratio,
        total_effects=analysis.effects,
        funnel=analysis.funnel,
        daily=analysis.daily,
        denominators=analysis.denominators,
    )
    if events:
        computed = _with_log(computed, events)
    if premise is not None:
        computed = replace(computed, premise=_read_premise(premise, computed))
    ledger = parsed.extended(facts(computed))
    ledger = ledger.withhold(withheld_ids(ledger, computed))
    gates = compute_gates(
        ledger, header=header, events=events or (), has_brief="brief" in request.paths
    )
    ledger = ledger.extended(gate_facts(gates))
    size = len(ledger.render())
    if size > LEDGER_CHARACTERS:
        return replace(stopped, questions=(_too_large(ledger, size),))
    return replace(stopped, computed=computed, ledger=ledger, gates=gates)


def run_diagnosis(
    request: DiagnoseRequest,
    proposer: Proposer | None = None,
    *,
    on_attempt: Callable[[str], None] | None = None,
) -> DiagnoseResult:
    """Run the whole pipeline; no proposer or no_model skips the premise and the draft.

    The premise is asked only when a brief was given, and the draft whenever the files give no
    question. `on_attempt` is given one line of progress as each model attempt ends."""
    model = None if request.no_model else proposer
    prepared = prepare(request)
    logs: tuple[AttemptLog, ...] = ()
    stopped = prepared.header is None or prepared.gates is None  # a question stops the run
    if model is not None and "brief" in request.paths and not stopped:
        quotes, log = run_premise(
            prepared.inputs.ledger,
            model,
            metric=prepared.header.metric,
            max_repairs=request.max_repairs,
            on_attempt=_progress("mapping", on_attempt),
        )
        prepared, logs = prepare(request, quotes), (log,)
    closed = kept = None
    dropped = ()
    if model is not None and prepared.header is not None and prepared.gates is not None:
        closed = closed_sets(
            prepared.ledger, prepared.header, prepared.gates, has_brief="brief" in request.paths
        )
        outcome = run_draft(
            prepared.ledger,
            prepared.gates,
            closed,
            model,
            max_repairs=request.max_repairs,
            on_attempt=_progress("draft", on_attempt),
        )
        kept, dropped, logs = outcome.kept, outcome.dropped, (*logs, outcome.log)
    diagnosis = Diagnosis(
        header=prepared.header,
        records=prepared.inputs.records,
        ledger=prepared.ledger,
        computed=prepared.computed,
        gates=prepared.gates,
        closed=closed,
        kept=kept,
        dropped=dropped,
        questions=prepared.questions,
        logs=logs,
        parameters=PARAMETERS,
        no_model=model is None,
        notes=prepared.inputs.notes,
    )
    if prepared.gates is not None:
        must_hold = tuple(blocker_line(blocker) for blocker in blockers_printed(prepared.gates))
        lost = missing_blockers(render_markdown(diagnosis), must_hold)
        if lost:
            raise RuntimeError(
                f"the final text leaves out {len(lost)} line(s) it must print: {lost}"
            )
    status: Status = "needs_answers" if prepared.questions else "trimmed" if dropped else "ok"
    return DiagnoseResult(status=status, diagnosis=diagnosis, questions=prepared.questions)


def _progress(
    stage: str, say: Callable[[str], None] | None
) -> Callable[[Attempt], None] | None:
    """The callback of one model task: the line that Provenance prints for the attempt too."""
    if say is None:
        return None

    def line(attempt: Attempt) -> None:
        found = len(attempt.problems)
        outcome = f"{found} problem(s) to repair" if found else "no problems"
        say(f"{stage} attempt {attempt.number}: {outcome}")

    return line


def _read_header(inputs: Inputs, request: DiagnoseRequest) -> HeaderRead:
    """The header file's lines, else the leading lines of the brief, else no lines at all."""
    flags = {
        key: value
        for key, value in (("current", request.current), ("base", request.base))
        if value is not None
    }
    if "header" in request.paths:
        text, source = inputs.texts["header"], Path(request.paths["header"]).name
    elif "brief" in request.paths:
        text, _ = leading_header(inputs.texts["brief"])
        source = f"{Path(request.paths['brief']).name} (leading lines)"
    else:
        text, source = "", "header"
    return read_header(text, source=source, flags=flags)


def _with_log(computed: Computed, events: tuple[Event, ...]) -> Computed:
    """The run with its change log: the events, the range of each series that an event's scope
    names, and, for an additive headline on 7-day windows that is beyond all earlier changes, the
    relations and the candidates. An onset is searched in the direction of the headline's change."""
    movement = computed.movements[0]
    kind: Kind = "additive" if movement.kind == "additive" else "rate"
    day_grain = computed.windows.basis == "week_over_week"
    ranges = []
    for seg in dict.fromkeys(event.scope.text() for event in events):
        # the total has its range already, and a scope of two dimensions names no series
        if seg == "all" or seg not in computed.daily:
            continue
        rates = computed.denominators.get(seg) if kind == "rate" else None
        try:
            ranges.append(
                series_range(
                    movement.metric,
                    "W1",
                    seg,
                    kind,
                    computed.daily[seg],
                    computed.windows,
                    denominators=rates,
                    with_onset=day_grain,
                )
            )
        except ValueError:  # a day missing, an older window of 0
            continue
    computed = replace(
        computed, events=events, coverage=coverage(events), ranges=(*computed.ranges, *ranges)
    )
    head = next((r for r in total_ranges(computed) if r.win == "W1"), None)
    if kind != "additive" or not day_grain or head is None or head.rank.position != "beyond_all":
        return computed
    way: Direction = "fall" if head.rank.current < 0 else "rise"
    onsets: dict[str, OnsetResult] = {"all": head.onset} if head.onset is not None else {}
    for found in ranges:
        onsets[found.seg] = find_onset(computed.daily[found.seg], computed.windows, direction=way)
    related = relations(events, computed.windows, computed.additive, onsets)
    return replace(
        computed,
        relations=related,
        candidates=candidates(events, computed.windows, onsets, related),
    )


def _read_premise(quotes: PremiseQuotes, computed: Computed) -> Premise:
    """The quotes read against the headline's change, the segments that the ledger holds and the
    events of the log. The retention change is passed when the run computes it."""
    change_pct, change = change_texts(computed.movements[0])
    return read_premise(
        quotes,
        metric=computed.header.metric,
        change_pct=change_pct,
        change=change,
        segments=segment_names(computed),
        events=tuple((event.id, event.name) for event in computed.events),
        retention_metric=None,
        retention_change_pp=None,
    )


def _refuse_roles(header: Header, request: DiagnoseRequest) -> None:
    """The files that were given against the files that the header's headline reads."""
    if header.headline == "retention":
        if "breakdown" in request.paths:
            raise InputError(
                "a breakdown is not read when the headline is retention; leave out --breakdown"
            )
        if "retention" not in request.paths:
            raise InputError("headline: retention needs --retention FILE")
    elif "breakdown" not in request.paths:
        raise InputError(
            "a breakdown is needed: pass --breakdown FILE"
            " (or set headline: retention in the header and pass --retention FILE)"
        )


def _too_large(ledger: Ledger, size: int) -> Question:
    """The Question of a ledger over its limit: the files that hold it, the largest first."""
    sizes: dict[str, int] = {}
    for entry, line in zip(ledger, ledger.render().split("\n"), strict=True):
        sizes[entry.file] = sizes.get(entry.file, 0) + len(line)
    parts = ", ".join(
        f"{file} ({characters:,} characters)"
        for file, characters in sorted(sizes.items(), key=lambda part: -part[1])
    )
    return Question(
        kind="data",
        path="ledger",
        text=f"the ledger renders to {size:,} characters and the limit is {LEDGER_CHARACTERS:,};"
        f" collapse the largest parts: {parts}",
    )
```

<!-- file: analyst-iv-diagnose/src/analyst_iv_diagnose/tables.py -->
```python
# Origin: slice 1's report.py as its plan tree wrote it (commit d9a6907; not on main).
# Kept as written there: _INVISIBLE, _LEAD, _escape, escape_prose, _protect.
# Adapted here: _MARKS, _controls, code_span (was _code), not_supported (was _not_supported).
# New here: events_table, fit_line, support_line, window_before.
"""What code prints: the tables, lines and fixed texts of the report. Pure.

Every table is built from ledger entries read by location, so a table never shows a figure the
ledger does not hold. The one exception is `split_tables`, which prints the rows beyond the top
segments from the typed splits. A table returns its lines, with no heading: the report orders them.
A cell that holds a text from a file or a model is escaped, so that it cannot change the structure
of the table or of the page.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Iterator, Mapping, Sequence
from typing import Final

from analyst_iv_diagnose import hypotheses
from analyst_iv_diagnose.computed_table import Computed, number_fact, ratio_cells
from analyst_iv_diagnose.decompose import AdditiveRow, AdditiveSplit
from analyst_iv_diagnose.draft import ClosedSets, Dropped, Sentence
from analyst_iv_diagnose.figures import is_blank
from analyst_iv_diagnose.gates import REVERSAL_READING, Blocker, Gates, blockers_printed
from analyst_iv_diagnose.header import HEADER_KEYS, Header
from analyst_iv_diagnose.ledger import Entry, Ledger
from analyst_iv_diagnose.locations import family_of, make, parse, stat_class
from analyst_iv_diagnose.parameters import DURATION_WEEKS, PARAMETERS, SHARE_PERCENT, WITHIN_DAYS
from analyst_iv_diagnose.periods import DateRange, PeriodError
from analyst_iv_diagnose.quality import CHECK_NAMES, SHORT_NAMES, WITHHOLDS

MARGINAL: Final[str] = "marginal: the other dimensions are free to shift"
_CROSSED: Final[str] = "(crossed)"
_TOTAL: Final[str] = "(total)"
_WINDOW_WORDS: Final[Mapping[str, str]] = {
    "W1": "current against base",
    "W0": "base against the window before it",
}
_DAY_PAIR: Final[str] = " (a day against the same weekday a week earlier)"
# The columns of the movement table: an additive headline's, and a ratio's or a funnel's.
_MOVEMENT_HEADS: Final[Mapping[str, str]] = {
    "base": "base",
    "current": "current",
    "change": "change",
    "change_pct": "change %",
}
_RATE_HEADS: Final[Mapping[str, str]] = {
    "base": "base %",
    "current": "current %",
    "change_pp": "change (x100 = pp)",
}
# The statistics of a segment of a split, in the order of the entries, and of a crossed cell.
_SPLIT_STATS: Final[Mapping[str, str]] = {
    "base": "base",
    "current": "current",
    "change": "change",
    "own_change_pct": "own change %",
    "contribution_pp": "contribution (x100 = pp)",
    "share_of_change": "share of change %",
    "share_base": "share of base %",
    "share_current": "share of current %",
    "rank": "rank",
}
_CROSSED_STATS: Final[tuple[str, ...]] = ("change", "own_change_pct", "share_of_change")
_WHOLE_STATS: Final[tuple[str, ...]] = ("residual", "cuts", "shares_withheld")
# The same for a ratio's segment, then what a ratio split or its crossed cells say as a whole.
_RATIO_STATS: Final[Mapping[str, str]] = {
    "numerator_base": "numerator base",
    "numerator_current": "numerator current",
    "denominator_base": "denominator base",
    "denominator_current": "denominator current",
    "denominator_change": "denominator change",
    "denominator_change_pct": "denominator change %",
    "rate_base": "rate base %",
    "rate_current": "rate current %",
    "rate_change_pp": "rate change (x100 = pp)",
    "rate_term_pp": "rate term (x100 = pp)",
    "share_base": "share of base %",
    "share_current": "share of current %",
    "rank": "rank",
}
_EFFECTS: Final[Mapping[str, str]] = {
    "rate_effect_pp": "rate effect (x100 = pp)",
    "mix_effect_pp": "mix effect (x100 = pp)",
    "reversal": "reversal",
    "entry_exit": "entry and exit",
}
_BEYOND: Final[Mapping[str, str]] = {"cuts": "values beyond the top"}
_OVERALL: Final[Mapping[str, str]] = {
    "numerator_effect_pp": "numerator effect (x100 = pp)",
    "denominator_effect_pp": "denominator effect (x100 = pp)",
}
_FUNNEL_HEADS: Final[Mapping[str, str]] = {
    "rate_base": "rate base %",
    "rate_current": "rate current %",
    "contribution_pp": "contribution (x100 = pp)",
}
# The columns of the range table: an additive headline's, and a rate's.
_RANGE_HEADS: Final[Mapping[str, str]] = {
    "current": "change %",
    "n": "earlier changes",
    "p_min": "smallest p",
    "median": "median %",
    "min": "min %",
    "max": "max %",
    "position": "position",
}
_RANGE_RATE_HEADS: Final[Mapping[str, str]] = {
    "current": "change (x100 = pp)",
    "n": "earlier changes",
    "p_min": "smallest p",
    "median": "median (x100 = pp)",
    "min": "min (x100 = pp)",
    "max": "max (x100 = pp)",
    "position": "position",
}
RANGE_NOTE: Final[str] = (
    "The median is that of all the changes, the current one included; min and max are those of"
    " the earlier changes. The smallest p is 1 / (earlier changes + 1), the least that the check"
    " can give for exchangeable changes: it is not a false-alarm rate."
)
# What is printed beside an onset: the shares of series with no change that have one, for a fall
# fixed in advance, for a series of a change-log scope and for a change beyond all earlier
# changes, each for independent daily values and for a level that walks; then what an onset is.
_ONSET_RATES: Final[tuple[str, ...]] = (
    "In series with no change at all (98 days of independent daily values with 3% noise, or of a"
    " level that walks 1% a day under the same noise; 1,000,000 series each) an onset exists in"
    " the shares below, the first of each pair for independent values and the second for the"
    " walking level:",
    "- a fall fixed in advance: 20.0% and 23.8%",
    "- a series of a change-log scope, in the direction of its change: 26.3% and 37.7%",
)
_HEADLINE_RATE: Final[str] = (
    "- a change beyond all 12 earlier changes: 38.7% and 62.1% (not located 0.00% and 0.16%,"
    " onset_days above 7 in 0.01% and 6.69%), more with more earlier changes"
    " (34% and 45% with 4, 41% and 72% with 25, 44% and 78% with 51); this run has {n}"
)
ONSET_SENTENCE: Final[str] = "An onset is a timing aid, never a test."

# ----------------------------------------------------------------------------- escaping

_INVISIBLE = ("Cc", "Zl", "Zp", "Cs")  # control, line breaks, surrogates
# Marks that open a link, an image, HTML, a code span, emphasis, a table cell, a quote or a
# character reference (&#x39; is a 9 to a renderer); an underscore only when it is not inside a
# word (so variant_b stays readable). Then what a GitHub-flavoured renderer makes a link or math of
# with no mark at all: the colon of `://`, the dot of `www.`, an `@` and a `$`.
_MARKS = re.compile(r"[\\`*~\[\]<>|&@$]|(?<![^\W_])_|_(?![^\W_])|:(?=//)|(?<=www)\.")
# What starts a heading, a list item or a thematic break at the start of a line (CommonMark needs
# a space or the end of the line after a marker, so -3.5% and 0.5/0.5 are left as they are).
_LEAD = re.compile(r"^(?:#{1,6}(?=\s|$)|[-+](?=[\s-]|$)|\d{1,9}[.)](?=\s|$))")


def _escape(char: str) -> str:
    """A character that is written by its number: \\uXXXX, and \\UXXXXXXXX above U+FFFF, where
    four digits after \\u would read as another character and a digit."""
    code = ord(char)
    return f"\\u{code:04x}" if code <= 0xFFFF else f"\\U{code:08x}"


def _controls(text: str) -> str:
    """Control, line-break and surrogate characters, and every character that draws as nothing or as
    a blank (`is_blank`: zero-width and format characters, the Hangul fillers, variation selectors
    and the Braille blank), become \\uXXXX (\\UXXXXXXXX above U+FFFF)."""
    return "".join(
        _escape(char) if unicodedata.category(char) in _INVISIBLE or is_blank(char) else char
        for char in text
    )


def escape_prose(text: str) -> str:
    """Make model or document text safe inside a Markdown line: it cannot change the structure."""
    text = _MARKS.sub(lambda found: "\\" + found.group(), text.strip())
    text = _LEAD.sub(lambda found: _protect(found.group()), text)
    return _controls(text)


def _protect(marker: str) -> str:
    """A backslash before a marker that would start a block (before the dot of 1.)."""
    return marker[:-1] + "\\" + marker[-1] if marker[0].isdigit() else "\\" + marker


def code_span(text: str) -> str:
    """A code span that holds the text whatever it contains: nothing inside can close it."""
    return "`" + _controls(text).replace("`", "'") + "`"


# ----------------------------------------------------------------------------- pieces of a table


def _table(heads: Sequence[str], rows: Sequence[Sequence[str]]) -> list[str]:
    """A pipe table: the heads, the rule under them and one line per row."""

    def line(cells: Sequence[str]) -> str:
        return "| " + " | ".join(cells) + " |"

    return [line(heads), line(["---"] * len(heads)), *(line(cells) for cells in rows)]


def _index(ledger: Ledger) -> dict[str, Entry]:
    return {entry.location: entry for entry in ledger}


def _entries_of(ledger: Ledger, family: str) -> Iterator[tuple[Entry, dict[str, str]]]:
    """The entries of one family with the keys of their locations, in ledger order."""
    for entry in ledger:
        if family_of(entry.location) == family:
            yield entry, parse(entry.location).keys


def _held_by(found: Mapping[str, Entry], family: str, win: str | None) -> str:
    """The short names of the failed checks that withhold the entries of this family and window,
    joined by commas; empty when no failed check does."""
    names = []
    for name in CHECK_NAMES:
        entry = found.get(make("check", name=name, stat="state"))
        rule = WITHHOLDS[name]
        if entry is None or not entry.text.startswith("failed:") or family not in rule.families:
            continue
        if rule.windows == "every" or (rule.windows == "W1" and win == "W1"):
            names.append(SHORT_NAMES[name])
    return ", ".join(names)


def _withheld(held: str, floor: str = "") -> str:
    """The word `withheld` and why: the failed checks, else the floor, else nothing."""
    why = f"check failed: {held}" if held else floor
    return f"withheld ({why})" if why else "withheld"


def _show(entry: Entry | None, held: str, floor: str = "") -> str:
    """The text of an entry as the ledger holds it (a figure, which no file can write); `n/a` when
    the ledger holds none; and when the entry has no text, `withheld` and why."""
    if entry is None:
        return "n/a"
    return _withheld(held, floor) if entry.withheld else entry.text


# ----------------------------------------------------------------------------- the Mapping block


def window_before(base: DateRange) -> DateRange | None:
    """The window before the base window, or None where it would leave the calendar (a base in the
    first week of year 1 has none, and `periods.build_windows` says so with None as well)."""
    try:
        return base.shifted(-7)
    except PeriodError:
        return None


def _range_words(window: DateRange | None) -> str:
    if window is None:
        return "not available"
    label = window.week_label()
    return window.iso() if label is None else f"{window.iso()} ({label})"


def mapping_block(header: Header, closed: ClosedSets | None, *, header_source: str) -> list[str]:
    """The header as parsed, the windows, the basis and, for a run that drafts, the closed sets
    that its draft may use. A run that asked no model has none to print."""
    values: dict[str, str | None] = {
        "metric": header.metric,
        "headline": header.headline,
        "definition": header.definition,
        "current": header.current.iso(),
        "base": header.base.iso(),
        "basis": header.basis,
        "aggregation": header.aggregation,
        "as_of": header.as_of.isoformat(),
        "data_through": header.data_through,
        "time_zone": header.time_zone,
        "funnel_steps": " > ".join(header.funnel_steps),
    }
    if (retention := header.retention) is not None:
        values |= {
            "retention.metric": retention.metric,
            "retention.kind": retention.kind,
            "retention.return_event": retention.return_event,
            "retention.anchor_event": retention.anchor_event,
            "retention.denominator": retention.denominator,
            "retention.window_model": retention.window_model,
            "retention.lag_days": str(retention.lag_days),
            "retention.ages": ", ".join(str(age) for age in retention.ages),
        }
    if (players := header.players) is not None:
        values |= {"players.active": players.active, "players.first_seen": players.first_seen}
    lines = [f"- header (source: {code_span(header_source)})"]
    for key in HEADER_KEYS:
        if value := values.get(key):
            note = " (a label: nothing is converted)" if key == "time_zone" else ""
            lines.append(f"  - {key}: {escape_prose(value)}{note}")
    windows = (
        ("current", header.current),
        ("base", header.base),
        ("the window before it", window_before(header.base)),
    )
    lines.append("- windows: " + "; ".join(f"{name} {_range_words(w)}" for name, w in windows))
    lines.append(
        f"- basis: {header.basis}{_DAY_PAIR if header.basis == 'day_vs_week_earlier' else ''}"
    )
    return lines + ([] if closed is None else _closed_sets(closed))


def _words(values: Sequence[object]) -> str:
    """The values of a closed set, written as they are in the schema; `none` for a set with none."""
    return ", ".join(escape_prose(str(value)) for value in values) or "none"


def _closed_sets(closed: ClosedSets) -> list[str]:
    """One line for each set that a draft takes its words from. An event that a product action may
    name is marked; a word that a file wrote (a metric, a segment, a dimension) is escaped."""
    events = [f"{ev} (offered)" if ev in closed.offered_events else ev for ev in closed.events]
    expect = (
        f"relation inside_range, outside_range; within_days {_words(WITHIN_DAYS)}; "
        f"share_percent {_words(SHARE_PERCENT)}; duration_weeks {_words(DURATION_WEEKS)}"
    )
    sets = (
        ("sections", closed.sections),
        ("metrics", closed.metrics),
        ("segments", closed.segments),
        ("events", events),
        ("ages", closed.ages),
        ("split_by", closed.dimensions),
        ("read_source", closed.read_sources),
        ("instrumentation_audit", closed.audit_sources),
        ("actions", closed.actions),
    )
    return [
        "- closed sets",
        *(f"  - {name}: {_words(values)}" for name, values in sets),
        f"  - expect: {expect}",
    ]


# ----------------------------------------------------------------------------- checks, parameters


def _check_text(text: str) -> tuple[str, str, str]:
    """The state, the reason and the input of a `check` entry: `passed`, or `<state>: <reason>;
    checkable with: <input>`."""
    if text == "passed":
        return text, "", ""
    state, _, rest = text.partition(": ")
    reason, _, needs = rest.rpartition("; checkable with: ")
    return state, reason, needs


def checks_table(ledger: Ledger) -> list[str]:
    """The `check` entries; each state names the input that would make it checkable."""
    found = _index(ledger)
    rows = []
    for name in CHECK_NAMES:
        state, reason, needs = _check_text(found[make("check", name=name, stat="state")].text)
        rows.append([SHORT_NAMES[name], state, escape_prose(reason), needs])
    passed, failed, unread = (
        found[make("check", name="(all)", stat=stat)].text
        for stat in ("n_passed", "n_failed", "n_not_checkable")
    )
    return [
        *_table(["check", "state", "reason", "checkable with"], rows),
        "",
        f"{passed} passed, {failed} failed, {unread} not checkable",
    ]


def parameters_table(ledger: Ledger) -> list[str]:
    """The `parameters` entries."""
    found = _index(ledger)
    rows = []
    for parameter in PARAMETERS:
        entry = found[make("parameters", name=parameter.name, stat=parameter.stat)]
        value = entry.text + ("%" if entry.unit == "percent" else "")
        rows.append([code_span(parameter.name), value, parameter.used_by, parameter.note])
    return _table(["name", "value", "used by", "note"], rows)


# ----------------------------------------------------------------------------- movement, splits


def movement_table(ledger: Ledger) -> list[str]:
    """The `movement` entries: one row for each metric and window, in the columns of a rate (the
    change in percentage points) when the ledger holds a change in points, else of an additive
    headline."""
    found = _index(ledger)
    rate = any(keys["stat"] == "change_pp" for _, keys in _entries_of(ledger, "movement"))
    heads = _RATE_HEADS if rate else _MOVEMENT_HEADS
    rows = []
    for metric, win in dict.fromkeys(
        (keys["metric"], keys["win"]) for _, keys in _entries_of(ledger, "movement")
    ):
        held = _held_by(found, "movement", win)
        cells = [
            _show(found.get(make("movement", metric=metric, win=win, seg="all", stat=stat)), held)
            for stat in heads
        ]
        rows.append([escape_prose(metric), _WINDOW_WORDS[win], *cells])
    return _table(["metric", "window", *heads.values()], rows)


def range_table(ledger: Ledger) -> list[str]:
    """The `range` entries: a row for each series and window, in the columns of a rate (the change
    in percentage points) when the ledger holds a change in points, else of an additive headline,
    and how to read them. Empty when the run has no range."""
    found = _index(ledger)
    rate = any(keys["stat"] == "change_pp" for _, keys in _entries_of(ledger, "movement"))
    heads = _RANGE_RATE_HEADS if rate else _RANGE_HEADS
    rows = []
    for metric, seg, win in dict.fromkeys(
        (keys["metric"], keys["seg"], keys["win"]) for _, keys in _entries_of(ledger, "range")
    ):
        held = _held_by(found, "range", win)
        cells = [
            _show(found.get(make("range", metric=metric, win=win, seg=seg, stat=stat)), held)
            for stat in heads
        ]
        rows.append([escape_prose(metric), escape_prose(seg), _WINDOW_WORDS[win], *cells])
    if not rows:
        return []
    return [*_table(["metric", "series", "window", *heads.values()], rows), "", RANGE_NOTE]


def onset_lines(ledger: Ledger) -> list[str]:
    """A line for each series of the current window that has an onset, the shares of series with
    no change that have one beside the run's number of earlier changes, and the sentence that an
    onset is no test. Empty when no figure of an onset is there to print; a withheld one is not."""
    series: dict[str, dict[str, Entry]] = {}
    for entry, keys in _entries_of(ledger, "range"):
        if keys["win"] == "W1" and not entry.withheld:
            series.setdefault(keys["seg"], {})[keys["stat"]] = entry
    lines = []
    for seg, cells in series.items():
        if "onset" in cells:
            who = "the total" if seg == "all" else escape_prose(seg.partition("=")[2])
            days = f"; onset days: {cells['onset_days'].text}" if "onset_days" in cells else ""
            lines.append(f"- onset of {who}: {cells['onset'].text}{days}")
    if not lines:
        return []
    headline = _HEADLINE_RATE.format(n=series["all"]["n"].text)
    return [*lines, "", *_ONSET_RATES, headline, "", ONSET_SENTENCE]


def split_tables(ledger: Ledger, computed: Computed | None) -> list[str]:
    """Every row of each split, labelled marginal, the crossed cells last; for a ratio, the effects
    beneath each split (a dimension's end with the number of values beyond the top) and the effects
    of the numerator and the denominator at the end.
    A split with more values than the top is printed with each row beyond the top from `computed`
    in place of the row the ledger folds them into."""
    found = _index(ledger)
    splits: dict[str, dict[str, dict[str, Entry]]] = {}
    for entry, keys in _entries_of(ledger, "split"):
        splits.setdefault(keys["dim"], {}).setdefault(keys["seg"], {})[keys["stat"]] = entry
    held = _held_by(found, "split", "W1")
    typed = {split.dim: split for split in computed.additive} if computed else {}
    metric = computed.header.metric if computed else ""
    lines: list[str] = []
    for dim, segs in splits.items():
        if lines:
            lines.append("")
        if dim == _TOTAL:
            lines.append(f"no segments: {_effects(segs['all'], _OVERALL, held)}")
        elif "rate_effect_pp" in segs.get("all", {}):  # a ratio's split: its whole is its effects
            lines += _ratio_block(dim, segs, computed, held)
        else:
            lines += _split_block(dim, segs, typed.get(dim), held, metric)
    return lines


def _effects(whole: Mapping[str, Entry], stats: Mapping[str, str], held: str) -> str:
    """`<words>: <the text of the entry>; ...` for each statistic of a whole, `withheld` and why
    in place of the text of an entry that has none. The names of segments, which a file gives,
    are escaped."""
    return "; ".join(
        f"{words}: {escape_prose(_show(whole.get(stat), held))}" for stat, words in stats.items()
    )


def _ratio_block(
    dim: str,
    segs: Mapping[str, Mapping[str, Entry]],
    computed: Computed | None,
    held: str,
) -> list[str]:
    """A ratio split: a row for each segment in rank order, the rows beyond the top in place of the
    row the ledger folds them into, then the effects of the whole and the number of values beyond
    the top. The crossed cells have the effects only. The reading rule follows a reversal."""
    whole = segs["all"]
    crossed = dim == _CROSSED
    lines = [MARGINAL, ""]
    if crossed:
        lines.append(f"crossed cells (effects only): {_effects(whole, _EFFECTS, held)}")
    else:
        beyond = ratio_cells(computed, dim, segs) if computed else {}
        shown = {
            seg: [_show(cells.get(stat), held) for stat in _RATIO_STATS]
            for seg, cells in segs.items()
            if seg != "all"
        }
        if beyond:
            shown.pop(f"{dim}=(other)", None)
        for seg, cells in beyond.items():
            shown[seg] = [
                _withheld(held) if held else cells.get(stat, "n/a") for stat in _RATIO_STATS
            ]
        rows = [[escape_prose(seg.removeprefix(f"{dim}=")), *cells] for seg, cells in shown.items()]
        heads = [escape_prose(dim), *_RATIO_STATS.values()]
        lines += [*_table(heads, rows), "", _effects(whole, {**_EFFECTS, **_BEYOND}, held)]
    if whole["reversal"].text == "yes":
        lines += ["", REVERSAL_READING]
    return lines


def _split_block(
    dim: str,
    segs: Mapping[str, Mapping[str, Entry]],
    typed: AdditiveSplit | None,
    held: str,
    metric: str,
) -> list[str]:
    crossed = dim == _CROSSED
    stats = _CROSSED_STATS if crossed else tuple(_SPLIT_STATS)
    whole = segs.get("all", {})
    flag = whole.get("shares_withheld")
    # a dimension says in its own entries whether the gross floor holds back its shares; the
    # crossed cells say it in the typed split only, and without it the reason is not known
    gross = flag.text == "yes" if flag is not None else getattr(typed, "shares_withheld", None)
    floor = {None: "", True: "gross floor", False: "share floor"}[gross]
    shown = {
        seg: {
            stat: _show(entry, held, floor if stat == "share_of_change" else "")
            for stat, entry in cells.items()
        }
        for seg, cells in segs.items()
        if seg != "all"
    }
    if typed is not None:
        beyond = [row for row in typed.rows if row.seg not in segs]
        if beyond:
            shown.pop("(other)" if crossed else f"{dim}=(other)", None)
        for row in beyond:
            shown[row.seg] = _typed_cells(metric, typed, row, held, floor)
    rows = [
        [
            escape_prose(seg if crossed else seg.removeprefix(f"{dim}=")),
            *(cells.get(stat, "n/a") for stat in stats),
        ]
        for seg, cells in shown.items()
    ]
    heads = [escape_prose("cell" if crossed else dim), *(_SPLIT_STATS[stat] for stat in stats)]
    lines = [MARGINAL, "", *_table(heads, rows)]
    if not crossed:
        residual, cuts, shares = (_show(whole.get(stat), held) for stat in _WHOLE_STATS)
        lines += [
            "",
            f"residual: {residual}; values beyond the top: {cuts}; shares withheld: {shares}",
        ]
    return lines


def _typed_cells(
    metric: str, split: AdditiveSplit, row: AdditiveRow, held: str, floor: str
) -> dict[str, str]:
    """The cells of a row that has no entry: its figures written by the writer of the entries, a
    share under its floor withheld, and every cell withheld when a failed check holds the split."""
    cells = {}
    for stat in _SPLIT_STATS:
        value = getattr(row, stat)
        if held:
            cells[stat] = _withheld(held)
        elif value is None:
            cells[stat] = _withheld("", floor) if stat == "share_of_change" else "n/a"
        else:
            location = make("split", metric=metric, win="W1", dim=split.dim, seg=row.seg, stat=stat)
            cells[stat] = number_fact(location, stat_class("split", stat), value).text
    return cells


def funnel_table(ledger: Ledger) -> list[str]:
    """The `funnel` entries: a row for each step but the first. Empty when the run has no funnel."""
    found = _index(ledger)
    steps: dict[str, dict[str, Entry]] = {}
    for entry, keys in _entries_of(ledger, "funnel"):
        steps.setdefault(keys["step"], {})[keys["stat"]] = entry
    held = _held_by(found, "funnel", "W1")
    rows = [
        [escape_prose(step), *(_show(cells.get(stat), held) for stat in _FUNNEL_HEADS)]
        for step, cells in steps.items()
    ]
    return _table(["step", *_FUNNEL_HEADS.values()], rows) if rows else []


def looks_line(ledger: Ledger) -> list[str]:
    """`<k> of <m> looks exceeded` from the `looks` entries; empty when the run has none."""
    counts = {keys["stat"]: entry.text for entry, keys in _entries_of(ledger, "looks")}
    return [f"{counts['k']} of {counts['m']} looks exceeded"] if counts else []


# ----------------------------------------------------------------------------- the change log

_EVENT_HEADS: Final[tuple[str, ...]] = (
    "event",
    "date",
    "kind",
    "scope",
    "name",
    "onset",
    "lag from start (days)",
    "lag from end (days)",
    "in window",
    "scope moved",
    "scope share %",
    "overlaps",
    "evidence level",
    "chance count",
)
_RELATION_CELLS: Final[tuple[str, ...]] = (
    "onset",
    "lag_start",
    "lag_end",
    "in_window",
    "scope_moved",
    "scope_share",
    "overlaps",
)


def events_table(ledger: Ledger) -> list[str]:
    """The log, a row for each event in the log's order, with what its relation says of it, the
    evidence level (1 when the onset is in the window and the scope moved, else 0) and the chance
    count beside it; then the caveat of the log. An event the ledger holds no relation of reads
    `scope not checkable`. Empty when the run has no log."""
    found = _index(ledger)
    relations: dict[str, dict[str, Entry]] = {}
    series: dict[str, str] = {}
    for entry, keys in _entries_of(ledger, "relation"):
        relations.setdefault(keys["ev"], {})[keys["stat"]] = entry
        series[keys["ev"]] = keys["seg"]
    chances: dict[str, dict[str, Entry]] = {}
    for entry, keys in _entries_of(ledger, "candidates"):
        chances.setdefault(keys["seg"], {})[keys["stat"]] = entry
    held = _held_by(found, "relation", "W1")
    rows = []
    for entry, keys in _entries_of(ledger, "event"):
        if keys["stat"] != "description":
            continue
        # the id, the days, the kind and the scope hold no ` | `, and the name takes the rest
        ev, days, kind, scope, name = [*entry.text.split(" | ", 4), "", "", "", "", ""][:5]
        read = relations.get(ev, {})
        cells = [_show(read.get(stat), held) for stat in _RELATION_CELLS]
        rows.append(
            [
                *(escape_prose(text) for text in (ev, days, kind, scope, name)),
                *cells,
                _evidence_level(read, held),
                _chance_count(found, chances.get(series[ev]), held) if read else "n/a",
            ]
        )
    caveat = found.get(make("coverage", stat="caveat"))
    if caveat is None:
        return []
    return [*_table(_EVENT_HEADS, rows), "", escape_prose(caveat.text)]


def _evidence_level(read: Mapping[str, Entry], held: str) -> str:
    if not read:
        return "scope not checkable"
    in_window, moved = read["in_window"], read["scope_moved"]
    if in_window.withheld or moved.withheld:
        return _withheld(held)
    return "1" if (in_window.text, moved.text) == ("yes", "yes") else "0"


def _chance_count(found: Mapping[str, Entry], counts: Mapping[str, Entry] | None, held: str) -> str:
    """How often a window of L days up to a day holds as many events as the onset's has."""
    if not counts:
        return "no onset date"
    if any(entry.withheld for entry in counts.values()):
        return _withheld(held)
    wanted, checked, at_least = (
        counts[stat].text for stat in ("n_in_L", "n_days_checked", "n_days_at_least")
    )
    days = found[make("parameters", name="L", stat="value")].text
    return (
        f"{at_least} of {checked} days had {wanted} or more listed events"
        f" in the {days} days up to them"
    )


# ----------------------------------------------------------------------------- Not shown


def blocker_line(blocker: Blocker) -> str:
    """The line `- <code>: <text> Clears with: <input>.` that the final text must hold. The text
    ends in a full stop; the clearing input is the code's own words and keeps its code spans."""
    text = escape_prose(blocker.text)
    stop = "" if text.endswith(".") else "."
    return f"- {blocker.code}: {text}{stop} Clears with: {blocker.clears}."


def not_shown(gates: Gates) -> list[str]:
    """Every blocker with its clearing input."""
    return [blocker_line(blocker) for blocker in blockers_printed(gates)]


# ----------------------------------------------------------------------------- model sentences

# What `none` would be tested by: it predicts nothing, so no entry can fit it.
_NO_PREDICTION: Final[str] = "a test needs client and server counts; break location by install day"


def fit_line(ledger: Ledger, gates: Gates, sentence: Sentence) -> str:
    """The fit of a hypothesis, as a list item like the entries under it (a line that is no item
    would join the last of them when the page is drawn): its cause kind and prediction, the fit as
    code reads it, the entries that the fit read and the check. The fit of a sentence that names
    an event is the one that the gate of that event holds, which reads the event's relation; any
    other is read here from the entries of the segment the sentence declares (`all` when it
    declares none). A prediction that is `none` is always `cannot_say`, and the line names what
    would test it. A hypothesis that was kept has a cause kind and a check; an event that the
    gates do not hold, or one that holds no fit of the prediction, is a bug of the run and
    raises KeyError."""
    predicts = sentence.predicts or "none"
    if sentence.event is not None and predicts != "none":
        held = {(gate.ev, f.predicts): f for gate in gates.events for f in gate.fits}
        fit = held[(sentence.event, predicts)]
    else:  # the headline kind is read only for an event
        fit = hypotheses.fit(
            ledger,
            predicts,
            scope=sentence.segment or "all",
            event=sentence.event,
            headline_kind="additive",
        )
    detail = _NO_PREDICTION if predicts == "none" else fit.detail
    state = f"{fit.state} ({escape_prose(detail)})" if detail else fit.state
    return (
        f"  - fit: {sentence.cause_kind}, {predicts}: {state}; "
        f"entries read: {', '.join(fit.reads) or 'none'}; "
        f"check: {escape_prose(sentence.check)}"
    )


def support_line(sentence: Sentence, *, fall: bool) -> str:
    """What a `run_check` expects to see, written from its typed `expect` and from the check, never
    from the words of the sentence, as a list item like the fit line. A rollback or a pause is
    expected to bring the metric back inside its usual range; any other check compares a holdout
    with the exposed group, in which a fall is expected to be higher in the holdout and a rise
    lower. `fall` says whether the headline fell."""
    expect = sentence.expect
    scope = f"{escape_prose(expect.metric)} for {escape_prose(expect.segment)}"
    if sentence.check in ("rollback", "pause"):
        return (
            f"  - support: {scope} is back inside its usual range within "
            f"{expect.within_days} days"
        )
    return (
        f"  - support: {scope} is {'higher' if fall else 'lower'} in the holdout than in the "
        f"exposed group after {expect.duration_weeks} weeks, with {expect.share_percent}% of the "
        "scope held out"
    )


def not_supported(dropped: tuple[Dropped, ...]) -> list[str]:
    """The sentences that failed a check after the repairs, each by its number, its section and the
    rules it broke, then one line for the place of each problem. Never the text of a sentence or the
    words of a problem: a model wrote both."""
    lines: list[str] = []
    for item in dropped:
        sentence = item.sentence
        codes = ", ".join(dict.fromkeys(problem.code for problem in item.problems))
        lines.append(f"- {sentence.id} ({sentence.section}): rules {codes}")
        lines += [
            f"  - [{problem.code}] {escape_prose(problem.where)}" for problem in item.problems
        ]
    return lines
```

<!-- file: analyst-iv-diagnose/src/analyst_iv_diagnose/report.py -->
```python
# Origin: slice 1's report.py as its plan tree wrote it (commit d9a6907; not on main).
# Kept as written there: Status, _section, ENTRY_TEXT_CHARS.
# Adapted here: REPORT_VERSION, OUTPUT_NAMES, render_markdown, _headline, _inputs, _mapping,
# _questions, _entry, _sentence, _sentences, _attempt_line, _provenance, _attempts_json,
# _dropped_json, _gates_json, render_json, missing_blockers, write_outputs.
# New here: _blocks, _write_part.
"""The report: diagnosis.md and diagnosis.json from one Diagnosis, the check of the final text and
the files.

Every table is printed by `tables` from ledger entries; this module orders the sections and writes
a line of its own only where no table fits: the headline, Inputs, Questions, the lines that follow
the Mapping block, the sentences of the draft with the entries they cite, and Provenance. A section
is written only when it has something to put in it. A string that a file or a model wrote reaches
the Markdown through `escape_prose` or `code_span`, and the JSON holds it as it is. A run that
stopped for answers prints what it knows.
"""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any, Final, Literal

from analyst_iv import __version__ as ANALYST_IV_VERSION

from analyst_iv_diagnose import __version__ as VERSION
from analyst_iv_diagnose.computed_table import Computed, number_fact, words_fact
from analyst_iv_diagnose.draft import ClosedSets, DraftReport, Dropped, Sentence
from analyst_iv_diagnose.gates import ACTIONS, EventGate, Gates
from analyst_iv_diagnose.header import HEADER_KEYS, Header
from analyst_iv_diagnose.ledger import InputRecord, Ledger
from analyst_iv_diagnose.locations import family_of, make
from analyst_iv_diagnose.parameters import Parameter, Section
from analyst_iv_diagnose.problems import Question
from analyst_iv_diagnose.repair import Attempt, AttemptLog
from analyst_iv_diagnose.tables import (
    checks_table,
    code_span,
    events_table,
    fit_line,
    funnel_table,
    looks_line,
    mapping_block,
    movement_table,
    not_shown,
    not_supported,
    onset_lines,
    parameters_table,
    range_table,
    split_tables,
    window_before,
)
from analyst_iv_diagnose.tables import escape_prose as escape_prose  # re-exported

Status = Literal["ok", "trimmed", "needs_answers"]
REPORT_VERSION: Final[int] = 1
OUTPUT_NAMES: Final[tuple[str, str]] = ("diagnosis.md", "diagnosis.json")
# A cited entry is printed up to this many characters, then cut.
ENTRY_TEXT_CHARS = 300
_CUT = "..."
# The rules of the verifier, which a draft that was kept has passed: D1 to D19.
_RULES: Final[tuple[str, ...]] = tuple(f"D{n}" for n in range(1, 20))

_NO_MODEL: Final[str] = "no model: the premise and the draft were not requested"
# The kinds of run, by what the run did: what the headline says and what Provenance says.
_RUN_WORDS: Final[dict[str, str]] = {
    "stopped": "stopped: answers are needed",
    "no_model": _NO_MODEL,
    "live": "with a model",
    "replayed": "replayed from {origin} answers",
}
_ANSWER_WORDS: Final[dict[str, str]] = {
    "stopped": "none were used; the run stopped for answers.",
    "no_model": "none were asked (--no-model).",
    "live": "from a live model call; nothing was replayed.",
    "replayed": "replayed from {origin} replay files; no model was called.",
}
_PREMISE_WORDS: Final[dict[str, str]] = {
    "no brief": "no brief",
    "read": "read",
    "none": _NO_MODEL,  # a brief was given and no premise was read
}


@dataclass(frozen=True, kw_only=True)
class Diagnosis:
    """Everything one run produced and the report prints."""

    header: Header | None  # None when a question stopped the run before the header was usable
    records: tuple[InputRecord, ...]
    ledger: Ledger
    computed: Computed | None  # the typed splits: the printed table holds rows beyond the top
    gates: Gates | None
    closed: ClosedSets | None  # the closed sets of a run that drafts
    kept: DraftReport | None  # the draft that passed the checks; None for a run that asked no model
    dropped: tuple[Dropped, ...]  # the sentences that did not
    questions: tuple[Question, ...]
    logs: tuple[AttemptLog, ...]  # the premise task, then the draft
    parameters: tuple[Parameter, ...]  # the rows the run used: the 14 values, then the six lists
    no_model: bool
    replay_origin: str | None = None  # "hand-written", or None for a live run
    notes: tuple[str, ...] = ()  # what was not read, in words: `Inputs.notes`


# ----------------------------------------------------------------------------- Markdown


def _section(title: str, body: list[str]) -> list[str]:
    return [f"## {title}", "", *body, ""]


def render_markdown(diagnosis: Diagnosis) -> str:
    """The sections in order; a section is written only when it has something to put in it."""
    ledger = diagnosis.ledger
    sections = (
        ("Inputs", _inputs(diagnosis)),
        ("Mapping", _mapping(diagnosis)),
        ("Questions", _questions(diagnosis)),
        ("Data checks", checks_table(ledger) if _holds(ledger, "check") else []),
        ("Parameters", parameters_table(_parameter_ledger(diagnosis.parameters))),
        ("Premise", _sentences(diagnosis, "premise")),
        (
            "What moved",
            _blocks(
                movement_table(ledger) if _holds(ledger, "movement") else [],
                _sentences(diagnosis, "what_moved"),
            ),
        ),
        (
            "Outside the usual range?",
            _blocks(
                range_table(ledger),
                onset_lines(ledger),
                looks_line(ledger),
                _sentences(diagnosis, "range"),
            ),
        ),
        (
            "Where",
            _blocks(split_tables(ledger, diagnosis.computed), _sentences(diagnosis, "where")),
        ),
        ("Funnel", funnel_table(ledger)),
        ("What coincides", _blocks(events_table(ledger), _sentences(diagnosis, "coincides"))),
        ("Reasons", _sentences(diagnosis, "reasons")),
        ("Conclusions", _sentences(diagnosis, "conclusions")),
        ("Recommendations", _sentences(diagnosis, "recommendations")),
        ("Not shown", [] if diagnosis.gates is None else not_shown(diagnosis.gates)),
        ("Not supported", not_supported(diagnosis.dropped)),
        ("Provenance", _provenance(diagnosis)),
    )
    lines = [*_headline(diagnosis), ""]
    for title, body in sections:
        if body:
            lines += _section(title, body)
    return "\n".join(lines).rstrip("\n") + "\n"


def _holds(ledger: Ledger, family: str) -> bool:
    """Whether the ledger holds an entry of the family: a run that stopped holds none computed."""
    return any(family_of(entry.location) == family for entry in ledger)


def _blocks(*blocks: list[str]) -> list[str]:
    """The blocks that have lines, one blank line between them."""
    lines: list[str] = []
    for block in blocks:
        if block:
            lines += ["", *block] if lines else block
    return lines


def _entry(ledger: Ledger, cite: str) -> str:
    """A cited entry as the reader sees it: id, trust, then its label and text, which are cut at
    ENTRY_TEXT_CHARS. What a file wrote in them is escaped; the JSON holds the whole entry."""
    entry = ledger.get(cite)
    if entry is None:  # the verifier refuses a cite that is no entry before a draft is kept
        raise KeyError(f"{cite} is not in the ledger")
    text = f"{entry.label}: {entry.text}" if entry.label else entry.text
    if len(text) > ENTRY_TEXT_CHARS:
        text = text[:ENTRY_TEXT_CHARS] + _CUT
    return f"{entry.id} [{entry.trust}] {escape_prose(text)}"


def _sentence(diagnosis: Diagnosis, sentence: Sentence) -> list[str]:
    """The sentence with its kind, segment and event, a line for each entry it cites (each once)
    and, for a hypothesis in Reasons, its fit line."""
    tags = [
        sentence.kind,
        *(escape_prose(tag) for tag in (sentence.segment, sentence.event) if tag),
    ]
    lines = [f"- {sentence.id} ({', '.join(tags)}): {escape_prose(sentence.text)}"]
    lines += [f"  - {_entry(diagnosis.ledger, cite)}" for cite in sentence.distinct_cites]
    if sentence.section == "reasons" and diagnosis.gates is not None:
        lines.append(fit_line(diagnosis.ledger, diagnosis.gates, sentence))
    return lines


def _sentences(diagnosis: Diagnosis, section: Section) -> list[str]:
    """The kept sentences of one section, in the order of the answer. Recommendations come in the
    order of their actions (D16), and in the order of the answer within one action."""
    if diagnosis.kept is None:
        return []
    found = diagnosis.kept.in_section(section)
    if section == "recommendations":
        found = tuple(sorted(found, key=lambda sentence: ACTIONS.index(sentence.action)))
    return [line for sentence in found for line in _sentence(diagnosis, sentence)]


def _status(diagnosis: Diagnosis) -> Status:
    if diagnosis.questions:
        return "needs_answers"
    return "trimmed" if diagnosis.dropped else "ok"


def _kind(diagnosis: Diagnosis) -> str:
    """What the run did, as the keys of the two tables of words say it."""
    if diagnosis.questions:
        return "stopped"
    if diagnosis.no_model:
        return "no_model"
    return "live" if diagnosis.replay_origin is None else "replayed"


def _words(table: dict[str, str], diagnosis: Diagnosis) -> str:
    origin = escape_prose(diagnosis.replay_origin or "")
    return table[_kind(diagnosis)].format(origin=origin)


def _headline(diagnosis: Diagnosis) -> list[str]:
    """The title, then the status and the kind of run."""
    title = "# Analyst's IV diagnosis"
    if diagnosis.header is not None:
        title += f": {escape_prose(diagnosis.header.metric)}"
    status = _status(diagnosis)
    if status == "trimmed":
        status = f"trimmed ({len(diagnosis.dropped)} sentence(s) not supported)"
    return [title, "", f"- status: {status}", f"- run: {_words(_RUN_WORDS, diagnosis)}"]


def _inputs(diagnosis: Diagnosis) -> list[str]:
    files = [
        f"- {escape_prose(item.file)}: {item.kind}, {item.bytes:,} bytes, sha256 {item.sha256}"
        for item in diagnosis.records
    ]
    return files + [f"- {escape_prose(note)}" for note in diagnosis.notes]


def _mapping(diagnosis: Diagnosis) -> list[str]:
    """What is known of the header, then what the run did not use of it and the premise."""
    header, computed, gates = diagnosis.header, diagnosis.computed, diagnosis.gates
    if header is None:
        return []
    lines = mapping_block(header, diagnosis.closed, header_source=header.source)
    if computed is not None:  # only a run that read its files can say that a key was not read
        if header.retention is not None and not computed.retention:
            lines.append(f"- not used: {code_span('retention.*')} (no retention table was read)")
        if header.players is not None and computed.lifecycle is None:
            lines.append(f"- not used: {code_span('players.*')} (no players file was read)")
    if gates is not None:
        lines.append(f"- premise: {_PREMISE_WORDS[gates.premise_state]}")
    return lines


def _questions(diagnosis: Diagnosis) -> list[str]:
    return [
        f"- {question.kind}, {code_span(question.path)}: {escape_prose(question.text)}"
        for question in diagnosis.questions
    ]


def _parameter_ledger(parameters: tuple[Parameter, ...]) -> Ledger:
    """The `parameters` entries of the run, written as the ledger's own are: a run that stopped has
    no entry of the computed families, and its report prints the parameters all the same."""
    written = []
    for parameter in parameters:
        location = make("parameters", name=parameter.name, stat=parameter.stat)
        if isinstance(parameter.value, str):
            written.append(words_fact(location, parameter.text))
        else:
            written.append(number_fact(location, parameter.klass, parameter.value))
    return Ledger().extended(written)


def _attempt_line(log: AttemptLog, attempt: Attempt) -> str:
    found = len(attempt.problems)
    outcome = f"{found} problem(s) to repair" if found else "no problems"
    return f"{log.stage} attempt {attempt.number}: {outcome}"


def _provenance(diagnosis: Diagnosis) -> list[str]:
    lines = [
        f"- Analyst's IV Diagnose {VERSION}",
        f"- Analyst's IV {ANALYST_IV_VERSION}",
        f"- Answers: {_words(_ANSWER_WORDS, diagnosis)}",
    ]
    attempts = [_attempt_line(log, a) for log in diagnosis.logs for a in log.attempts]
    if attempts:
        lines += ["", "Model calls:", "", *[f"- {line}" for line in attempts]]
    return lines


# ----------------------------------------------------------------------------- JSON


def _header_values(header: Header) -> dict[str, str]:
    """The keys of the header that hold a value, in the order of HEADER_KEYS: the values that
    `tables.mapping_block` prints, as they are."""
    values: dict[str, str | None] = {
        "metric": header.metric,
        "headline": header.headline,
        "definition": header.definition,
        "current": header.current.iso(),
        "base": header.base.iso(),
        "basis": header.basis,
        "aggregation": header.aggregation,
        "as_of": header.as_of.isoformat(),
        "data_through": header.data_through,
        "time_zone": header.time_zone,
        "funnel_steps": " > ".join(header.funnel_steps),
    }
    if (retention := header.retention) is not None:
        values |= {
            "retention.metric": retention.metric,
            "retention.kind": retention.kind,
            "retention.return_event": retention.return_event,
            "retention.anchor_event": retention.anchor_event,
            "retention.denominator": retention.denominator,
            "retention.window_model": retention.window_model,
            "retention.lag_days": str(retention.lag_days),
            "retention.ages": ", ".join(str(age) for age in retention.ages),
        }
    if (players := header.players) is not None:
        values |= {"players.active": players.active, "players.first_seen": players.first_seen}
    return {key: value for key in HEADER_KEYS if (value := values.get(key))}


def _mapping_json(diagnosis: Diagnosis) -> dict[str, Any]:
    header, gates = diagnosis.header, diagnosis.gates
    known: dict[str, Any] = dict.fromkeys(("header", "source", "windows", "basis"))
    if header is not None:
        before = window_before(header.base)
        known = {
            "header": _header_values(header),
            "source": header.source,
            "windows": {
                "current": header.current.iso(),
                "base": header.base.iso(),
                "before": None if before is None else before.iso(),
            },
            "basis": header.basis,
        }
    return {
        **known,
        "premise_state": None if gates is None else gates.premise_state,
        "closed_sets": None if diagnosis.closed is None else asdict(diagnosis.closed),
    }


def _event_json(event: EventGate) -> dict[str, Any]:
    return {
        "ev": event.ev,
        "state": event.state,
        "open": event.open,
        "conditions": [asdict(condition) for condition in event.conditions],
        "rivals": [asdict(rival) for rival in event.rivals],
        "fits": [asdict(fit) for fit in event.fits],
        "unread": list(event.unread),
        "line": event.line,
    }


def _gates_json(gates: Gates) -> dict[str, Any]:
    return {
        "checks": [
            {"name": c.name, "state": c.state, "reason": c.reason, "needs": c.needs}
            for c in gates.checks
        ],
        "range": asdict(gates.range),
        "blockers": [asdict(blocker) for blocker in gates.blockers],
        "premise_state": gates.premise_state,
        "actions": list(gates.actions),
        "events": [_event_json(event) for event in gates.events],
    }


def _attempts_json(diagnosis: Diagnosis) -> list[dict[str, Any]]:
    return [
        {
            "stage": log.stage,
            "attempts": [
                {
                    "number": a.number,
                    "model": a.response.model,
                    "answer": a.response.text,
                    "problems": [problem.line() for problem in a.problems],
                    "feedback_sent": list(a.feedback_sent),
                }
                for a in log.attempts
            ],
        }
        for log in diagnosis.logs
    ]


def _dropped_json(diagnosis: Diagnosis) -> list[dict[str, Any]]:
    """The dropped sentences by number, section and the code and place of each problem: not their
    text, and not the words of a problem. The raw answers are in `attempts`."""
    return [
        {
            "id": item.sentence.id,
            "section": item.sentence.section,
            "problems": [{"code": p.code, "where": p.where} for p in item.problems],
        }
        for item in diagnosis.dropped
    ]


def _default(value: object) -> str:
    """What `json.dumps` cannot write itself: a Fraction is the string `numerator/denominator`."""
    if isinstance(value, Fraction):
        return f"{value.numerator}/{value.denominator}"
    raise TypeError(f"{type(value).__name__} is not JSON serializable")


def render_json(diagnosis: Diagnosis) -> str:
    """The text of diagnosis.json: fixed key order, indent 2, no NaN, one final newline.

    The keys, in this order, are report_version, analyst_iv_diagnose_version, analyst_iv_version,
    status, replay_origin, inputs, mapping, questions, parameters, gates, ledger, sentences,
    dropped, verification and attempts. A run that stopped has the same keys, with gates null.
    The text of a file or a model is written as it is; a lone surrogate, which UTF-8 cannot write,
    is written as the JSON escape that reads back as the same string."""
    kept = diagnosis.kept
    document = {
        "report_version": REPORT_VERSION,
        "analyst_iv_diagnose_version": VERSION,
        "analyst_iv_version": ANALYST_IV_VERSION,
        "status": _status(diagnosis),
        "replay_origin": diagnosis.replay_origin,
        "inputs": [
            {"file": i.file, "kind": i.kind, "bytes": i.bytes, "sha256": i.sha256}
            for i in diagnosis.records
        ],
        "mapping": _mapping_json(diagnosis),
        "questions": [asdict(question) for question in diagnosis.questions],
        "parameters": [
            {"name": p.name, "stat": p.stat, "text": p.text, "used_by": p.used_by, "note": p.note}
            for p in diagnosis.parameters
        ],
        "gates": None if diagnosis.gates is None else _gates_json(diagnosis.gates),
        "ledger": diagnosis.ledger.to_json(),
        "sentences": [] if kept is None else [asdict(sentence) for sentence in kept.sentences],
        "dropped": _dropped_json(diagnosis),
        "verification": {
            "rules": [] if kept is None else list(_RULES),
            "problems_left": [],
            "blockers_missing": [],
        },
        "attempts": _attempts_json(diagnosis),
    }
    text = json.dumps(document, indent=2, ensure_ascii=False, allow_nan=False, default=_default)
    return (text + "\n").encode("utf-8", "backslashreplace").decode("utf-8")


# ----------------------------------------------------------------------------- the final text


def missing_blockers(text: str, must_hold: tuple[str, ...]) -> tuple[str, ...]:
    """The lines of `must_hold` that the final text does not print, in their order.

    A line is printed when some line of the text equals it once both are stripped: naming it in a
    sentence, quoting it or going on after it is not printing it. The text is cut at newlines
    only, so that a line separator inside a line (U+2028) cannot start a line of its own. The
    caller builds `must_hold` from the lines it made (the blocker lines, later the notices and
    the gate lines); a result that is not empty is a bug of the run, not a problem of a sentence.
    """
    held = {line.strip() for line in text.split("\n")}
    return tuple(line for line in must_hold if line.strip() not in held)


def _write_part(part: Path, text: str) -> None:
    """Write the text into a new file at `part`, never through a link that stands there: what stands
    at the name (a run that was killed left it, or someone planted it) is removed first, a link
    itself and not what it points to, and the file is created exclusively, which refuses a link
    that is planted after the removal."""
    part.unlink(missing_ok=True)
    descriptor = os.open(part, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o666)
    with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
        handle.write(text)


def write_outputs(
    diagnosis: Diagnosis, out_dir: str | Path, *, force: bool = False
) -> tuple[str, ...]:
    """Write diagnosis.md and diagnosis.json into out_dir; refuse to replace results without force.

    Both texts are made, and the folder is looked at, before anything is written, so a report
    that cannot be made leaves nothing, not even the folder. The two files are then written under
    temporary names, which needs permission to create new files in the folder, and renamed one
    after the other. A write that fails before the renames leaves no half-written file and the
    old results as they were. If the second rename fails (a full disk, a directory or an
    immutable file where diagnosis.json goes) the first file is in place already: a new
    diagnosis.md without a diagnosis.json or, with force, beside the old diagnosis.json. Nothing
    is rolled back (a rollback could fail too); the error names the file, and a run with force
    after the cause is mended replaces both. The folder may stay, empty, when it was made.

    Raises FileExistsError("{out_dir} already holds results; use --force to replace them").
    Returns the names written.
    """
    folder = Path(out_dir)
    if not force and any((folder / name).exists() for name in OUTPUT_NAMES):
        raise FileExistsError(f"{out_dir} already holds results; use --force to replace them")
    texts = (render_markdown(diagnosis), render_json(diagnosis))
    folder.mkdir(parents=True, exist_ok=True)
    parts = [folder / f".{name}.part" for name in OUTPUT_NAMES]
    try:
        for part, text in zip(parts, texts, strict=True):
            _write_part(part, text)
        for part, name in zip(parts, OUTPUT_NAMES, strict=True):
            os.replace(part, folder / name)
    finally:
        for part in parts:
            part.unlink(missing_ok=True)
    return OUTPUT_NAMES
```

<!-- file: analyst-iv-diagnose/src/analyst_iv_diagnose/cli.py -->
```python
# Origin: slice 1's cli.py as its plan tree wrote it (commit d9a6907; not on main).
# Kept as written there: _listed.
# Adapted here: EXIT_OK, EXIT_TRIMMED, EXIT_BAD_INPUT, EXIT_INTERNAL, EXIT_MODEL,
# EXIT_NEEDS_ANSWERS, OUTPUT_EXIT (was _EXIT), build_parser, _say, _diagnose (was _readout), main.
# New here: _proposer.
"""`analyst-iv-diagnose diagnose`: one flag per input role, the exit codes and the status line.

It does four things and nothing else: it makes the three checks that cost nothing (two flags that
contradict each other, an --out that is a file, an --out that already holds results) before
anything is paid for, makes the proposer that a model step will ask (a replay file, or the live
model; none with --no-model), runs `diagnose.run_diagnosis` and writes the two files it returns.
An --out that cannot be written in any other way (no permission, a folder to be made under a file)
is found only by the write, after the model calls.
Every status of the run is an exit status, so that a script can tell a complete diagnosis from a
trimmed one and from a stop for answers. Nothing is ever printed on stdout (but the version and the
help, which are argparse's own): progress, the last line and every error go to stderr, each as one
line (see `_say`).
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import replace
from pathlib import Path
from typing import Final

from analyst_iv.proposers import (
    DEFAULT_MODEL,
    AnthropicProposer,
    Proposer,
    ProposerError,
    ReplayProposer,
)

from analyst_iv_diagnose import __version__
from analyst_iv_diagnose.diagnose import DiagnoseRequest, run_diagnosis
from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.inputs import Role
from analyst_iv_diagnose.ledger import one_line
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from analyst_iv_diagnose.report import OUTPUT_NAMES, Status, write_outputs
from analyst_iv_diagnose.tables import _controls

EXIT_OK: Final[int] = 0
EXIT_TRIMMED: Final[int] = 1  # written, at least one sentence not supported
# With 3 and 4 no report file is written, and with 2 none is either but for one case: the two
# files are renamed one after the other, so a second rename that fails may leave a new
# diagnosis.md (see write_outputs). A report that cannot be made (3) leaves not even the folder.
EXIT_BAD_INPUT: Final[int] = 2  # an input cannot be used, bad flags, --out unusable
EXIT_INTERNAL: Final[int] = 3  # a bug
EXIT_MODEL: Final[int] = 4  # the model, or its replay, failed
EXIT_NEEDS_ANSWERS: Final[int] = 5  # questions listed in the report
OUTPUT_EXIT: Final[Mapping[Status, int]] = {
    "ok": EXIT_OK,
    "trimmed": EXIT_TRIMMED,
    "needs_answers": EXIT_NEEDS_ANSWERS,
}

# The flag of each input role that the command reads so far, in the order of --help. A role is
# added to the command by a line here: `inputs` reads all six already.
_ROLE_FLAGS: Final[Mapping[Role, str]] = {
    "header": "key: value lines in a Markdown or text file: what the metric is and which windows",
    "breakdown": "CSV, long form, one row per period and segment; needed unless the header says"
    " headline: retention",
    "brief": "Word, Markdown or text: what the person who asked believes about the move, read for"
    " the premise only (it maps no other input)",
    "changelog": "CSV: one row for each event that may have moved the metric (start, end, kind,"
    " scope, rollout_share, text); read for the events table, the relations and the blockers"
    " of the log",
}


def build_parser() -> argparse.ArgumentParser:
    """The parser: the subcommand `diagnose` with its flags and `--version`."""
    parser = argparse.ArgumentParser(
        prog="analyst-iv-diagnose",
        description=(
            "Reads the files of a metric that moved between two windows and writes a diagnosis "
            "of where it moved, in which code computes every figure and decides what may be "
            "said. Advisory only."
        ),
    )
    parser.add_argument("--version", action="version", version=f"analyst-iv-diagnose {__version__}")
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")
    command = commands.add_parser(
        "diagnose",
        help="read the files of a metric movement and write diagnosis.md and diagnosis.json",
        description=(
            "Exit status: 0 diagnosis.md and diagnosis.json were written and no sentence was "
            "dropped, 1 they were written and at least one sentence did not pass the checks and "
            "is listed under Not supported, 2 an input cannot be used, a flag is wrong, or --out "
            "holds results or cannot be written, 3 an internal error, "
            "4 the model or its replay failed (no credentials, a replay used up, an answer that "
            "stayed unusable), 5 the inputs do not give everything a diagnosis needs (the "
            "questions are in the report). With 3 and 4 no report file is written, and with 2 "
            "none is either but for one case: the two files are written under temporary names, "
            "which needs permission to create new files in --out, and renamed one after the "
            "other, so when the second rename fails (a full disk, a directory or an immutable "
            "file where diagnosis.json goes) a new diagnosis.md may already be in place, without "
            "a diagnosis.json or, with --force, beside the old diagnosis.json; the message names "
            "the file, and a run with --force after the cause is mended replaces both. An empty "
            "--out folder may stay when it was made and a file could not be written."
        ),
    )
    for role, words in _ROLE_FLAGS.items():
        command.add_argument(f"--{role}", metavar="FILE", help=words)
    command.add_argument(
        "--current",
        metavar="RANGE",
        help="the current window instead of the header's: an ISO range such as "
        "2026-11-23..2026-11-29, one ISO date, or an ISO week such as 2026-W48",
    )
    command.add_argument(
        "--base", metavar="RANGE", help="the window to compare it with, written the same way"
    )
    command.add_argument(
        "--no-model",
        action="store_true",
        help="ask no model: write the parts that code prints",
    )
    command.add_argument(
        "--replay",
        metavar="FILE",
        help="saved answers instead of a model: a JSON object of lists, one for each task"
        " (mapping, draft); cannot be used with --no-model",
    )
    command.add_argument(
        "--model",
        metavar="MODEL",
        default=DEFAULT_MODEL,
        help=f"the model to ask (default {DEFAULT_MODEL}); ignored with --replay",
    )
    command.add_argument(
        "--out",
        required=True,
        metavar="DIR",
        help="where diagnosis.md and diagnosis.json are written",
    )
    command.add_argument("--force", action="store_true", help="replace the results in --out")
    return parser


def _say(*lines: str) -> None:
    """Print each line to stderr as one line. What a file or a flag wrote is in the messages: a
    line break in it becomes a space, and a control character is written as \\uXXXX, so that no
    word of a file can start a line of its own (in particular one that starts with `status:`,
    which is the last line of a run that wrote its files and no other) or move the cursor."""
    for line in lines:
        print(_controls(one_line(line)), file=sys.stderr)


def _listed(problems: Iterable[str]) -> list[str]:
    return [f"  - {problem}" for problem in problems]


def _proposer(args: argparse.Namespace) -> Proposer | None:
    """The proposer that a model step will ask: none with --no-model, else the replay file or the
    live model (the SDK is imported on its first call, so no key is looked for here)."""
    if args.no_model:
        return None
    if args.replay is not None:
        try:
            return ReplayProposer.from_file(args.replay)
        except (RecursionError, ValueError) as error:
            # What from_file lets through: brackets nested deeper than the parser reads, and an
            # integer of more than 4,300 digits. A hostile file is a bad replay, not a bug.
            raise ProposerError(
                f"{args.replay}: cannot be read as a replay file: {error}"
            ) from error
    return AnthropicProposer(model=args.model)


def _diagnose(args: argparse.Namespace) -> int:
    if args.no_model and args.replay is not None:
        _say("analyst-iv-diagnose: error: --no-model and --replay cannot be used together")
        return EXIT_BAD_INPUT
    out = Path(args.out)
    # What costs nothing to check comes first: a file where the folder should be, results that are
    # already there. An --out that cannot be written in any other way is found by the write, after
    # the model calls.
    try:
        if out.exists() and not out.is_dir():
            _say(f"analyst-iv-diagnose: error: {out} exists and is not a folder")
            return EXIT_BAD_INPUT
        if not args.force and any((out / name).exists() for name in OUTPUT_NAMES):
            _say(
                f"analyst-iv-diagnose: error: {out} already holds results;"
                " use --force to replace them"
            )
            return EXIT_BAD_INPUT
    except OSError as error:  # a name too long, a folder that may not be looked into
        _say(f"analyst-iv-diagnose: error: --out cannot be used: {error}")
        return EXIT_BAD_INPUT
    request = DiagnoseRequest(
        paths={
            role: getattr(args, role) for role in _ROLE_FLAGS if getattr(args, role) is not None
        },
        current=args.current,
        base=args.base,
        no_model=args.no_model,
        max_repairs=DEFAULT_MAX_REPAIRS,
    )
    try:
        result = run_diagnosis(request, _proposer(args), on_attempt=_say)
    except InputError as error:
        # The message names the first problem; a file with several has them all listed.
        several = error.problems if len(error.problems) > 1 else ()
        _say(f"analyst-iv-diagnose: error: {error}", *_listed(several))
        return EXIT_BAD_INPUT
    except ProposerError as error:  # the model or its replay failed: nothing is written
        _say(f"analyst-iv-diagnose: error: {error}")
        return EXIT_MODEL
    diagnosis = result.diagnosis
    if args.replay is not None:  # the command says so: the file holds no record of its origin
        diagnosis = replace(diagnosis, replay_origin="hand-written")
    try:
        written = write_outputs(diagnosis, out, force=args.force)
    except OSError as error:  # --out cannot be written (results that appeared meanwhile too)
        _say(f"analyst-iv-diagnose: error: {error}")
        return EXIT_BAD_INPUT
    status = (
        f"trimmed ({len(result.diagnosis.dropped)} sentence(s) not supported)"
        if result.status == "trimmed"
        else result.status
    )
    _say(f"status: {status}; wrote {', '.join(written)} to {out}")
    return OUTPUT_EXIT[result.status]


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command and return its exit code; never raises."""
    try:
        args = build_parser().parse_args(argv)
    except SystemExit as stop:  # --version, --help or a bad flag: argparse has said what it had to
        return int(stop.code or 0)
    try:
        return _diagnose(args)
    except Exception as error:  # a bug here: say so, and do not look like a bad input
        _say(f"analyst-iv-diagnose: internal error: {type(error).__name__}: {error}")
        return EXIT_INTERNAL
```

Three earlier test files read the case through the pipeline, which now reads its log too, so each changes with it: the report's baseline gains the section What coincides, the rank test's stand-in for a log is a real event, and the claims test no longer writes the iOS range again since the run writes it. The rank test also gains one test of two rows, the least and the greatest earlier change of each of the case's countries, which no other test holds (the platforms' are in `CASE_SCOPES`). Its test of the usual-range section also types the four no-change rates that contract 4.3 gives beside the headline pair (not located 0.00% and 0.16%, `onset_days` above 7 in 0.01% and 6.69%), which `tables.py` prints on that line.

<!-- file: analyst-iv-diagnose/tests/test_report_sections.py -->
```python
"""What the report prints of a draft: the eight sections of the model's sentences, each in its
place; the sentence line and the lines of the entries it cites; the fit line under a hypothesis; the
sentences that were dropped, by code and place; the sentences and the closed sets in the JSON; the
closed sets in the Mapping block; and text of a model that cannot make structure or stand for a
printed line.

The case is the fixture of the rules (a ledger, gates and closed sets built by the real code), and a
Diagnosis is built by hand around it: the sentences are typed here and the verifier does not run.
The entries a sentence cites are found by where they stand in the ledger, never by their id, and
every expected line is typed. Nothing here needs a network, a key or a model.
"""

import json
import unicodedata
from dataclasses import replace

import pytest

from analyst_iv_diagnose.draft import ClosedSets, DraftReport, Dropped, Expect, Sentence
from analyst_iv_diagnose.gates import EventGate, blockers_printed
from analyst_iv_diagnose.hypotheses import Fit
from analyst_iv_diagnose.ledger import Fact
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.parameters import PARAMETERS
from analyst_iv_diagnose.problems import Problem
from analyst_iv_diagnose.report import Diagnosis, missing_blockers, render_json, render_markdown
from analyst_iv_diagnose.tables import blocker_line, mapping_block, support_line
from tests.rules_harness import fixture, id_of
from tests.test_report import (
    BLANK_LOOKING,
    HOSTILE,
    INVISIBLE,
    headings,
    section,
    shape,
)

METRIC = "Daily active players"
IOS = "platform=iOS"
SHARE_LABEL = "Daily active players, platform=iOS, current against base, share of change (percent)"
BASELINE = [
    "# Analyst's IV diagnosis: Daily active players",
    "## Mapping",
    "## Data checks",
    "## Parameters",
    "## What moved",
    "## Outside the usual range?",
    "## Where",
    "## What coincides",
    "## Not shown",
    "## Provenance",
]
KIND_OF = {"coincides": "coincides", "reasons": "hypothesis", "recommendations": "acts"}
# The typed fields that a kept sentence of these sections always has.
TYPED = {
    "reasons": {"cause_kind": "release_content", "check": "rollback"},
    "recommendations": {"action": "monitor"},
}

# ----------------------------------------------------------------------------- builders


@pytest.fixture(scope="module")
def case():
    """The case's ledger, gates and closed sets in a run that drafted and replayed its answers."""
    made = fixture("case")
    return Diagnosis(
        header=made.header,
        records=(),
        ledger=made.ledger,
        computed=None,
        gates=made.gates,
        closed=made.closed,
        kept=None,
        dropped=(),
        questions=(),
        logs=(),
        parameters=PARAMETERS,
        no_model=False,
        replay_origin="hand-written",
    )


@pytest.fixture(scope="module")
def at(case):
    """The ids of the entries that the tests cite, found by where each stands in the ledger."""

    def find(kind, **keys):
        return id_of(case.ledger, make(kind, **keys))

    split = {"metric": METRIC, "win": "W1", "dim": "platform", "seg": IOS}
    crossed = {"metric": METRIC, "win": "W1", "dim": "(crossed)", "seg": "platform=iOS;country=US"}
    one = {"metric": METRIC, "win": "W1", "seg": "all"}
    return {
        "change": find("movement", **one, stat="change_pct"),
        "position": find("range", **one, stat="position"),
        "share": find("split", **split, stat="share_of_change"),
        "base": find("split", **split, stat="share_base"),
        "own": find("split", **split, stat="own_change_pct"),
        "crossed": find("split", **crossed, stat="share_of_change"),
        "dates": find("window", win="W1", stat="dates"),
        "basis": find("window", win="W1", stat="basis"),
        "unchecked": find("check", name="(all)", stat="n_not_checkable"),
        "agrees": find("premise", stat="size_agrees"),
    }


def say(number, section_name, text, *cites, kind=None, **typed):
    """A sentence of the draft: every typed field unused but those that `typed` gives."""
    fields = dict.fromkeys(
        ("metric", "windows", "segment", "event", "age", "cause_kind", "predicts", "check")
    )
    fields |= {"expect": None, "action": None, **typed}
    return Sentence(
        id=f"S{number}",
        section=section_name,
        text=text,
        cites=cites,
        kind=kind or KIND_OF.get(section_name, "describes"),
        **fields,
    )


def hypothesis(number, segment, predicts, *cites, **typed):
    """A hypothesis of a release; its cause kind and its check are those of every test unless
    `typed` gives others."""
    fields = {"cause_kind": "release_content", "check": "rollback", **typed}
    return say(
        number,
        "reasons",
        "A release could hold it.",
        *cites,
        segment=segment,
        predicts=predicts,
        **fields,
    )


def printed(case, *sentences, **changes):
    """The report of the case with these sentences as the draft that was kept."""
    return render_markdown(replace(case, kept=DraftReport(sentences=sentences), **changes))


def lines_of(markdown):
    return markdown.split("\n")


# ----------------------------------------------------------------------------- sections


@pytest.mark.parametrize(
    ("name", "title", "after"),
    [
        pytest.param("premise", "Premise", "Parameters", id="premise"),
        pytest.param("what_moved", "What moved", None, id="what-moved"),
        pytest.param("range", "Outside the usual range?", None, id="range"),
        pytest.param("where", "Where", None, id="where"),
        pytest.param("coincides", "What coincides", None, id="coincides"),
        pytest.param("reasons", "Reasons", "What coincides", id="reasons"),
        pytest.param("conclusions", "Conclusions", "What coincides", id="conclusions"),
        pytest.param("recommendations", "Recommendations", "What coincides", id="recommendations"),
    ],
)
def test_a_sentence_is_printed_in_its_own_section_after_the_tables_of_that_section(
    case, name, title, after
):
    plain = render_markdown(case)
    sentence = say(1, name, "A sentence.", **TYPED.get(name, {}))
    head = f"- S1 ({sentence.kind}): A sentence."

    markdown = printed(case, sentence)

    expected = list(BASELINE)
    if after is not None:  # no table writes this section: its heading is new
        expected.insert(expected.index(f"## {after}") + 1, f"## {title}")
    assert headings(markdown) == expected
    tables = section(plain, title) if after is None else []
    start = len(tables) + bool(tables)  # the tables, a blank line, then the sentence
    assert section(markdown, title)[:start] == [*tables, *([""] if tables else [])]
    assert section(markdown, title)[start] == head
    assert lines_of(markdown).count(head) == 1


def test_every_section_of_the_draft_prints_its_sentences_and_the_entries_they_cite(case, at):
    plain = render_markdown(case)
    kept = (
        say(1, "premise", "The brief and the change agree.", at["agrees"], at["agrees"]),
        say(2, "what_moved", "The change is -7.99%.", at["change"]),
        say(3, "range", "The change is beyond all earlier changes.", at["position"]),
        say(
            4,
            "where",
            "The *iOS* share of the change is 107.5%.",
            at["share"],
            at["base"],
            kind="accounts",
            segment=IOS,
        ),
        say(5, "coincides", "ev1 is dated 2026-11-23.", at["dates"], segment=IOS, event="ev1"),
        say(6, "reasons", "A release could hold it.", at["share"], **TYPED["reasons"]),
        say(7, "conclusions", "One week is read against one week.", at["basis"]),
        say(8, "recommendations", "Give the change log.", at["unchecked"], action="provide_data"),
    )

    markdown = printed(case, *kept)

    assert headings(markdown) == [
        *BASELINE[:4],
        "## Premise",
        *BASELINE[4:8],
        "## Reasons",
        "## Conclusions",
        "## Recommendations",
        *BASELINE[8:],
    ]
    assert section(markdown, "Premise") == [
        "- S1 (describes): The brief and the change agree.",
        f"  - {at['agrees']} [computed] size agrees: yes: the brief's 8% and the computed -7.99% "
        "agree at the brief's rounding",
    ]
    assert section(markdown, "What moved") == [
        *section(plain, "What moved"),
        "",
        "- S2 (describes): The change is -7.99%.",
        f"  - {at['change']} [computed] Daily active players, current against base, change pct "
        "(percent): -7.99",
    ]
    assert section(markdown, "Outside the usual range?") == [
        *section(plain, "Outside the usual range?"),
        "",
        "- S3 (describes): The change is beyond all earlier changes.",
        f"  - {at['position']} [computed] Daily active players, current against base, position: "
        "beyond_all",
    ]
    assert section(markdown, "Where") == [
        *section(plain, "Where"),
        "",
        r"- S4 (accounts, platform=iOS): The \*iOS\* share of the change is 107.5%.",
        f"  - {at['share']} [computed] {SHARE_LABEL}: 107.5",
        f"  - {at['base']} [computed] Daily active players, platform=iOS, current against base, "
        "share base (percent): 71.2",  # S4 cites each entry once, in order
    ]
    assert section(markdown, "What coincides") == [
        *section(plain, "What coincides"),
        "",
        "- S5 (coincides, platform=iOS, ev1): ev1 is dated 2026-11-23.",
        f"  - {at['dates']} [computed] current against base, dates: base 2026-11-16..2026-11-22 "
        "(2026-W47); current 2026-11-23..2026-11-29 (2026-W48)",
    ]
    assert section(markdown, "Reasons")[:2] == [
        "- S6 (hypothesis): A release could hold it.",
        f"  - {at['share']} [computed] {SHARE_LABEL}: 107.5",
    ]
    assert section(markdown, "Conclusions") == [
        "- S7 (describes): One week is read against one week.",
        f"  - {at['basis']} [computed] current against base, basis: week_over_week",
    ]
    assert section(markdown, "Recommendations") == [
        "- S8 (acts): Give the change log.",
        f"  - {at['unchecked']} [computed] (all), n not checkable (number): 4",
    ]


@pytest.mark.parametrize(
    ("label", "text", "shown"),
    [
        pytest.param("", "x" * 300, "x" * 300, id="300-characters-are-whole"),
        pytest.param("", "x" * 301, "x" * 300 + "...", id="301-are-cut"),
        pytest.param("a label", "y" * 300, "a label: " + "y" * 291 + "...", id="the-label-counts"),
    ],
)
def test_the_text_of_a_cited_entry_is_cut_at_300_characters(case, label, text, shown):
    fact = Fact(label=label, text=text, file="brief.md", location="paragraph 9", trust="parsed")
    ledger = case.ledger.extended([fact])
    cited = id_of(ledger, "paragraph 9")

    markdown = printed(replace(case, ledger=ledger), say(1, "conclusions", "A sentence.", cited))

    assert section(markdown, "Conclusions")[1] == f"  - {cited} [parsed] {shown}"


def test_recommendations_come_in_the_order_of_their_actions_and_in_answer_order_within_one(case):
    answered = [
        "product_action",
        "investigate",
        "provide_data",
        "monitor",
        "investigate",
        "run_check",
        "fix_tracking",
        "rerun_when_complete",
    ]
    kept = [say(n, "recommendations", f"Do {a}.", action=a) for n, a in enumerate(answered, 1)]

    markdown = printed(case, *kept)

    assert [line for line in section(markdown, "Recommendations") if line] == [
        f"- S{n} (acts): Do {action}."
        for n, action in (
            (3, "provide_data"),
            (8, "rerun_when_complete"),
            (7, "fix_tracking"),
            (4, "monitor"),
            (2, "investigate"),
            (5, "investigate"),
            (6, "run_check"),
            (1, "product_action"),
        )
    ]


def test_a_sentence_that_cites_what_the_ledger_lacks_is_not_printed_without_its_cites(case):
    with pytest.raises(KeyError, match="E99999"):
        printed(case, say(1, "conclusions", "A sentence.", "E99999"))


# ----------------------------------------------------------------------------- the fit line


@pytest.mark.parametrize(
    ("segment", "predicts", "fit"),
    [
        pytest.param(
            IOS,
            "segment_holds_movement",
            "same sign, size not read (predicted by any cause confined to platform=iOS); "
            "entries read: {share}, {base}",
            id="a-segment-whose-share-is-above-its-share-of-the-base",
        ),
        pytest.param(
            "platform=Android",
            "segment_holds_movement",
            "cannot_say (the scope's share was not read); entries read: none",
            id="a-segment-whose-share-is-withheld",
        ),
        pytest.param(
            "platform=iOS;country=US",
            "segment_holds_movement",
            "cannot_say (the scope's share was not read); entries read: {crossed}",
            id="a-crossed-cell-has-no-share-of-the-base",
        ),
        pytest.param(
            IOS,
            "new_players_move_with_movement",
            "cannot_say (new players were not read); entries read: none",
            id="a-prediction-that-needs-entries-that-are-not-written",
        ),
        pytest.param(
            IOS,
            None,
            "cannot_say (a test needs client and server counts; break location by install day); "
            "entries read: none",
            id="a-hypothesis-with-no-prediction-can-say-nothing",
        ),
    ],
)
def test_a_hypothesis_has_its_fit_line_after_the_entries_it_cites(case, at, segment, predicts, fit):
    kept = hypothesis(1, segment, predicts, at["share"])

    reasons = section(printed(case, kept), "Reasons")

    assert reasons == [
        f"- S1 (hypothesis, {segment}): A release could hold it.",
        f"  - {at['share']} [computed] {SHARE_LABEL}: 107.5",
        f"  - fit: release_content, {predicts or 'none'}: {fit.format(**at)}; check: rollback",
    ]


def test_the_fit_of_a_sentence_about_an_event_is_the_fit_of_its_gate(case, at):
    read = Fit(
        predicts="rate_moves_with_movement",
        state="does_not_fit",
        unread=None,
        reads=(at["own"],),
        scope=IOS,
        detail="the point estimate of platform=a|b has the opposite sign",
    )
    gate = EventGate(
        ev="ev1",
        conditions=(),
        state="open",
        open=True,
        rivals=(),
        fits=(read,),
        unread=(),
        line="",
    )
    kept = (
        hypothesis(1, None, "rate_moves_with_movement", event="ev1"),
        hypothesis(2, None, None, event="ev1"),
    )

    reasons = section(printed(case, *kept, gates=replace(case.gates, events=(gate,))), "Reasons")

    assert reasons == [
        "- S1 (hypothesis, ev1): A release could hold it.",
        r"  - fit: release_content, rate_moves_with_movement: does_not_fit (the point estimate of "
        rf"platform=a\|b has the opposite sign); entries read: {at['own']}; check: rollback",
        "- S2 (hypothesis, ev1): A release could hold it.",
        "  - fit: release_content, none: cannot_say (a test needs client and server counts; break "
        "location by install day); entries read: none; check: rollback",
    ]


def test_a_hypothesis_outside_the_reasons_has_no_fit_line(case):
    asked = hypothesis(2, IOS, "segment_holds_movement", action="investigate")
    asked = replace(asked, section="recommendations")

    markdown = printed(case, hypothesis(1, IOS, "segment_holds_movement"), asked)

    fits = [line for line in lines_of(markdown) if line.startswith("  - fit:")]
    assert len(fits) == 1 and fits[0] in section(markdown, "Reasons")


def check_of(check, **expect):
    """A `run_check` sentence of iOS whose typed expectation is `expect` (unused values `none`)."""
    return say(
        1,
        "recommendations",
        "Run a check.",
        check=check,
        action="run_check",
        expect=Expect(
            metric=METRIC,
            segment=IOS,
            **{
                "relation": "none",
                "within_days": "none",
                "share_percent": "none",
                "duration_weeks": "none",
                **expect,
            },
        ),
    )


@pytest.mark.parametrize(
    ("check", "expect", "fall", "line"),
    [
        pytest.param(
            "rollback",
            {"relation": "inside_range", "within_days": "14"},
            True,
            "  - support: Daily active players for platform=iOS is back inside its usual range "
            "within 14 days",
            id="a-rollback-is-expected-back-inside-the-range",
        ),
        pytest.param(
            "pause",
            {"relation": "inside_range", "within_days": "7"},
            False,
            "  - support: Daily active players for platform=iOS is back inside its usual range "
            "within 7 days",
            id="a-pause-reads-the-same-for-a-rise",
        ),
        pytest.param(
            "holdout",
            {"relation": "outside_range", "share_percent": "10", "duration_weeks": "2"},
            True,
            "  - support: Daily active players for platform=iOS is higher in the holdout than in "
            "the exposed group after 2 weeks, with 10% of the scope held out",
            id="a-holdout-is-higher-for-a-fall",
        ),
        pytest.param(
            "ramp",
            {"relation": "outside_range", "share_percent": "5", "duration_weeks": "4"},
            False,
            "  - support: Daily active players for platform=iOS is lower in the holdout than in "
            "the exposed group after 4 weeks, with 5% of the scope held out",
            id="a-ramp-is-lower-for-a-rise",
        ),
        pytest.param(
            "experiment",
            {"relation": "outside_range", "share_percent": "20", "duration_weeks": "1"},
            True,
            "  - support: Daily active players for platform=iOS is higher in the holdout than in "
            "the exposed group after 1 weeks, with 20% of the scope held out",
            id="an-experiment-reads-as-a-holdout",
        ),
    ],
)
def test_the_support_line_of_a_run_check_is_written_from_its_check_and_its_expectation(
    check, expect, fall, line
):
    assert support_line(check_of(check, **expect), fall=fall) == line


def test_the_support_line_escapes_the_words_of_a_file():
    sentence = replace(
        check_of("rollback", relation="inside_range", within_days="7"),
        expect=Expect(
            metric="Players *new*",
            segment="platform=a|b",
            relation="inside_range",
            within_days="7",
            share_percent="none",
            duration_weeks="none",
        ),
    )

    assert support_line(sentence, fall=True) == (
        r"  - support: Players \*new\* for platform=a\|b is back inside its usual range "
        "within 7 days"
    )


# ----------------------------------------------------------------------------- not supported


def dropped_pair():
    """Two sentences that failed their checks: the first with a rule that failed twice."""
    first = Dropped(
        sentence=say(3, "where", "UNIQUE-TEXT of S3.", segment=IOS),
        problems=(
            Problem(code="D5", where="S3", message="UNIQUE-MESSAGE one"),
            Problem(code="D2", where="S3 text", message="UNIQUE-MESSAGE two"),
            Problem(code="D5", where="S3 cites", message="UNIQUE-MESSAGE three"),
        ),
    )
    second = Dropped(
        sentence=say(4, "reasons", "UNIQUE-TEXT of S4."),
        problems=(Problem(code="D15", where="S4", message="UNIQUE-MESSAGE four"),),
    )
    return first, second


def test_the_sentences_that_were_dropped_are_named_by_rule_and_place_and_never_by_text(case):
    markdown = render_markdown(replace(case, dropped=dropped_pair()))

    assert section(markdown, "Not supported") == [
        "- S3 (where): rules D5, D2",
        "  - [D5] S3",
        "  - [D2] S3 text",
        "  - [D5] S3 cites",
        "- S4 (reasons): rules D15",
        "  - [D15] S4",
    ]
    assert headings(markdown)[-3:] == ["## Not shown", "## Not supported", "## Provenance"]
    assert "- status: trimmed (2 sentence(s) not supported)" in markdown
    assert "UNIQUE" not in markdown


# ----------------------------------------------------------------------------- the JSON


def test_the_json_holds_the_kept_sentences_as_written_and_the_dropped_by_rule_and_place(case, at):
    asked = say(
        1,
        "recommendations",
        "Check iOS.",
        at["own"],
        kind="acts",
        metric=METRIC,
        windows="W1",
        segment=IOS,
        action="run_check",
        expect=Expect(
            metric=METRIC,
            segment=IOS,
            relation="outside_range",
            within_days="14",
            share_percent="none",
            duration_weeks="none",
        ),
    )
    twice = say(2, "where", "iOS fell.", at["own"], at["own"], segment=IOS)

    kept = DraftReport(sentences=(asked, twice))

    raw = render_json(replace(case, kept=kept, dropped=dropped_pair()))
    data = json.loads(raw)

    assert list(data["sentences"][0]) == [
        *("id", "section", "text", "cites", "kind", "metric", "windows", "segment", "event"),
        *("age", "cause_kind", "predicts", "check", "expect", "action"),
    ]
    assert data["sentences"][0] == {
        "id": "S1",
        "section": "recommendations",
        "text": "Check iOS.",
        "cites": [at["own"]],
        "kind": "acts",
        "metric": METRIC,
        "windows": "W1",
        "segment": IOS,
        "event": None,
        "age": None,
        "cause_kind": None,
        "predicts": None,
        "check": None,
        "expect": {
            "metric": METRIC,
            "segment": IOS,
            "relation": "outside_range",
            "within_days": "14",
            "share_percent": "none",
            "duration_weeks": "none",
        },
        "action": "run_check",
    }
    assert data["sentences"][1]["cites"] == [at["own"], at["own"]]  # as the model wrote them
    assert data["sentences"][1]["expect"] is None
    assert data["dropped"] == [
        {
            "id": "S3",
            "section": "where",
            "problems": [
                {"code": "D5", "where": "S3"},
                {"code": "D2", "where": "S3 text"},
                {"code": "D5", "where": "S3 cites"},
            ],
        },
        {"id": "S4", "section": "reasons", "problems": [{"code": "D15", "where": "S4"}]},
    ]
    assert "UNIQUE" not in raw
    assert data["verification"] == {
        "rules": [f"D{n}" for n in range(1, 20)],
        "problems_left": [],
        "blockers_missing": [],
    }
    closed = data["mapping"]["closed_sets"]
    assert list(closed) == [
        *("sections", "metrics", "segments", "events", "offered_events", "ages"),
        *("dimensions", "read_sources", "audit_sources", "actions"),
    ]
    assert (closed["metrics"], closed["events"], closed["actions"]) == (
        [METRIC],
        ["ev1", "ev2", "ev3", "ev4", "ev5", "ev6"],
        ["provide_data", "investigate"],
    )


# ----------------------------------------------------------------------------- the Mapping block

FULL = ClosedSets(
    sections=("premise", "what_moved", "range", "where", "coincides", "reasons"),
    metrics=(METRIC,),
    segments=("all", IOS),
    events=("ev1", "ev2"),
    offered_events=("ev2",),
    ages=(1, 7),
    dimensions=("platform", "country"),
    read_sources=("release_notes", "incident_log"),
    audit_sources=("server_logs",),
    actions=("provide_data", "investigate"),
)
EMPTY = replace(
    FULL,
    sections=(),
    segments=("a|b",),
    events=(),
    offered_events=(),
    ages=(),
    dimensions=(),
    audit_sources=(),
    actions=(),
)
EXPECT = (
    "  - expect: relation inside_range, outside_range; within_days 7, 14, 28; "
    "share_percent 5, 10, 20; duration_weeks 1, 2, 4"
)


@pytest.mark.parametrize(
    ("closed", "lines"),
    [
        pytest.param(
            FULL,
            [
                "- closed sets",
                "  - sections: premise, what_moved, range, where, coincides, reasons",
                f"  - metrics: {METRIC}",
                f"  - segments: all, {IOS}",
                "  - events: ev1, ev2 (offered)",
                "  - ages: 1, 7",
                "  - split_by: platform, country",
                "  - read_source: release_notes, incident_log",
                "  - instrumentation_audit: server_logs",
                "  - actions: provide_data, investigate",
                EXPECT,
            ],
            id="every-set-and-the-events-that-are-offered",
        ),
        pytest.param(
            EMPTY,
            [
                "- closed sets",
                "  - sections: none",
                f"  - metrics: {METRIC}",
                r"  - segments: a\|b",
                "  - events: none",
                "  - ages: none",
                "  - split_by: none",
                "  - read_source: release_notes, incident_log",
                "  - instrumentation_audit: none",
                "  - actions: none",
                EXPECT,
            ],
            id="a-set-with-no-value-and-a-word-of-a-file",
        ),
    ],
)
def test_the_mapping_block_ends_with_the_closed_sets_of_the_run(case, closed, lines):
    without = mapping_block(case.header, None, header_source="header.md")

    block = mapping_block(case.header, closed, header_source="header.md")

    assert block[: len(without)] == without
    assert block[len(without) :] == lines


def test_the_mapping_of_the_report_puts_the_closed_sets_before_what_the_run_did_not_use(case):
    mapping = section(render_markdown(case), "Mapping")

    start = mapping.index("- closed sets")
    assert mapping.index("- basis: week_over_week") < start
    assert all(line.startswith("  - ") for line in mapping[start + 1 : -1])
    assert mapping[-1] == "- premise: read"


# ----------------------------------------------------------------------------- hostile text


def planted(case, text):
    """The string in each place where a model or a file writes into the lines of a sentence: the
    sentence, its segment, its check, a cited entry and the place of a problem."""
    fact = Fact(label=text, text=text, file="brief.md", location="paragraph 9", trust="parsed")
    ledger = case.ledger.extended([fact])
    cited = id_of(ledger, "paragraph 9")
    segment = f"platform={text}"
    kept = (
        say(1, "conclusions", text, cited, segment=segment),
        hypothesis(2, segment, "segment_holds_movement", cited, check=f"split_by {text}"),
    )
    problem = Problem(code="D5", where=text, message=text)
    dropped = (Dropped(sentence=say(3, "where", text), problems=(problem,)),)
    return replace(case, ledger=ledger, kept=DraftReport(sentences=kept), dropped=dropped)


@pytest.mark.parametrize("name", HOSTILE)
def test_text_of_a_model_or_a_file_cannot_make_structure_in_the_lines_of_a_sentence(case, name):
    text = HOSTILE[name]

    plain = render_markdown(planted(case, "plain text"))
    hostile = render_markdown(planted(case, text))

    assert shape(hostile) == shape(plain)  # the same lines, marks and links
    assert not any(unicodedata.category(c) in INVISIBLE for c in hostile if c != "\n")
    assert not any(c in BLANK_LOOKING for c in hostile)
    raw = render_json(planted(case, text))
    raw.encode("utf-8")  # a lone surrogate must not make the file unwritable
    data = json.loads(raw)
    assert data["sentences"][0]["text"] == text  # the JSON holds it as it is
    assert data["dropped"][0]["problems"][0]["where"] == text


# ----------------------------------------------------------------------------- the final text


def test_text_of_a_model_cannot_stand_for_a_blocker_line_that_is_not_printed(case, at):
    must_hold = tuple(blocker_line(blocker) for blocker in blockers_printed(case.gates))
    kept = (
        say(1, "conclusions", "One week is read against one week.", at["basis"]),
        say(2, "recommendations", "Give the change log.", at["unchecked"], action="provide_data"),
    )
    assert missing_blockers(printed(case, *kept), must_hold) == ()  # the sections hide none
    forged = (say(3, "conclusions", f"Fine.\n{must_hold[0]}"),)
    unprinted = replace(case, gates=replace(case.gates, blockers=()))

    markdown = printed(unprinted, *forged)

    assert missing_blockers(markdown, must_hold) == must_hold
```

<!-- file: analyst-iv-diagnose/tests/test_rank.py -->
```python
"""The usual range of a series: where its change stands among the earlier changes, the onset of the
move, the looks, and what the report prints of them.

The rank is tried on changes written as exact fractions, and `series_range` on series of whole weeks
built by hand over the case's windows, so that every expected figure is worked out by hand and
typed here. The case's own files then give the entries, the blockers and the printed lines, typed
from a sum of the table that does not use the code. A day pair, a table of a rate written here, a
ratio table and a funnel table whose days weigh differently, the case cut to two weeks and the case
with a day missing show what the other kinds of table give. Nothing needs a network, a key or a
model.
"""

from dataclasses import replace
from datetime import date, timedelta
from fractions import Fraction

import pytest

from analyst_iv_diagnose.computed_table import facts
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare, run_diagnosis
from analyst_iv_diagnose.gates import RangeView, compute_gates
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.locations import family_of, make, parse
from analyst_iv_diagnose.periods import DateRange, build_windows
from analyst_iv_diagnose.rank import (
    Looks,
    OnsetResult,
    count_looks,
    rank_changes,
    reachable_n,
    series_range,
)
from analyst_iv_diagnose.readers.changelog import Event, Scope
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from analyst_iv_diagnose.report import render_markdown
from analyst_iv_diagnose.tables import looks_line, onset_lines, range_table
from tests.case_data import DAY_PAIR_FLAGS, edited, file_set

F = Fraction
METRIC = "Daily active players"
LAST = date(2026, 11, 29)
MONDAY = date(2026, 11, 23)  # the current window's first day
WINDOWS = build_windows(
    DateRange(first=MONDAY, last=LAST),
    DateRange(first=date(2026, 11, 16), last=date(2026, 11, 22)),
    "week_over_week",
)
DAY_PAIR = build_windows(
    DateRange(first=LAST, last=LAST),
    DateRange(first=date(2026, 11, 22), last=date(2026, 11, 22)),
    "day_vs_week_earlier",
)
FALLING = (90, 100, 100, 110, 100, 100, 100)  # the level of each week, the current week first
RISING = (110, 100, 100, 90, 100, 100, 100)
# Six weeks of a rate, the current week first, as (weekdays, weekend) and the denominators the same
# way: the weekend days weigh 750, 250, 100, 250, 750 and 100 where a weekday weighs 100. The
# current week's pooled rate is 19/400; its seven daily rates averaged with no weights give 2/25.
UNEVEN_RATES = (
    (F(1, 10), F(3, 100)),
    (F(1, 10), F(17, 100)),
    (F(1, 10), F(1, 10)),
    (F(1, 10), F(3, 100)),
    (F(1, 10), F(1, 10)),
    (F(1, 10), F(17, 100)),
)
UNEVEN_OVER = ((100, 750), (100, 250), (100, 100), (100, 250), (100, 750), (100, 100))
RANGE_BLOCKERS = (
    "history_short",
    "five_percent_unreachable",
    "base_window_unusual",
    "no_change_log",
)


def ask(files, **flags):
    """The request for the files of a set that the command reads so far."""
    return DiagnoseRequest(
        paths={r: p for r, p in files.items() if r in ("header", "brief", "breakdown")},
        current=flags.get("current"),
        base=flags.get("base"),
        no_model=True,
        max_repairs=DEFAULT_MAX_REPAIRS,
    )


def weeks(*levels):
    """Whole weeks of daily values, the current window's week first: every day of a week holds the
    level of the week, or, for a week given as a pair, the weekdays the first and the Saturday and
    the Sunday the second, so that a window's value and its change are worked out by hand."""
    days = {}
    for back, level in enumerate(levels):
        weekday, weekend = level if isinstance(level, tuple) else (level, level)
        for day in range(7):  # from the Sunday that ends the week back to its Monday
            days[LAST - timedelta(days=7 * back + day)] = F(weekend if day < 2 else weekday)
    return days


def onset_result(onset, onset_days, days_checked=14):
    return OnsetResult(onset=onset, onset_days=onset_days, days_checked=days_checked)


def by_series(entries, family="range"):
    """The text and unit of the entries of a family, by statistic, for each (window, segment) in
    the order they were written."""
    by = {}
    for e in entries:
        if family_of(e.location) == family:
            keys = parse(e.location).keys
            by.setdefault((keys.get("win"), keys.get("seg")), {})[keys["stat"]] = (e.text, e.unit)
    return by


def section(markdown, title):
    lines = markdown.splitlines()
    start = lines.index(f"## {title}") + 2  # the heading and the blank line under it
    end = next((n for n in range(start, len(lines)) if lines[n].startswith("## ")), len(lines))
    return lines[start : end - 1]  # without the blank line that ends the section


def without(*prefixes):
    """An edit that removes the lines of a file that start with one of these."""
    return lambda text: "".join(
        line for line in text.splitlines(keepends=True) if not line.startswith(prefixes)
    )


# ----------------------------------------------------------------------------- the arithmetic


@pytest.mark.parametrize("n", [2, 4, 19])
def test_the_smallest_p_is_one_over_the_changes_counted(n):
    rank = rank_changes(F(1), (F(0),) * n)

    assert (rank.n, rank.p_min, rank.five_percent_n) == (n, F(1, n + 1), 19)


@pytest.mark.parametrize(
    ("args", "n"),
    [
        pytest.param((60,), 1199, id="sixty-looks"),
        pytest.param((1, F(1, 10)), 9, id="a-level-of-ten-percent"),
    ],
)
def test_the_history_that_m_looks_need_to_reach_a_level(args, n):
    assert reachable_n(*args) == n


@pytest.mark.parametrize(
    ("current", "earlier", "options", "expected"),
    [
        pytest.param(
            F(-3, 10),
            (F(1, 10), F(0), F(-1, 10), F(2, 10)),
            {},
            ("beyond_all", F(0), F(-1, 10), F(2, 10)),
            id="beyond-all-below",
        ),
        pytest.param(
            F(3, 10),
            (F(1, 10), F(0), F(-1, 10), F(-2, 10)),
            {},
            ("beyond_all", F(0), F(-2, 10), F(1, 10)),
            id="beyond-all-above",
        ),
        pytest.param(
            F(2, 10),
            (F(1, 10), F(0), F(-1, 10), F(2, 10)),
            {},
            ("within", F(1, 10), F(-1, 10), F(2, 10)),
            id="at-the-top-of-the-range",
        ),
        pytest.param(
            F(-1, 10),
            (F(1, 10), F(0), F(-1, 10), F(2, 10)),
            {},
            ("within", F(0), F(-1, 10), F(2, 10)),
            id="at-the-bottom-of-the-range",
        ),
        pytest.param(
            F(3),
            (F(-10), F(0), F(1), F(2)),
            {},
            ("edge", F(1), F(-10), F(2)),
            id="edge-nearer-the-median-than-the-farthest",
        ),
        pytest.param(
            F(-1, 10),
            (F(1), F(11, 10), F(9, 10), F(6, 5)),
            {},
            ("beyond_all", F(1), F(9, 10), F(6, 5)),
            id="distance-is-from-the-median-not-from-zero",
        ),
        pytest.param(
            F(100),
            (F(0), F(1), F(2)),
            {},
            ("cannot_be_judged", F(3, 2), F(0), F(2)),
            id="below-n-min",
        ),
        pytest.param(
            F(100),
            (F(0), F(1), F(2)),
            {"n_min": 3},
            ("beyond_all", F(3, 2), F(0), F(2)),
            id="n-min-is-a-parameter",
        ),
    ],
)
def test_the_rank_of_a_change_among_the_earlier_ones(current, earlier, options, expected):
    rank = rank_changes(current, earlier, **options)

    assert (rank.position, rank.median, rank.low, rank.high) == expected
    assert (rank.current, rank.n) == (current, len(earlier))


@pytest.mark.parametrize(
    ("series", "intervals", "contrasts", "expected"),
    [
        pytest.param(
            (True, False, True, False),
            (True, False, False),
            (),
            (7, 3, 4, 3, 0),
            id="with-a-retention-table",
        ),
        pytest.param(
            (True, False, True, False, True),
            (True, False, False),
            (False, True),
            (10, 5, 5, 3, 2),
            id="with-the-contrasts-of-two-events",
        ),
    ],
)
def test_the_looks_of_a_run(series, intervals, contrasts, expected):
    m, k, m_series, m_intervals, m_contrasts = expected

    assert count_looks(series, intervals, contrasts) == Looks(
        m=m, k=k, m_series=m_series, m_intervals=m_intervals, m_contrasts=m_contrasts
    )


# ----------------------------------------------------------------------------- one series


@pytest.mark.parametrize(
    ("kind", "levels", "win", "options", "expected", "onset"),
    [
        pytest.param(
            "additive",
            FALLING,
            "W1",
            {},
            (F(-1, 10), 5, F(0), F(-1, 11), F(1, 10), "edge"),
            onset_result(MONDAY, 7),
            id="a-fall-on-the-edge",
        ),
        pytest.param(
            "additive",
            FALLING,
            "W0",
            {},
            (F(0), 4, F(0), F(-1, 11), F(1, 10), "within"),
            None,
            id="the-base-window-has-no-onset",
        ),
        pytest.param(
            "additive",
            RISING,
            "W1",
            {"age": 1},
            (F(1, 10), 5, F(0), F(-1, 10), F(1, 9), "within"),
            onset_result(MONDAY, 7),
            id="a-rise-is-searched-as-a-rise",
        ),
        pytest.param(
            "rate",
            (F(1, 10), 0, 0, F(1, 20), 0, 0, 0),
            "W1",
            {},
            (F(1, 10), 5, F(0), F(-1, 20), F(1, 20), "beyond_all"),
            onset_result(MONDAY, 7),
            id="a-rate-from-nothing-is-a-change",
        ),
        pytest.param(
            "rate",
            (F(27, 100), F(30, 100), F(30, 100), F(31, 100), F(30, 100), F(30, 100), F(30, 100)),
            "W1",
            {"windows": DAY_PAIR, "with_onset": False},
            (F(-3, 100), 5, F(0), F(-1, 100), F(1, 100), "beyond_all"),
            None,
            id="a-rate-over-windows-of-one-day",
        ),
        pytest.param(
            "rate",
            UNEVEN_RATES,
            "W1",
            {"denominators": weeks(*UNEVEN_OVER), "with_onset": False},
            (F(-7, 80), 4, F(-1, 50), F(-7, 200), F(7, 200), "beyond_all"),
            None,
            id="a-rate-weighs-each-day-by-its-denominator",
        ),
        pytest.param(
            "additive",
            (0, 100, 100, 110, 100, 100, 100),
            "W1",
            {},
            (F(-1), 5, F(0), F(-1, 11), F(1, 10), "beyond_all"),
            onset_result(MONDAY, 7),
            id="a-current-window-of-nothing",
        ),
        pytest.param(
            "additive",
            FALLING[:4],
            "W1",
            {},
            (F(-1, 10), 2, F(-1, 11), F(-1, 11), F(0), "cannot_be_judged"),
            onset_result("none", None, 0),
            id="a-short-history-has-no-onset",
        ),
        pytest.param(
            "additive",
            (90, 100, 100, 0, 100, 100, 100),
            "W1",
            {},
            (F(-1, 10), 4, F(0), F(-1), F(0), "within"),
            onset_result("none", None),
            id="a-change-from-nothing-is-left-out",
        ),
    ],
)
def test_a_series_ranked_over_a_pair_of_windows(kind, levels, win, options, expected, onset):
    options = dict(options)
    windows = options.pop("windows", WINDOWS)
    daily = weeks(*levels)
    if kind == "rate":  # every day over 100 unless the row says what its days weigh
        options.setdefault("denominators", {day: F(100) for day in daily})

    ranged = series_range(METRIC, win, "all", kind, daily, windows, **options)

    rank = ranged.rank
    assert (rank.current, rank.n, rank.median, rank.low, rank.high, rank.position) == expected
    assert ranged.onset == onset
    assert (ranged.metric, ranged.win, ranged.seg) == (METRIC, win, "all")
    assert ranged.age == options.get("age")


def test_the_history_of_a_series_stops_at_a_window_with_a_day_missing():
    daily = weeks(*FALLING)
    del daily[date(2026, 10, 28)]  # a day of the fifth window back, 2026-10-26..2026-11-01

    rank = series_range(METRIC, "W1", "all", "additive", daily, WINDOWS).rank

    assert (rank.n, rank.position) == (2, "cannot_be_judged")


@pytest.mark.parametrize(
    ("kind", "levels", "options", "message"),
    [
        pytest.param(
            "additive",
            (90, 0, 100, 100, 100, 100),
            {},
            "the older not 0",
            id="a-base-window-of-nothing",
        ),
        pytest.param(
            "rate",
            (F(1, 10),) * 6,
            {},
            "needs its daily denominators",
            id="a-rate-with-no-denominators",
        ),
        pytest.param(
            "rate",
            (F(1, 10),) * 6,
            {"denominators": weeks(*[100] * 5)},  # the oldest of the six weeks has none
            "no denominator on 2026-10-19",
            id="a-rate-with-a-week-over-nothing",
        ),
    ],
)
def test_a_change_that_cannot_be_taken_is_refused(kind, levels, options, message):
    with pytest.raises(ValueError, match=message):
        series_range(METRIC, "W1", "all", kind, weeks(*levels), WINDOWS, **options)


# ----------------------------------------------------------------------------- the case

CASE_TOTAL = {
    ("W1", "all"): {
        "current": ("-7.99", "percent"),
        "n": ("12", None),
        "p_min": ("0.0769", None),
        "five_percent_n": ("19", None),
        "median": ("0.49", "percent"),
        "min": ("-1.95", "percent"),
        "max": ("2.36", "percent"),
        "position": ("beyond_all", None),
        "onset": ("2026-11-25", None),
        "onset_days": ("5", None),
    },
    ("W0", "all"): {
        "current": ("0.14", "percent"),
        "n": ("11", None),
        "p_min": ("0.0833", None),
        "five_percent_n": ("19", None),
        "median": ("0.86", "percent"),
        "min": ("-1.95", "percent"),
        "max": ("2.36", "percent"),
        "position": ("within", None),
    },
}
CASE_SCOPES = {
    ("W1", "platform=iOS"): {
        "current": ("-12.07", "percent"),
        "n": ("12", None),
        "p_min": ("0.0769", None),
        "five_percent_n": ("19", None),
        "median": ("0.58", "percent"),
        "min": ("-1.67", "percent"),
        "max": ("3.19", "percent"),
        "position": ("beyond_all", None),
        "onset": ("2026-11-23", None),
        "onset_days": ("7", None),
    },
    ("W1", "platform=Android"): {
        "current": ("2.08", "percent"),
        "n": ("12", None),
        "p_min": ("0.0769", None),
        "five_percent_n": ("19", None),
        "median": ("0.30", "percent"),
        "min": ("-3.47", "percent"),
        "max": ("4.31", "percent"),
        "position": ("within", None),
        "onset": ("none", None),
    },
}


def looks_of(m, k, m_series):
    counts = {"m": m, "k": k, "m_series": m_series, "m_intervals": 0, "m_contrasts": 0}
    return {(None, None): {stat: (str(count), None) for stat, count in counts.items()}}


@pytest.fixture(scope="module")
def case():
    """The case through the steps of the command: the diagnosis that the report prints."""
    return run_diagnosis(ask(file_set("A"))).diagnosis


def test_the_case_is_beyond_all_earlier_changes_and_its_base_window_is_not(case):
    ledger = case.ledger

    assert list(by_series(ledger).items()) == list(CASE_TOTAL.items())
    assert by_series(ledger, "looks") == looks_of(2, 1, 2)  # the command has no log yet
    # the ids of the other families stay where they were: the range follows the splits
    assert list(dict.fromkeys(family_of(e.location) for e in ledger)) == [
        None,
        "parameters",
        "window",
        "check",
        "movement",
        "split",
        "range",
        "looks",
    ]


def test_scopes_given_by_hand_add_their_series_and_the_looks_that_they_make(case):
    computed = case.computed
    scopes = tuple(
        series_range(METRIC, "W1", seg, "additive", computed.daily[seg], computed.windows)
        for seg in ("platform=iOS", "platform=Android")
    )

    written = facts(replace(computed, ranges=scopes))

    assert list(by_series(written).items()) == list((CASE_TOTAL | CASE_SCOPES).items())
    assert by_series(written, "looks") == looks_of(4, 2, 4)
    ledger = Ledger().extended(written)
    assert onset_lines(ledger)[:3] == [
        "- onset of the total: 2026-11-25; onset days: 5",
        "- onset of iOS: 2026-11-23; onset days: 7",
        "- onset of Android: none",
    ]
    assert looks_line(ledger) == ["2 of 4 looks exceeded"]
    # a scope's own range is not the headline's: the blockers read the total's alone
    gates = compute_gates(ledger, header=case.header, events=(), has_brief=False)
    assert [b.text for b in gates.blockers if b.code in RANGE_BLOCKERS] == [five(12), NO_LOG]


@pytest.mark.parametrize(
    ("seg", "least", "greatest"),
    [
        pytest.param("country=US", "-2.40", "4.28", id="US"),
        pytest.param("country=ROW", "-1.50", "4.04", id="ROW"),
    ],
)
def test_the_earlier_changes_of_a_country_run_from_the_least_to_the_greatest(
    case, seg, least, greatest
):
    """The twelve weekly changes of each country, as percents of the week before at two decimals:
    counted from the case's weekly sums apart from the code, as CASE_SCOPES has the platforms'."""
    computed = case.computed

    rank = series_range(METRIC, "W1", seg, "additive", computed.daily[seg], computed.windows).rank

    assert (f"{float(rank.low) * 100:.2f}", f"{float(rank.high) * 100:.2f}") == (least, greatest)


def test_a_change_on_the_edge_is_not_a_look_that_exceeded(case):
    windows = case.computed.windows
    edge = series_range(METRIC, "W1", "platform=Edge", "additive", weeks(*FALLING), windows)

    written = facts(replace(case.computed, ranges=(edge,)))

    assert edge.rank.position == "edge"
    assert by_series(written, "looks") == looks_of(3, 1, 3)


def test_the_case_prints_the_blockers_of_its_range(case):
    lines = render_markdown(case).splitlines()

    assert (
        "- five_percent_unreachable: a 5% level needs 19 earlier changes and there are 12."
        " Clears with: 19 earlier changes."
    ) in lines
    assert (
        "- no_change_log: no change log was given and the headline is beyond all earlier changes."
        " Clears with: `--changelog`."
    ) in lines
    assert not [line for line in lines if line.startswith(("- history_short", "- base_window_un"))]
    assert case.gates.range == RangeView(
        position="beyond_all",
        n=12,
        p_min=F("0.0769"),
        base_position="within",
        base_window_unusual=False,
    )


def with_range(ledger, texts):
    """The ledger with the text of some entries of the total's range replaced, by window and
    statistic: a variant of the case's, as the verifier's fixtures edit it."""
    changed = {
        make("range", metric=METRIC, win=win, seg="all", stat=stat): text
        for (win, stat), text in texts.items()
    }
    return Ledger(replace(e, text=changed.get(e.location, e.text)) for e in ledger)


def short(n):
    return f"the headline has {n} earlier changes; fewer than 4 cannot be judged: history too short"


def five(n):
    return f"a 5% level needs 19 earlier changes and there are {n}"


def unusual(n):
    return f"the base window is beyond all {n} earlier changes of its own"


NO_LOG = "no change log was given and the headline is beyond all earlier changes"
LOGGED = Event(
    id="ev1",
    start=date(2026, 11, 19),
    end=date(2026, 11, 19),
    end_given=False,
    kind="release",
    scope=Scope(pairs=()),
    rollout_share=None,
    text="App 3.4: a release",
    name="App 3.4",
)


@pytest.mark.parametrize(
    ("texts", "events", "expected"),
    [
        pytest.param(
            {("W1", "n"): "3", ("W1", "position"): "cannot_be_judged"},
            (),
            [short(3), five(3)],
            id="three-changes",
        ),
        pytest.param({("W1", "n"): "4"}, (), [five(4), NO_LOG], id="n-min-changes"),
        pytest.param({("W1", "n"): "18"}, (), [five(18), NO_LOG], id="one-short-of-five-percent"),
        pytest.param({("W1", "n"): "19"}, (), [NO_LOG], id="five-percent-is-reachable"),
        pytest.param(
            {("W0", "position"): "beyond_all"},
            (),
            [five(12), unusual(11), NO_LOG],
            id="an-unusual-base-window",
        ),
        pytest.param(
            {("W0", "position"): "edge"},
            (),
            [five(12), NO_LOG],
            id="a-base-window-on-the-edge",
        ),
        pytest.param({("W1", "position"): "edge"}, (), [five(12)], id="a-change-on-the-edge"),
        pytest.param({}, (LOGGED,), [five(12)], id="a-log-is-given"),
    ],
)
def test_the_four_blockers_of_the_range(case, texts, events, expected):
    ledger = with_range(case.ledger, texts)

    gates = compute_gates(ledger, header=case.header, events=events, has_brief=False)

    assert [b.text for b in gates.blockers if b.code in RANGE_BLOCKERS] == expected


# ----------------------------------------------------------------------------- what is printed

TABLE = [
    "| metric | series | window | change % | earlier changes | smallest p | median % | min % |"
    " max % | position |",
    "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    "| Daily active players | all | current against base | -7.99 | 12 | 0.0769 | 0.49 | -1.95 |"
    " 2.36 | beyond_all |",
    "| Daily active players | all | base against the window before it | 0.14 | 11 | 0.0833 |"
    " 0.86 | -1.95 | 2.36 | within |",
]
NOTE = (
    "The median is that of all the changes, the current one included; min and max are those of"
    " the earlier changes. The smallest p is 1 / (earlier changes + 1), the least that the check"
    " can give for exchangeable changes: it is not a false-alarm rate."
)
ONSET_RATES = [
    "In series with no change at all (98 days of independent daily values with 3% noise, or of a"
    " level that walks 1% a day under the same noise; 1,000,000 series each) an onset exists in"
    " the shares below, the first of each pair for independent values and the second for the"
    " walking level:",
    "- a fall fixed in advance: 20.0% and 23.8%",
    "- a series of a change-log scope, in the direction of its change: 26.3% and 37.7%",
    "- a change beyond all 12 earlier changes: 38.7% and 62.1% (not located 0.00% and 0.16%,"
    " onset_days above 7 in 0.01% and 6.69%), more with more earlier changes"
    " (34% and 45% with 4, 41% and 72% with 25, 44% and 78% with 51); this run has 12",
]


def test_the_report_prints_the_usual_range_between_what_moved_and_where(case):
    markdown = render_markdown(case)

    assert [line for line in markdown.splitlines() if line.startswith("## ")] == [
        "## Inputs",
        "## Mapping",
        "## Data checks",
        "## Parameters",
        "## What moved",
        "## Outside the usual range?",
        "## Where",
        "## Not shown",
        "## Provenance",
    ]
    assert section(markdown, "Outside the usual range?") == [
        *TABLE,
        "",
        NOTE,
        "",
        "- onset of the total: 2026-11-25; onset days: 5",
        "",
        *ONSET_RATES,
        "",
        "An onset is a timing aid, never a test.",
        "",
        "1 of 2 looks exceeded",
    ]


# ----------------------------------------------------------------------------- other tables


def test_a_day_pair_is_ranked_among_the_earlier_days_and_has_no_onset():
    diagnosis = run_diagnosis(ask(file_set("day_pair"), **DAY_PAIR_FLAGS)).diagnosis

    # the Sundays of the case, the last day of each of its weeks; no onset is looked for
    assert by_series(diagnosis.ledger)[("W1", "all")] == {
        "current": ("-13.27", "percent"),
        "n": ("12", None),
        "p_min": ("0.0769", None),
        "five_percent_n": ("19", None),
        "median": ("1.01", "percent"),
        "min": ("-4.27", "percent"),
        "max": ("3.89", "percent"),
        "position": ("beyond_all", None),
    }
    # no onset, so no block for it: the note and the looks line are one blank line apart
    assert section(render_markdown(diagnosis), "Outside the usual range?")[-3:] == [
        NOTE,
        "",
        "1 of 2 looks exceeded",
    ]


def test_a_day_missing_from_the_history_withholds_the_range_and_stops_nothing(tmp_path):
    files = edited(file_set("A"), "breakdown", without("2026-10-10,"), tmp_path)

    prepared = prepare(ask(files))

    ranges = [e for e in prepared.ledger if family_of(e.location) == "range"]
    assert ranges and all(e.withheld for e in ranges)
    assert all(
        cell.startswith("withheld (check failed: missing or duplicate rows)")
        for line in range_table(prepared.ledger)[2:4]
        for cell in line.split(" | ")[3:]
    )
    assert onset_lines(prepared.ledger) == []
    codes = [blocker.code for blocker in prepared.gates.blockers]
    assert "check_failed" in codes and not set(RANGE_BLOCKERS) & set(codes)


def test_a_day_missing_from_the_base_window_leaves_no_range(tmp_path):
    files = edited(file_set("A"), "breakdown", without("2026-11-20,"), tmp_path)

    prepared = prepare(ask(files))

    assert not [e for e in prepared.ledger if family_of(e.location) in ("range", "looks")]
    assert [range_table(prepared.ledger), onset_lines(prepared.ledger)] == [[], []]
    assert looks_line(prepared.ledger) == []
    assert not set(RANGE_BLOCKERS) & {blocker.code for blocker in prepared.gates.blockers}


def test_a_table_of_weeks_has_no_daily_series_and_so_no_range(case):
    written = facts(replace(case.computed, daily={}))

    assert not [fact for fact in written if family_of(fact.location) in ("range", "looks")]


RATE_HEADER = (
    "metric: Day-1 retention of installs\n"
    "definition: installs that return on day 1, over installs, per install day\n"
    "current: 2026-11-23..2026-11-29\n"
    "base: 2026-11-16..2026-11-22\n"
    "basis: week_over_week\n"
    "as_of: 2026-12-01\n"
    "time_zone: UTC\n"
)


def prepared_from(tmp_path, header, lines):
    """The run of a header and the lines of a breakdown written under `tmp_path`."""
    (tmp_path / "header.md").write_text(header)
    (tmp_path / "breakdown.csv").write_text("\n".join(lines) + "\n")
    return prepare(ask({"header": tmp_path / "header.md", "breakdown": tmp_path / "breakdown.csv"}))


def test_the_range_of_a_rate_is_in_points(tmp_path):
    levels = (27, 30, 30, 30, 31, 30, 30, 30)  # returns of 100 installs a day, current week first
    days = sorted(
        (LAST - timedelta(days=7 * back + day), level)
        for back, level in enumerate(levels)
        for day in range(7)
    )
    lines = ["period,platform,numerator,denominator"]
    lines += [f"{d},{p},{level},100" for d, level in days for p in ("iOS", "Android")]

    prepared = prepared_from(tmp_path, RATE_HEADER, lines)

    assert range_table(prepared.ledger)[0] == (
        "| metric | series | window | change (x100 = pp) | earlier changes | smallest p |"
        " median (x100 = pp) | min (x100 = pp) | max (x100 = pp) | position |"
    )
    assert onset_lines(prepared.ledger)[-3].endswith("; this run has 6")
    total = by_series(prepared.ledger)[("W1", "all")]
    assert total == {
        "current": ("-0.030000", "pp"),
        "n": ("6", None),
        "p_min": ("0.1429", None),
        "five_percent_n": ("19", None),
        "median": ("0.000000", "pp"),
        "min": ("-0.010000", "pp"),
        "max": ("0.010000", "pp"),
        "position": ("beyond_all", None),
        "onset": ("2026-11-23", None),
        "onset_days": ("7", None),
    }
    movement = make(
        "movement", metric=prepared.header.metric, win="W1", seg="all", stat="change_pp"
    )
    assert [e.text for e in prepared.ledger if e.location == movement] == [total["current"][0]]


FUNNEL_STEPS = ("Visit", "Signup", "Checkout", "Purchase")
FUNNEL_HEADER = (
    "metric: Purchase conversion\n"
    "definition: users who purchase, over users who visit, per day\n"
    "current: 2026-11-23..2026-11-29\n"
    "base: 2026-11-16..2026-11-22\n"
    "basis: week_over_week\n"
    "funnel_steps: Visit > Signup > Checkout > Purchase\n"
    "as_of: 2026-12-01\n"
    "time_zone: UTC\n"
)
# Three weeks, the oldest first, of what each day counts over and what it counts of that, from the
# Monday: installs and the returns of them, or visits and the purchases of them. The days weigh 400
# to 5,000, the current week's Wednesday is a spike, and the weeks as a whole are 24/275, 31/290
# and 361/4900.
UNEVEN_WEEKS = (
    [(500, 60)] * 5 + [(1500, 90)] * 2,
    [(1000, 100)] * 5 + [(400, 60)] * 2,
    [(1000, 90), (1000, 90), (5000, 250), (1000, 90), (1000, 90), (400, 56), (400, 56)],
)
UNEVEN_DAYS = [
    (MONDAY + timedelta(weeks=week - 2, days=n), over, kept)
    for week, days in enumerate(UNEVEN_WEEKS)
    for n, (over, kept) in enumerate(days)
]
RATIO_LINES = ["period,numerator,denominator"]
RATIO_LINES += [f"{day},{kept},{over}" for day, over, kept in UNEVEN_DAYS]
FUNNEL_LINES = ["period,step,value"]
FUNNEL_LINES += [
    f"{day},{step},{users}"
    for day, over, kept in UNEVEN_DAYS
    for step, users in zip(FUNNEL_STEPS, (over, over * 6 // 10, over * 3 // 10, kept), strict=True)
]


@pytest.mark.parametrize(
    ("header", "lines"),
    [
        pytest.param(RATE_HEADER, RATIO_LINES, id="a-ratio"),
        pytest.param(FUNNEL_HEADER, FUNNEL_LINES, id="a-funnel"),
    ],
)
def test_the_range_of_a_ratio_and_a_funnel_is_that_of_the_movement(tmp_path, header, lines):
    prepared = prepared_from(tmp_path, header, lines)

    total = by_series(prepared.ledger)
    movement = make(
        "movement", metric=prepared.header.metric, win="W1", seg="all", stat="change_pp"
    )
    assert [(e.text, e.unit) for e in prepared.ledger if e.location == movement] == [
        ("-0.033223", "pp")
    ]
    assert total[("W1", "all")]["current"] == ("-0.033223", "pp")
    assert total[("W0", "all")]["current"] == ("0.019624", "pp")


def test_a_table_of_two_weeks_has_no_earlier_change_to_rank_against(tmp_path):
    files = edited(
        file_set("A"),
        "breakdown",
        lambda text: "".join(
            line for line in text.splitlines(keepends=True) if line[:10] >= "2026-11-16"
        ),
        tmp_path,
    )

    prepared = prepare(ask(files))

    assert by_series(prepared.ledger) == {
        ("W1", "all"): {
            "current": ("-7.99", "percent"),
            "n": ("0", None),
            "p_min": ("1.0000", None),
            "five_percent_n": ("19", None),
            "median": ("-7.99", "percent"),
            "position": ("cannot_be_judged", None),
        }
    }
    assert range_table(prepared.ledger)[2] == (
        "| Daily active players | all | current against base | -7.99 | 0 | 1.0000 | -7.99 |"
        " n/a | n/a | cannot_be_judged |"
    )
    assert [b.text for b in prepared.gates.blockers if b.code in RANGE_BLOCKERS] == [
        short(0),
        five(0),
    ]
    assert prepared.gates.range.base_position == "cannot_be_judged"  # the base window has no range
```

<!-- file: analyst-iv-diagnose/tests/test_verify_claims.py -->
```python
"""The engine of the words check and the rules of its first nine classes.

The forms of every list are asserted by tests/test_each_form.py and the example sentences by
tests/data/rules/claims_a.json; this file holds what those do not: how a sentence is read
(look-alike letters, characters that draw as nothing, emphasis marks, whole words, `...` for up to
three words), what is removed before the classes are searched (quotations of a premise sentence,
the registered phrases, the words of a cited event), the range phrases with each of their
conditions, `unusual` and its boundary, the time words by kind, and the shape of the problems. A
problem is asserted by its code and by the words its message starts with, which are the phrase that
names the fault. The sentences are typed by hand on the case's ledger (a hand-made entry is added
where a rule needs one); the fixtures of the case and of its range variants are those of the rules'
rows.
"""

from __future__ import annotations

import time
from dataclasses import replace
from typing import Any

import pytest

from analyst_iv_diagnose import verify_claims
from analyst_iv_diagnose.draft import DraftReport, Sentence
from analyst_iv_diagnose.ledger import Fact, Ledger
from analyst_iv_diagnose.locations import make, parse
from analyst_iv_diagnose.parameters import MAX_CITES
from analyst_iv_diagnose.verify_claims import WORD_CLASSES, check_claims
from tests.rules_harness import fixture, id_of

METRIC = "Daily active players"
IOS = "platform=iOS"
OWN_IOS = make("split", metric=METRIC, win="W1", dim="platform", seg=IOS, stat="own_change_pct")
CHANGE = make("movement", metric=METRIC, win="W1", seg="all", stat="change_pct")
LOOKS_M = make("looks", stat="m")
LOOKS_K = make("looks", stat="k")
PARAGRAPH = "paragraph 2"


def series(stat: str, win: str = "W1", seg: str = "all") -> str:
    return make("range", metric=METRIC, win=win, seg=seg, stat=stat)


def put(ledger: Ledger, location: str, text: str, value: float | None = None) -> Ledger:
    """The ledger with the entry at this location holding another text (and number)."""
    return Ledger(
        replace(e, text=text, value=value) if e.location == location else e for e in ledger
    )


def said(
    text: str,
    cites: tuple[str, ...] = (OWN_IOS,),
    *,
    ledger: Ledger | None = None,
    base: str = "case",
    **fields: Any,
) -> list[str]:
    """The problems of one sentence as `code message` lines: typed on the ledger of a fixture (or
    on the one given, which holds the entries of that fixture and more)."""
    fx = fixture(base)
    held = fx.ledger if ledger is None else ledger
    typed = {
        "section": "where",
        "kind": "describes",
        "metric": METRIC,
        "windows": "W1",
        "segment": IOS,
        "event": None,
        "age": None,
        "cause_kind": None,
        "predicts": None,
        "check": None,
        "expect": None,
        "action": None,
    } | fields
    sentence = Sentence(
        id="S1", text=text, cites=tuple(id_of(held, cite) for cite in cites), **typed
    )
    report = DraftReport(sentences=(sentence,))
    return [f"{p.code} {p.message}" for p in check_claims(report, held, fx.closed, fx.gates)]


def refused(found: list[str], start: str) -> bool:
    return any(line.startswith(start) for line in found)


def names(found: list[str], word: str) -> bool:
    return any(f"'{word}'" in line for line in found)


# --- how a sentence is read ------------------------------------------------------------------

BLANKS = ("\u200b", "\u2800")  # draws as nothing, draws as a blank (the table is that of figures)
DASHES = "-\u2010\u2011\u2012\u2013\u2014\u2015\u2212"  # hyphen-minus, hyphen to bar, minus
SYMBOL_LETTERS = {  # the code point of the A of a Latin letter in a box, a circle, brackets, a flag
    "negative-squared": 0x1F170,
    "negative-circled": 0x1F150,
    "regional-indicator": 0x1F1E6,
    "parenthesized-small": 0x249C,
    "parenthesized-capital": 0x1F110,
}


def symbols(word: str, first: int) -> str:
    return "".join(chr(first + ord(letter) - ord("a")) for letter in word)


HIDDEN = [
    pytest.param("The new page dro\u200bve the iOS fall.", "drove", id="a-zero-width-space"),
    pytest.param(
        "The new page \uff44\uff52\uff4f\uff56\uff45 the iOS fall.", "drove", id="full-width"
    ),
    pytest.param("The iOS fall is due \u00a0\n to the page.", "due to", id="no-break-space-and-lf"),
    pytest.param("The new page dr&#111;ve the iOS fall.", "drove", id="a-decimal-reference"),
    pytest.param("The new page dr&#x6F;ve the iOS fall.", "drove", id="a-hex-reference"),
    pytest.param(
        "The new page drove the iOS fall &#" + "9" * 5000 + ";.", "drove", id="a-long-reference"
    ),
    pytest.param("The new page c\u00e1used the iOS fall.", "caused", id="a-letter-with-a-mark"),
    pytest.param("The new page cau\u0301sed the iOS fall.", "caused", id="a-mark-on-its-own"),
    pytest.param("The new page dr\u20ddove the iOS fall.", "drove", id="an-enclosing-mark"),
    pytest.param("The new page ca\u0903used the iOS fall.", "caused", id="a-spacing-mark"),
    *[
        pytest.param(f"The iOS fall is {inside}.", "due to", id=f"blank-U+{ord(blank):04X}-{where}")
        for blank in BLANKS
        for where, inside in (
            ("inside-a-word", f"du{blank}e to the page"),
            ("for-the-space", f"due{blank}to the page"),
        )
    ],
    *[
        pytest.param(
            f"The iOS fall is due{dash}to the page.", "due to", id=f"dash-U+{ord(dash):04X}"
        )
        for dash in DASHES
    ],
    *[
        pytest.param(
            f"The new page {symbols('caused', first)} the iOS fall.",
            "caused",
            id=f"caused-in-{name}-letters",
        )
        for name, first in SYMBOL_LETTERS.items()
    ],
    pytest.param(
        "It was contributi\U0001f196 to the iOS fall.", "contributing to", id="squared-ng"
    ),
    pytest.param(
        "It was attribut\U0001f18ele to the iOS fall.", "attributable to", id="squared-ab"
    ),
    pytest.param("The iOS fall \u0140ead to it.", "lead to", id="l-with-a-middle-dot"),
    pytest.param("The iOS fall \u013fead to it.", "lead to", id="capital-l-with-a-middle-dot"),
    pytest.param("The iOS fall is owi\u0149g to it.", "owing to", id="n-with-an-apostrophe"),
    pytest.param("The new page c\u1e9aused the iOS fall.", "caused", id="a-with-a-half-ring"),
    pytest.param(
        "The new page \u0421\u0410U\u0405\u0415D the iOS fall.", "caused", id="caused-in-capitals"
    ),
    pytest.param(
        "The iOS fall is \u0412\u0415\u0421\u0410U\u0405\u0415 of it.",
        "because",
        id="because-in-capitals",
    ),
]


@pytest.mark.parametrize(("text", "word"), HIDDEN)
def test_a_word_is_found_however_it_is_written(text: str, word: str) -> None:
    assert names(said(text), word)


# A letter of another alphabet that looks like a Latin one, put in a listed word. A capital is
# read as the Latin capital it looks like before the case is folded: folded first, it is a letter
# the small table lacks, or the wrong one (the lower case of Greek nu looks like a v).
ALIKE = [
    ("\u0430", "a", "caused"),  # Cyrillic a
    ("\u03b1", "a", "caused"),  # Greek alpha
    ("\u0441", "c", "caused"),
    ("\u0501", "d", "caused"),
    ("\u03c5", "u", "caused"),
    ("\u0435", "e", "cause"),
    ("\u043e", "o", "drove"),
    ("\u03bf", "o", "drove"),
    ("\u03bd", "v", "drove"),
    ("\u051d", "w", "owing to"),
    ("\u0440", "p", "spiked"),
    ("\u03c1", "p", "spiked"),
    ("\u0455", "s", "spike"),
    ("\u04bb", "h", "thanks to"),
    ("\u0456", "i", "spike"),
    ("\u03b9", "i", "spike"),
    ("\u0443", "y", "surely"),
    ("\u04cf", "l", "likely"),
    ("\u043a", "k", "thanks to"),
    ("\u03ba", "k", "thanks to"),
    ("\u0412", "b", "because"),  # Cyrillic ve
    ("\u0392", "b", "because"),  # Greek beta
    ("\u0395", "e", "caused"),  # Greek epsilon
    ("\u041d", "h", "thanks to"),  # Cyrillic en
    ("\u0397", "h", "thanks to"),  # Greek eta
    ("\u041c", "m", "most"),  # Cyrillic em
    ("\u039c", "m", "most"),  # Greek mu
    ("\u039d", "n", "nobody"),  # Greek nu
    ("\u0422", "t", "thanks to"),  # Cyrillic te
    ("\u03a4", "t", "thanks to"),  # Greek tau
    ("\u03a5", "y", "surely"),  # Greek upsilon
]


@pytest.mark.parametrize(
    ("alike", "latin", "word"), ALIKE, ids=[f"U+{ord(row[0]):04X}" for row in ALIKE]
)
def test_a_look_alike_letter_is_read_as_the_letter_it_looks_like(
    alike: str, latin: str, word: str
) -> None:
    text = f"The new page {word.replace(latin, alike, 1)} the iOS fall."

    assert names(said(text), word)


@pytest.mark.parametrize(
    ("text", "is_refused"),
    [
        ("The causeway of the iOS fall.", False),
        ("The recaused iOS fall.", False),
        ("The variant_caused_flag fell.", False),
        ("The caused2 iOS fall.", False),
        ("The pre-caused iOS fall.", True),
        ("The iOS fall (caused).", True),
        ("The iOS fall: CAUSED.", True),
    ],
)
def test_a_word_is_a_whole_word_and_its_case_and_neighbours_do_not_hide_it(
    text: str, is_refused: bool
) -> None:
    assert refused(said(text), "D14 causal") is is_refused


@pytest.mark.parametrize(
    "text",
    [
        "The new page **caused** the iOS fall.",
        "The new page _caused_ the iOS fall.",
        "The new page ~~caused~~ the iOS fall.",
        "The new page `caused` the iOS fall.",
        "The iOS fall is **due** to the page.",
        "The iOS fall is due _to_ the page.",
        "The iOS fall is __due__ __to__ the page.",
    ],
)
def test_emphasis_on_a_listed_word_does_not_hide_it(text: str) -> None:
    assert refused(said(text), "D14 causal")


@pytest.mark.parametrize(
    "text",
    ["The _new_ page matched the **iOS** fall.", "The page_one view matched the iOS fall."],
)
def test_emphasis_on_an_ordinary_word_or_a_name_with_an_underscore_changes_nothing(
    text: str,
) -> None:
    assert said(text) == []


@pytest.mark.parametrize(
    ("text", "is_refused"),
    [
        ("The largest in the history.", True),
        ("The largest drop in the history.", True),
        ("The biggest fall on record in the history.", True),
        ("The smallest drop seen this year in the history.", False),  # four words stand between
        ("The largest rise to come in the history.", False),  # a gap holds no `to`
        ("The largest rise worked out in the history.", False),  # and no `out`
    ],
)
def test_three_dots_stand_for_up_to_three_words_none_of_them_to_or_out(
    text: str, is_refused: bool
) -> None:
    assert refused(said(text), "D8 range phrase form") is is_refused


# --- what is removed before the classes are searched -----------------------------------------


HEADER = Fact(
    label="",
    text="the real effect of it",
    file="brief.md",
    location="line 21",
    trust="parsed",
)


@pytest.mark.parametrize(
    ("section", "text", "cites", "is_refused"),
    [
        ("premise", 'The brief asks "is it real".', (PARAGRAPH,), False),
        ("premise", 'The brief asks "is it really real".', (PARAGRAPH,), True),  # not verbatim
        ("premise", 'The brief says "real".', (PARAGRAPH,), True),  # under 8 characters
        ("premise", 'The brief asks "is it real".', (CHANGE,), True),  # paragraph not cited
        ("where", 'The brief asks "is it real" of iOS.', (OWN_IOS, PARAGRAPH), True),  # elsewhere
        (
            "premise",
            'The brief says "the real effect of it".',
            (HEADER.location,),
            True,
        ),  # a header
    ],
)
def test_a_quotation_is_exempt_only_when_it_is_verbatim_long_and_cited_in_a_premise_sentence(
    section: str, text: str, cites: tuple[str, ...], is_refused: bool
) -> None:
    held = fixture("case").ledger.extended([HEADER])

    assert refused(said(text, cites, section=section, ledger=held), "D8 noise word") is is_refused


EVENT = Fact(
    label="",
    text="ev9 | 2026-11-20 | campaign | all | Boosted weekend: a weekend of boosted installs",
    file="changelog.csv",
    location=make("event", ev="ev9", stat="description"),
    trust="computed",
)


def test_a_listed_word_that_the_text_of_a_cited_event_writes_is_allowed_and_no_other() -> None:
    held = fixture("case").ledger.extended([EVENT])
    text = "The Boosted weekend campaign started on 2026-11-20."
    past_the_cap = tuple(entry.location for entry in list(held)[:MAX_CITES]) + (EVENT.location,)

    assert said(text, (OWN_IOS, EVENT.location), ledger=held) == []
    assert refused(said(text, (OWN_IOS,), ledger=held), "D14 causal")  # the event is not cited
    assert refused(said(text, past_the_cap, ledger=held), "D14 causal")  # nor read past the cap
    assert refused(  # `boost` is a part of `boosted`, not a word of the text
        said("The boost started on 2026-11-20.", (OWN_IOS, EVENT.location), ledger=held),
        "D14 causal",
    )
    assert refused(
        said("The weekend caused a boost.", (OWN_IOS, EVENT.location), ledger=held), "D14 causal"
    )
    assert refused(  # the words of a brief paragraph, which is cited, are no one's own
        said("The tutorial caused it.", (PARAGRAPH,), section="premise"), "D14 causal"
    )


@pytest.mark.parametrize("compound", ["mix", "rate", "volume", "numerator", "denominator"])
def test_a_compound_of_effect_is_registered_and_effect_of_alone_is_not(compound: str) -> None:
    assert said(f"The {compound} effect of platform is 0.91 pp.") == []
    assert refused(said("The effect of platform is 0.91 pp."), "D14 causal")


EFFECTS = ("rate_effect_pp", "mix_effect_pp", "numerator_effect_pp", "denominator_effect_pp")


def effect(stat: str) -> Fact:
    return Fact(
        label="",
        text="0.91",
        file="computed",
        location=make(
            "split",
            metric="D1 retention of installs",
            win="W1",
            dim="platform",
            seg="all",
            age="1",
            stat=stat,
        ),
        trust="computed",
        value=0.91,
        unit="pp",
    )


HOLDING = (
    "Holding the marginal platform mix at its two-period average, D1 retention of installs "
    "would have {} by 0.91 pp."
)


@pytest.mark.parametrize(
    ("text", "stat", "is_refused"),
    [
        *[(HOLDING.format("risen"), stat, False) for stat in EFFECTS],
        (HOLDING.format("fallen"), "rate_effect_pp", False),
        (HOLDING.format("changed"), "rate_effect_pp", False),
        (HOLDING.format("risen"), None, True),  # cites no rate, mix or other effect
        (HOLDING.format("grown"), "rate_effect_pp", True),
        ("D1 retention of installs would have risen by 0.91 pp.", "rate_effect_pp", True),
    ],
)
def test_the_counterfactual_form_is_registered_only_with_an_effect_cited(
    text: str, stat: str | None, is_refused: bool
) -> None:
    fact = effect(stat or "rate_effect_pp")
    held = fixture("case").ledger.extended([fact])
    cites = (OWN_IOS, fact.location) if stat else (OWN_IOS,)

    assert refused(said(text, cites, ledger=held), "D6 counterfactual") is is_refused


@pytest.mark.parametrize(
    ("text", "is_refused"),
    [
        ("Rerun when 2026-12-07 is complete.", False),
        ("Rerun when the data is complete.", True),
        ("Rerun when 2026-12-07 is done.", True),
        ("Rerun when tomorrow is complete.", True),
        ("The data is complete.", True),
    ],
)
def test_rerun_when_a_date_is_complete_is_registered_and_complete_alone_is_not(
    text: str, is_refused: bool
) -> None:
    assert bool(said(text)) is is_refused


# --- the range phrases --------------------------------------------------------------------------

WITHIN = "within the range of the 12 earlier changes"
LARGER = "larger than all 12 earlier changes, measured from the median of the 12 and this change, "
SMALLEST = "the smallest p this check can give is 0.0769"
FIVE = tuple(series(stat) for stat in ("current", "n", "median", "p_min")) + (LOOKS_M,)
FORM = "D8 range phrase form"
POSITION = "D8 phrase against the position"
RANGE = {"section": "range", "segment": "all"}


@pytest.mark.parametrize(
    ("text", "cites", "start"),
    [
        (f"The change of -7.99% is {LARGER}0.49%; {SMALLEST}.", FIVE, None),
        (
            f"The change of -7.99% is {LARGER.replace('all 12', 'all 11')}0.49%; {SMALLEST}.",
            FIVE,
            FORM,
        ),
        (
            f"The change of -7.99% is {LARGER.replace('of the 12', 'of the 11')}0.49%; {SMALLEST}.",
            FIVE,
            FORM,
        ),
        (f"The change of -7.99% is {LARGER}0.49%.", FIVE, FORM),  # no smallest p
        (f"The change of -7.99% is larger than all 12 earlier changes; {SMALLEST}.", FIVE, FORM),
        (f"The change of -7.99% is {LARGER}0.50%; {SMALLEST}.", FIVE, FORM),  # M is not the median
        (f"The change of -7.99% is {LARGER}0.49%; {SMALLEST}.", FIVE[:2] + FIVE[3:], FORM),
        (f"The change of -7.99% is {LARGER}0.49%; {SMALLEST}.", FIVE[:3] + FIVE[4:], FORM),
        (f"The change of -7.99% is {LARGER}0.49%; {SMALLEST}.", FIVE[:4], FORM),  # no looks
        (f"The change of -7.99% is {LARGER}0.49%; {SMALLEST}.", (CHANGE, LOOKS_M), FORM),
    ],
    ids=[
        "the-phrase-whole",
        "n-of-the-phrase-is-not-the-n-entry",
        "n-of-the-median-clause-is-not-the-n-entry",
        "no-smallest-p",
        "no-median-clause",
        "median-is-not-the-entry",
        "median-not-cited",
        "p-min-not-cited",
        "looks-not-cited",
        "no-range-entry-cited",
    ],
)
def test_larger_than_all_earlier_changes_is_allowed_only_with_what_the_contract_lists(
    text: str, cites: tuple[str, ...], start: str | None
) -> None:
    found = said(text, cites, **RANGE)

    assert (not found) if start is None else refused(found, start)


def test_a_range_phrase_needs_the_position_of_the_entry_of_the_declared_series() -> None:
    larger = f"The change of -7.99% is {LARGER}0.49%; {SMALLEST}."
    within = "The change of -7.99% is within the range of the 12 earlier changes; " + SMALLEST + "."
    edge = put(fixture("case").ledger, series("position"), "edge")
    short = "The change cannot be judged: history too short."
    looks = (series("n"), LOOKS_M)

    assert refused(said(larger, FIVE, base="within", **RANGE), POSITION)
    assert refused(said(larger, FIVE, ledger=edge, **RANGE), POSITION)
    assert refused(said(within, FIVE, ledger=edge, **RANGE), POSITION)
    assert refused(said(short, looks, **RANGE), POSITION)  # n is 12
    assert refused(said(short, looks, base="short", **RANGE), POSITION)  # n is n_min, 4
    assert said(short, looks, base="tiny", **RANGE) == []  # n is 2
    assert (
        said(short, looks, ledger=put(fixture("case").ledger, series("n"), "3", 3.0), **RANGE) == []
    )
    assert said("1 of 2 looks exceeded.", (series("n"), LOOKS_K, LOOKS_M), **RANGE) == []
    assert refused(said("1 of 2 looks exceeded.", (series("n"),), **RANGE), FORM)  # no looks
    assert refused(said("1 of 2 looks exceeded.", (LOOKS_K, LOOKS_M), **RANGE), FORM)  # no range
    moved = Ledger(  # the n and the position of the series are entries of another segment
        replace(e, location=make("range", **{**parse(e.location).keys, "seg": IOS}))
        if e.location in (series("n"), series("position"))
        else e
        for e in fixture("case").ledger
    )
    assert refused(said(larger, FIVE[:1] + FIVE[2:], ledger=moved, **RANGE), FORM)


@pytest.mark.parametrize(
    ("text", "cites", "start"),
    [
        (f"It is {WITHIN}; {SMALLEST}.", FIVE, None),
        (f"It is {WITHIN.replace('12', '11')}; {SMALLEST}.", FIVE, FORM),
        (f"It is {WITHIN}.", FIVE, FORM),  # no smallest p
        (f"It is {WITHIN}; {SMALLEST}.", FIVE[:3] + FIVE[4:], FORM),  # p_min not cited
        (
            f"It is {WITHIN}; {SMALLEST.replace('give', 'give with 11 earlier changes')}.",
            FIVE,
            FORM,
        ),
    ],
    ids=[
        "the-phrase-whole",
        "n-is-not-the-n-entry",
        "no-smallest-p",
        "p-min-not-cited",
        "smallest-n",
    ],
)
def test_within_the_range_needs_the_n_of_the_entry_and_the_smallest_p(
    text: str, cites: tuple[str, ...], start: str | None
) -> None:
    found = said(text, cites, base="within", **RANGE)

    assert (not found) if start is None else refused(found, start)


@pytest.mark.parametrize(
    ("changes", "cites_segment", "is_refused"),
    [
        ("earlier iOS changes", IOS, False),
        ("earlier changes", IOS, False),
        ("earlier Android changes", IOS, True),
        ("earlier iOS changes", "all", True),  # the entries cited are those of all players
    ],
)
def test_the_segment_of_the_sentence_names_the_series_and_may_stand_before_changes(
    changes: str, cites_segment: str, is_refused: bool
) -> None:
    held = fixture("case").ledger
    text = (
        f"The change of -12.07% is larger than all 12 {changes}, measured from the median of the "
        f"12 and this change, 0.58%; {SMALLEST}."
    )
    cites = tuple(series(stat, seg=cites_segment) for stat in ("current", "n", "median", "p_min"))

    found = said(text, (*cites, LOOKS_M), ledger=held, section="range", segment=IOS)

    assert bool(found) is is_refused


def test_a_looks_phrase_needs_an_entry_of_the_series_of_its_own_segment() -> None:
    held = fixture("case").ledger
    looks = "2 of 4 looks exceeded."

    assert (
        said(looks, (series("n", seg=IOS), LOOKS_M), ledger=held, **RANGE | {"segment": IOS}) == []
    )
    assert refused(
        said(looks, (series("n"), LOOKS_M), ledger=held, **RANGE | {"segment": IOS}), FORM
    )


def test_a_phrase_of_the_base_window_reads_the_entries_of_that_window() -> None:
    text = (
        "The change of the base window, 0.14%, is within the range of the 11 earlier changes; "
        "the smallest p this check can give with 11 earlier changes is 0.0833."
    )
    cites = (series("current", "W0"), series("n", "W0"), series("p_min", "W0"), LOOKS_M)

    assert said(text, cites, windows="W0", **RANGE) == []
    assert refused(said(text.replace("11", "12"), cites, windows="W0", **RANGE), FORM)
    assert refused(said(text.replace("with 11", "with 12"), cites, windows="W0", **RANGE), FORM)


def unusual(n: int, p_min: str) -> list[str]:
    text = (
        f"The change of -7.99% is larger than all {n} earlier changes, measured from the median "
        f"of the {n} and this change, 0.49%, and is unusual: the smallest p this check can give "
        f"is {p_min}."
    )
    held = put(fixture("case").ledger, series("n"), str(n), float(n))
    held = put(held, series("p_min"), p_min, float(p_min))
    return said(text, FIVE, ledger=held, **RANGE)


@pytest.mark.parametrize(
    ("n", "p_min", "start"),
    [(12, "0.0769", None), (9, "0.1000", None), (8, "0.1111", "D8 unusual at n=8")],
)
def test_unusual_needs_a_smallest_p_that_is_at_most_the_one_to_act_on(
    n: int, p_min: str, start: str | None
) -> None:
    found = unusual(n, p_min)

    assert (not found) if start is None else refused(found, start)


def test_unusually_is_allowed_where_unusual_is_and_neither_without_the_larger_than_phrase() -> None:
    text = f"The change of -7.99% is {LARGER}0.49%, and is unusually: {SMALLEST}."
    plain = "The change of -7.99% is unusual."

    assert said(text, FIVE, **RANGE) == []
    assert refused(said(plain, FIVE, **RANGE), "D8 noise word")
    assert refused(said(plain.replace("unusual", "unusually"), FIVE, **RANGE), "D8 noise word")


@pytest.mark.parametrize(
    "form",
    [
        "greater than any earlier change",
        "bigger than all earlier changes",
        "further than all earlier changes",
        "more extreme than any earlier changes",
        "usual range",
        "normal range",
        "typical range",
        "the variation",
        "the band",
        "outside the range",
        "inside the range",
        "within the range of the metric",
        "the biggest drop in the history",
        "the smallest drop in the history",
        "greater than all earlier changes",
        "bigger than any earlier change",
        "further than any earlier change",
        "more extreme than all earlier changes",
    ],
)
def test_a_loose_range_form_is_refused_in_any_sentence(form: str) -> None:
    assert refused(said(f"The change of -7.99% is the {form}.", (CHANGE,)), FORM)


def test_a_comparative_is_refused_only_in_a_sentence_that_cites_a_range_entry() -> None:
    text = "The change of -7.99% is steeper than all 12 earlier changes."

    assert said(text, (CHANGE,), section="what_moved") == []
    assert refused(said(text, (series("current"),), **RANGE), "D8 comparative")


# --- time words ---------------------------------------------------------------------------------


@pytest.mark.parametrize("word", ["after", "following", "since", "afterwards", "subsequently"])
def test_the_first_five_time_words_are_allowed_with_an_iso_date_in_a_describing_sentence(
    word: str,
) -> None:
    assert said(f"iOS fell 12.07% {word} 2026-11-19.") == []


@pytest.mark.parametrize(
    ("kind", "text", "is_refused"),
    [
        ("coincides", "iOS fell 12.07% after 2026-11-19.", True),
        ("hypothesis", "iOS fell 12.07% after 2026-11-19.", True),
        ("acts", "iOS fell 12.07% after 2026-11-19.", True),
        ("accounts", "iOS fell 12.07% after 2026-11-19.", False),
        ("describes", "iOS fell 12.07% when 2026-11-19 came.", True),  # a date does not lift it
        ("coincides", "iOS fell 12.07% when 2026-11-19 came.", True),
        ("describes", "iOS fell 12.07% before 2026-11-19.", False),  # `before` is free
    ],
)
def test_time_words_are_refused_by_kind_and_the_second_five_in_every_kind(
    kind: str, text: str, is_refused: bool
) -> None:
    assert refused(said(text, kind=kind), "D6 time word") is is_refused


# --- the shape of the problems -----------------------------------------------------------------


def test_the_nine_classes_of_this_part_hold_the_forms_of_their_lists_and_no_other() -> None:
    held = {
        name: (WORD_CLASSES[name].rules, len(WORD_CLASSES[name].forms))
        for name in (
            "causal",
            "confidence",
            "quantifier",
            "counterfactual",
            "equivalence",
            "noise",
            "range_phrases",
            "time",
            "forecast",
        )
    }

    assert held == {
        "causal": (("D14",), 97),
        "confidence": (("D14",), 15),
        "quantifier": (("D6",), 39),
        "counterfactual": (("D6",), 6),
        "equivalence": (("D6",), 25),
        "noise": (("D8",), 21),
        "range_phrases": (("D8",), 35),
        "time": (("D6",), 10),
        "forecast": (("D6",), 9),
    }


def test_a_message_names_each_word_once_as_it_is_read() -> None:
    found = said("The page c\u0430used it, and Caused\u200b it, and caused it too.")

    assert len(found) == 1
    assert found[0].startswith("D14 causal")
    assert found[0].count("'caused'") == 1


def test_a_rule_names_at_most_max_problem_lines_words_and_lines_and_counts_the_rest(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(verify_claims, "MAX_PROBLEM_LINES", 2)

    words = said("The page cause, causes, caused and causing it.")
    classes = said("The page will cause a likely, steady, real rise, most of it, after the page.")
    one_over = said("The page will cause a real rise.")

    assert len(words) == 1
    assert "'cause', 'causes' and 2 more" in words[0]
    assert len(classes) == 3
    assert "and 5 more (not listed" in classes[2]
    assert len(one_over) == 3
    assert "and 1 more (not listed" in one_over[2]


def test_problems_come_in_sentence_order_and_each_names_its_sentence() -> None:
    fx = fixture("case")
    first, second = (
        Sentence(
            id=f"S{number}",
            section="where",
            text=text,
            cites=(id_of(fx.ledger, OWN_IOS),),
            kind="describes",
            metric=METRIC,
            windows="W1",
            segment=IOS,
            event=None,
            age=None,
            cause_kind=None,
            predicts=None,
            check=None,
            expect=None,
            action=None,
        )
        for number, text in (
            (1, "Most of it will fall, real and caused by iOS."),
            (2, "Most of it is iOS."),
        )
    )

    found = check_claims(DraftReport(sentences=(first, second)), fx.ledger, fx.closed, fx.gates)

    assert [(p.code, p.where) for p in found] == [
        ("D14", "S1"),
        ("D6", "S1"),
        ("D8", "S1"),
        ("D6", "S1"),
        ("D6", "S2"),
    ]


def test_the_gap_of_three_dots_is_bounded_so_that_a_long_sentence_is_read_in_a_moment() -> None:
    fixture("case")  # built once, and not part of the time
    start = time.process_time()

    said("largest a " * 20000, FIVE, **RANGE)

    assert time.process_time() - start < 5
```

### Step 4 — run the tests and lint and watch them pass

```text
$ python -m pytest tests/test_log_pipeline.py -q
........................................................................ [ 87%]
..........                                                               [100%]
82 passed in 0.XXs
```

```text
$ python -m pytest tests/test_rules.py -q
........................................................................ [ 85%]
............                                                             [100%]
84 passed in 0.XXs
```

```text
$ python -m pytest tests/test_report_sections.py tests/test_rank.py tests/test_verify_claims.py -q
........................................................................ [ 26%]
........................................................................ [ 52%]
........................................................................ [ 78%]
...........................................................              [100%]
275 passed in 0.XXs
```

```text
$ ruff check src/analyst_iv_diagnose/quality.py src/analyst_iv_diagnose/computed_table.py src/analyst_iv_diagnose/gates.py src/analyst_iv_diagnose/diagnose.py src/analyst_iv_diagnose/tables.py src/analyst_iv_diagnose/report.py src/analyst_iv_diagnose/cli.py tests/test_log_pipeline.py tests/test_report_sections.py tests/test_rank.py tests/test_verify_claims.py
All checks passed!
```

The rules file adds 11 of the contract's example sentences (4 that pass and 7 that fail), which brings the count that the rule files hold to 76 of 165, and two rows of the battery (a withheld cite and a spelled quantity) to the one that it already held, three of the nine. The whole suite and the linter over everything built so far, which also run the scaffold's guard over the new files (nothing here imports Referee, numpy, scipy or yaml), are the last command; its output is not quoted, since it changes with every task.

```bash
python -m pytest -q && ruff check src tests
```

### Step 5, evidence (a record, not a step)

The writers made **63 hand-made changes** to the code of this task, after it was written: each on its own, on a private copy, with the task's tests run against it and the change undone. 59 were refused by at least one test and 4 were refused by no test; the 4 are listed below with the reason given for it.
The changes are to the edges of the check (each end of the windows, the kinds that break a series, an empty log read as none), to the blockers (each count and boundary, a ramp counted for every ramp or for another kind, the total named `all`, a series reported once for each event, a withheld relation read, the retention, ratio and day-pair conditions taken out), to the pipeline (the direction of the onset, a headline within the usual range, the names the premise reads, a scope series read or not, a run with no log read as an empty one), to the writers of the four families (each value, the share floor, the order of the ranges), to the daily series of a dimension's value that the range of a scope reads (one earlier day counted twice) and to the table, the section and the flag (the level rule, a withheld cell, escaping, a name with a bar, the order of the lags).

Four changes were refused by no test, nor by the tests of the files they touch: the order of the two groups of range entries and of the table of writers changes no entry, a share of 0 is under its floor and is written without a text in any case, and the guard that keeps a rate headline beyond all earlier changes from relations needs about 20 weeks of a rate that no test builds. Three rows were cut or changed because no change told them from the rest: the count of passed checks (it follows from the other two counts of seven), the assertion that the ledger follows the family order (it compared the ledger with the list that wrote it), and the start of ev5, a point event, now the campaign's.

### Step 6 — commit

```bash
(
  cd "$(git rev-parse --show-toplevel)" &&
  git add analyst-iv-diagnose/src/analyst_iv_diagnose/quality.py analyst-iv-diagnose/src/analyst_iv_diagnose/computed_table.py analyst-iv-diagnose/src/analyst_iv_diagnose/gates.py analyst-iv-diagnose/src/analyst_iv_diagnose/diagnose.py analyst-iv-diagnose/src/analyst_iv_diagnose/tables.py analyst-iv-diagnose/src/analyst_iv_diagnose/report.py analyst-iv-diagnose/src/analyst_iv_diagnose/cli.py analyst-iv-diagnose/tests/test_log_pipeline.py analyst-iv-diagnose/tests/data/rules/events.json analyst-iv-diagnose/tests/test_report_sections.py analyst-iv-diagnose/tests/test_rank.py analyst-iv-diagnose/tests/test_verify_claims.py &&
  git commit -m "feat(analyst-iv-diagnose): the change log in the pipeline: events, relations, coverage and the log blockers"
)
```

**Limits.**
- A rate headline that is beyond all earlier changes was not run with a log: the clause that keeps its relations and candidates out is written from contract 4.9 and no test refuses its removal, and a retention headline is not reached by a run yet, so its blocker was tried only from a header edited to say so.
- An event whose scope names two dimensions was not run through the pipeline: its series range is not written and it is read on the total, which only the functions of T26 were tried on; a log of 30 events and a ledger near the limit of 400,000 characters were not run either.
- `experiment_ramp_overlaps` reads "overlaps the onset" as the ramp being in the candidate window (the relation says `in_window`), so a ramp that meets the overlap window but not the candidate window gives no blocker; this reading was not compared with another.
- A relation's onset is searched in the direction of the headline's change and a series range's in the series' own direction (contract 4.3); a series that moved the other way was tried only on the case's Android series, which rose and has no fall.
- Each logged event enters the gates as one that is not read: no condition, rival or fit is read, nothing is offered, and no sentence of the contract that cites a gate can be run on the case yet.
- The order between the range entries of the series that events name and ranges given to the run for another reason (the installs) was not tried, since none exists yet.
- The changes of Step 5 are hand-made and not exhaustive.
