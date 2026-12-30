"""The change log in the pipeline: the entries it adds, the data check it makes live, the blockers
it gives, what is printed and what a flag does.

The case is the fixture. Its figures (onsets, lags, overlaps and the chance count) are those of
the generator of the case and of the contract's reference values. The sentences of the contract
that cite these entries are the rows of tests/data/rules/events.json, which test_rules.py runs.
Nothing here needs a network, a key or a model.
"""

from __future__ import annotations

import functools
import unicodedata
from dataclasses import replace
from datetime import date, timedelta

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
from tests.test_ratio_pipeline import D1, FUNNEL_HEADER, RATIO_HEADER, STEPS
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


# Six whole weeks of a rate by day, up to the end of the current week, that is steady for five
# weeks and then falls: the ratio is iOS returning 5 of 10 installs a day (3 of 10 in the current
# week) and Android 3 of 10; the funnel has 1,000, 800, 600 and 180 users at its four steps (100
# at the last in the current week).
DAYS = [date(2026, 10, 19) + timedelta(days=n) for n in range(42)]
CURRENT = date(2026, 11, 23)
RATIO_DAYS = "period,platform,numerator,denominator\n" + "".join(
    f"{day},iOS,{3 if day >= CURRENT else 5},10\n{day},Android,3,10\n" for day in DAYS
)
FUNNEL_DAYS = "period,step,value\n" + "".join(
    f"{day},{step},{users}\n"
    for day in DAYS
    for step, users in zip(STEPS, (1000, 800, 600, 100 if day >= CURRENT else 180), strict=True)
)


def ratio_run(tmp_path, table=D1, header=RATIO_HEADER):
    (tmp_path / "header.md").write_text(header)
    (tmp_path / "breakdown.csv").write_text(table)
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


@pytest.mark.parametrize(
    ("header", "table"),
    [(RATIO_HEADER, RATIO_DAYS), (FUNNEL_HEADER, FUNNEL_DAYS)],
    ids=["a-ratio", "a-funnel"],
)
def test_a_rate_that_fell_beyond_all_its_earlier_changes_still_has_no_relation_or_candidates(
    tmp_path, header, table
):
    prepared = ratio_run(tmp_path, table, header)

    entries = texts(prepared.ledger)
    metric = prepared.computed.movements[0].metric
    # only a total that is beyond all its earlier changes reaches the guard of the relations
    position = make("range", metric=metric, win="W1", seg="all", stat="position")
    assert entries[position] == "beyond_all"
    assert not {family_of(location) for location in entries} & {"relation", "candidates"}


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
    events = tables.events_table(ledger) if given else []
    assert events == (section(markdown, "What coincides")[: len(events)] if given else [])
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
