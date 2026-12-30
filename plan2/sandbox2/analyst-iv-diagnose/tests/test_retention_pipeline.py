"""Retention in the pipeline: the cells, the installs and the contrasts it writes, the checks that
read the table, the headline mode, the blockers and what is printed.

The case's retention table (two weeks, set B) and its six-week table (`retention6w`) are held here
as literals, counted once from the CSV outside the repository with the formulas written out (a
Wilson interval, Newcombe's hybrid interval, sums over days), never read from the code. The two
interval functions are pinned by `tests/test_cohorts.py`. The checks have small worlds made by
editing the case's table, so that each boundary has its own answer.
"""

from __future__ import annotations

import csv
import functools
import io
import tempfile
from dataclasses import replace
from datetime import date, timedelta
from fractions import Fraction
from pathlib import Path

import pytest

from analyst_iv_diagnose import tables
from analyst_iv_diagnose.cli import main
from analyst_iv_diagnose.cohorts import Interval
from analyst_iv_diagnose.computed_table import facts, segment_names
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare, run_diagnosis
from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.header import read_header
from analyst_iv_diagnose.locations import family_of, make, parse
from analyst_iv_diagnose.periods import build_windows
from analyst_iv_diagnose.premise import PremiseQuotes
from analyst_iv_diagnose.quality import run_checks
from analyst_iv_diagnose.readers.breakdown import read_breakdown
from analyst_iv_diagnose.readers.retention import read_retention
from analyst_iv_diagnose.readers.table import read_table
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from analyst_iv_diagnose.report import Diagnosis, render_markdown
from tests import recipes
from tests.case_data import edited, file_set
from tests.test_report import headings, section

RET = "D1 retention of installs"
DAU = "Daily active players"
IOS = "platform=iOS"
ANDROID = "platform=Android"
EVENTS = ("ev1", "ev2", "ev3", "ev4", "ev5", "ev6")
DEFINITION = (
    "kind on; return_event any session; anchor_event install; denominator all_installs;"
    " window_model calendar; lag_days 0"
)
CLOSED_FOR_RETENTION = "closed: relations are computed for additive headlines"


def scratch() -> Path:
    return Path(tempfile.mkdtemp())


def ask(files: dict[str, Path]) -> DiagnoseRequest:
    return DiagnoseRequest(
        paths=files, current=None, base=None, no_model=True, max_repairs=DEFAULT_MAX_REPAIRS
    )


def six_weeks_files() -> dict[str, Path]:
    return {**file_set("B"), "retention": file_set("C")["retention"]}


def headline_files(files: dict[str, Path] | None = None) -> dict[str, Path]:
    """The case (or these files) without the breakdown, and a header whose headline is the
    retention."""
    kept = {r: p for r, p in (files or file_set("B")).items() if r not in ("breakdown", "players")}
    return edited(kept, "header", with_headline, scratch())


def with_headline(text: str) -> str:
    return "headline: retention\n" + text.replace("metric: Daily active players", f"metric: {RET}")


@functools.cache
def case() -> Diagnosis:
    return run_diagnosis(ask(file_set("B"))).diagnosis


@functools.cache
def six_weeks() -> Diagnosis:
    return run_diagnosis(ask(six_weeks_files())).diagnosis


@functools.cache
def headline() -> Diagnosis:
    return run_diagnosis(ask(headline_files())).diagnosis


def texts(diagnosis: Diagnosis, family: str) -> dict[str, str]:
    return {e.location: e.text for e in diagnosis.ledger if family_of(e.location) == family}


def ret(seg: str, stat: str, win: str = "W1") -> str:
    keys = {"metric": RET, "win": win, "age": "1", "seg": seg, "stat": stat}
    return make("retention", **keys, **({} if seg == "all" else {"dim": "platform"}))


def inst(seg: str, stat: str) -> str:
    dim = {} if seg == "all" else {"dim": "platform"}
    return make("installs", win="W1", seg=seg, stat=stat, **dim)


def rng(stat: str) -> str:
    return make("range", metric=RET, win="W1", seg="all", age="1", stat=stat)


# ----------------------------------------------------------------------------- the entries

# Counted once from the CSV, outside the repository: the sums of the seven cohort days of each
# window at age 1, the Wilson interval of each and Newcombe's interval of the difference. A segment
# is at 1 - 0.05 / 2 (two segment values at one declared age).
CELLS = {
    "all": ["6438", "4411", "2414", "1562", "36.32", "38.69", "34.01", "36.83",
            "-0.039204", "-0.002390", "95.0"],
    IOS: ["3974", "2011", "1762", "922", "42.58", "46.11", "43.37", "48.35",
          "-0.015362", "0.045641", "97.5"],
    ANDROID: ["2464", "2400", "652", "640", "24.52", "28.50", "24.69", "28.74",
              "-0.026312", "0.030447", "97.5"],
}  # fmt: skip
CELL_STATS = (
    "cohort_size_base", "cohort_size_current", "retained_base", "retained_current",
    "wilson_low_base", "wilson_high_base", "wilson_low_current", "wilson_high_current",
    "newcombe_low", "newcombe_high", "interval_level",
)  # fmt: skip


def expected_cells() -> dict[str, str]:
    found = {}
    for seg, values in CELLS.items():
        found[ret(seg, "cell_state")] = "observable"
        found |= {ret(seg, stat): text for stat, text in zip(CELL_STATS, values, strict=True)}
        found[ret(seg, "definition")] = DEFINITION
        if seg != "all":
            found[ret(seg, "segment_sum")] = "yes"
    return found


def test_the_case_gives_the_cells_of_each_row_at_the_declared_age_and_lists_no_other_age():
    assert texts(case(), "retention") == expected_cells()


# The cohort sizes of the two windows: iOS fell 49.40%, Android 2.60% and all installs 31.48%.
# A day is below the base when its size is under that of the same weekday a week before.
INSTALLS = {
    "all": ["6438", "4411", "-31.48", "2026-11-23", "7"],
    IOS: ["3974", "2011", "-49.40", "2026-11-23", "7"],
    ANDROID: ["2464", "2400", "-2.60", "2026-11-24", "3"],
}
INSTALL_STATS = ("base", "current", "change_pct", "first_day_below_base", "days_below_base")


def installs_of(seg: str, values: list[str]) -> dict[str, str]:
    return {inst(seg, stat): text for stat, text in zip(INSTALL_STATS, values, strict=True)}


def test_the_case_gives_the_installs_of_each_row_with_their_days_below_the_base_week():
    # no onset: the table holds 14 days and an onset needs 42
    assert texts(case(), "installs") == {
        location: text
        for seg, values in INSTALLS.items()
        for location, text in installs_of(seg, values).items()
    }


def test_a_rise_names_the_days_above_the_base_week_in_place_of_those_below_it():
    computed = case().computed
    rose = replace(computed, installs=tuple(replace(i, rise=True) for i in computed.installs))

    stats = {
        parse(fact.location).keys["stat"]
        for fact in facts(rose)
        if family_of(fact.location) == "installs"
    }

    assert {"first_day_above_base", "days_above_base"} <= stats
    assert not {"first_day_below_base", "days_below_base"} & stats


def pooled(text: str, first: int, last: int) -> Fraction:
    """The retained over the cohort size of the `all` rows of age 1 of November's days."""
    rows = [
        r for r in csv.reader(io.StringIO(text))
        if r[6] == "all" and r[2] == "1" and first <= int(r[0][-2:]) <= last
    ]  # fmt: skip
    return Fraction(sum(int(r[5]) for r in rows), sum(int(r[4]) for r in rows))


def repeat_the_all_row_of_the_25th(text: str) -> str:
    rows = list(csv.reader(io.StringIO(text)))
    rows.append(
        next(r for r in rows if r[:3] == ["2026-11-25", "2026-11-25", "1"] and r[6] == "all")
    )
    out = io.StringIO()
    csv.writer(out, lineterminator="\n").writerows(rows)
    return out.getvalue()


@pytest.mark.parametrize(
    ("make_files", "role", "edit", "last_day"),
    [
        pytest.param(
            lambda: file_set("B"), "retention", repeat_the_all_row_of_the_25th, 29,
            id="a-row-given-twice",
        ),
        pytest.param(  # the headline age is compared whatever its cells, and its check withholds it
            headline_files, "header", lambda t: t.replace("2026-12-01", "2026-11-30"), 28,
            id="the-cell-of-the-last-day-is-not-yet-observable",
        ),
    ],
)  # fmt: skip
def test_the_rate_counts_each_row_once_and_leaves_out_a_cell_that_cannot_be_observed_yet(
    make_files, role, edit, last_day
):
    text = file_set("B")["retention"].read_text()
    files = edited(make_files(), role, edit, scratch())

    moved = next(m for m in prepare(ask(files)).computed.movements if m.age == 1)

    assert (moved.base, moved.current) == (pooled(text, 16, 22), pooled(text, 23, last_day))


@pytest.mark.parametrize(
    ("make_files", "ages", "moved"),
    [
        pytest.param(lambda: file_set("B"), "1, 7", {None, 1}, id="in-a-dau-run"),
        pytest.param(headline_files, "7, 1", {7, 1}, id="the-headline-age-of-a-retention-run"),
    ],
)
def test_an_age_that_is_not_yet_observable_is_not_compared_unless_it_is_the_headline_age(
    make_files, ages, moved
):
    files = edited(
        make_files(), "header", lambda t: t.replace("retention.ages: 1", f"retention.ages: {ages}"),
        scratch(),
    )  # fmt: skip

    assert {m.age for m in prepare(ask(files)).computed.movements} == moved


def test_an_age_that_the_header_declares_and_the_file_has_no_row_of_is_refused():
    files = edited(
        file_set("B"), "header", lambda t: t.replace("retention.ages: 1", "retention.ages: 1, 30"),
        scratch(),
    )  # fmt: skip

    with pytest.raises(
        InputError, match=r"retention\.ages declares D30, of which the retention file"
    ):
        prepare(ask(files))


def without_retention_keys(text: str) -> str:
    lines = text.splitlines(keepends=True)
    return "".join(line for line in lines if not line.startswith("retention."))


def blanked(first: str, last: str, age: str):
    """An edit that blanks `retained` in the total rows of the cohorts first..last at that age."""

    def edit(text: str) -> str:
        rows = [line.split(",") for line in text.splitlines()]
        for row in rows[1:]:
            if row[2] == age and first <= row[0] <= last and row[6] == "all":
                row[5] = ""
        return "".join(",".join(row) + "\n" for row in rows)

    return edit


@pytest.mark.parametrize(
    ("make_files", "edits", "asked", "moved"),
    [
        pytest.param(
            lambda: file_set("B"), {"header": without_retention_keys},
            [(
                "missing", "header.retention.metric",
                "the header has no retention keys; give retention.metric and what a retained"
                " install is (retention.kind, return_event, anchor_event, denominator and"
                " window_model)",
            )],
            None,
            id="a-retention-file-and-a-header-without-retention-keys",
        ),
        pytest.param(
            headline_files, {"header": lambda t: t.replace("2026-12-01", "2026-11-24")},
            [(
                "data", "retention",
                "the retention at D1 cannot be taken: no cohort of 2026-11-23..2026-11-29 has"
                " reached D1 by as_of 2026-11-24; use an earlier age or a later as_of",
            )],
            None,
            id="a-retention-headline-whose-window-has-no-cohort-at-its-age-by-as_of",
        ),
        pytest.param(  # a blank that is due is a cohort that has reached the age: no "not reached"
            headline_files,
            {
                "header": lambda t: t.replace("2026-12-01", "2026-11-25"),
                "retention": blanked("2026-11-23", "2026-11-23", "1"),
            },
            [(
                "data", "retention",
                "the retention at D1 cannot be taken: the denominator of 2026-11-23..2026-11-29"
                " is 0, so no rate is defined",
            )],
            None,
            id="a-window-whose-only-reached-cohort-is-blank",
        ),
        pytest.param(  # a blank in the base week that is due is a missing cell, not an early one
            headline_files,
            {
                "header": lambda t: t.replace("retention.ages: 1", "retention.ages: 1, 7"),
                "retention": blanked("2026-11-16", "2026-11-22", "7"),
            },
            [],
            {1},
            id="an-age-after-the-headlines-with-no-rate-to-take-is-left-out-and-the-run-goes-on",
        ),
    ],
)  # fmt: skip
def test_a_retention_that_cannot_be_read_gives_the_question_or_leaves_the_age_out(
    make_files, edits, asked, moved
):
    files = make_files()
    for role, edit in edits.items():
        files = edited(files, role, edit, scratch())

    prepared = prepare(ask(files))

    assert [(q.kind, q.path, q.text) for q in prepared.questions] == asked
    got = None if prepared.computed is None else {m.age for m in prepared.computed.movements}
    assert got == moved


def sixty_countries_over_six_weeks(*ages: int):
    """An edit that gives the retention file 42 install days of 60 countries and the total at each
    age."""

    def edit(text: str) -> str:
        rows = ["cohort_start,cohort_end,age,age_unit,cohort_size,retained,country"]
        for offset in range(42):
            day = (date(2026, 10, 19) + timedelta(days=offset)).isoformat()
            for age in ages:
                rows.append(f"{day},{day},{age},day,6000,2100,all")
                rows += [f"{day},{day},{age},day,100,35,c{n:02d}" for n in range(60)]
        return "\n".join(rows) + "\n"

    return edit


@pytest.mark.parametrize(
    ("edits", "holds"),
    [
        pytest.param(
            {"retention": sixty_countries_over_six_weeks(1)}, "60 segment values and 1 age",
            id="sixty-countries",
        ),
        pytest.param(
            {
                "header": lambda t: t.replace("retention.ages: 1", "retention.ages: 1, 7"),
                "retention": sixty_countries_over_six_weeks(1, 7),
            },
            "60 segment values and 2 ages",
            id="sixty-countries-at-two-ages",
        ),
        pytest.param(
            {"brief": lambda t: t.rstrip("\n") + "x" * 400_000}, None, id="a-long-brief",
        ),
    ],
)  # fmt: skip
def test_a_ledger_over_its_limit_names_the_retention_table_when_that_is_the_largest_family(
    edits, holds
):
    files = file_set("B")
    for role, edit in edits.items():
        files = edited(files, role, edit, scratch())

    (question,) = prepare(ask(files)).questions

    assert (question.kind, question.path) == ("data", "ledger")
    assert question.text.startswith("the ledger renders to ")
    named = f"; the retention table writes the most of analyst-iv-diagnose: it holds {holds};"
    assert (named in question.text) == (holds is not None)
    assert question.text.endswith(" list fewer") == (holds is not None)


# ----------------------------------------------------------------------------- range and looks

LOOKS_B = {"m": "7", "k": "3", "m_series": "4", "m_intervals": "3", "m_contrasts": "0"}
LOOKS_C = {"m": "10", "k": "5", "m_series": "5", "m_intervals": "3", "m_contrasts": "2"}


@pytest.mark.parametrize(
    ("run", "count", "usual"),
    [
        pytest.param(
            case,
            LOOKS_B,
            {"n": "0", "p_min": "1.0000", "position": "cannot_be_judged"},
            id="two-weeks-have-no-history",
        ),
        pytest.param(
            six_weeks,
            LOOKS_C,
            {"n": "4", "p_min": "0.2000", "position": "beyond_all"},
            id="six-weeks-have-four-earlier-changes",
        ),
    ],
)
def test_the_retention_range_and_the_looks_count_the_series_the_intervals_and_the_contrasts(
    run, count, usual
):
    diagnosis = run()

    assert {stat: texts(diagnosis, "looks")[make("looks", stat=stat)] for stat in count} == count
    assert {stat: texts(diagnosis, "range")[rng(stat)] for stat in usual} == usual


@pytest.mark.parametrize(
    ("low", "high", "k"),
    [
        pytest.param(-0.01, 0.01, 3, id="an-interval-around-zero"),
        pytest.param(2.48e-8, 0.05, 3, id="a-low-that-prints-as-0.000000"),
        pytest.param(-0.05, -2.48e-8, 3, id="a-high-that-prints-as-0.000000"),
        pytest.param(5e-7, 0.05, 8, id="a-low-that-prints-as-0.000001"),
        pytest.param(-0.05, -5e-7, 8, id="a-high-that-prints-as-minus-0.000001"),
    ],
)
def test_an_interval_or_a_contrast_is_exceeded_when_the_figures_it_prints_leave_out_zero(
    low, high, k
):
    computed = six_weeks().computed  # 10 looks: 5 series (3 beyond all), 3 intervals, 2 contrasts
    cells = tuple(
        replace(c, newcombe=Interval(low=low, high=high, level=c.newcombe.level))
        if c.newcombe
        else c
        for c in computed.retention
    )
    contrasts = tuple(replace(c, low=low, high=high) for c in computed.contrasts)

    found = {
        parse(f.location).keys["stat"]: f.text
        for f in facts(replace(computed, retention=cells, contrasts=contrasts))
        if family_of(f.location) == "looks"
    }

    assert (found["m"], found["k"]) == ("10", str(k))  # 3 series, and 5 when the figures differ


# ----------------------------------------------------------------------------- the contrasts

CONTRASTS = {
    ("ev4", ANDROID): ["28.10", "26.38", "-0.017171", "-0.042337", "0.007980", "95.0", "7"],
    ("ev5", IOS): ["42.65", "45.57", "0.029156", "0.005974", "0.052331", "95.0", "7"],
}
CONTRAST_STATS = (
    "rate_before", "rate_from", "change_pp", "low", "high", "interval_level", "days_each_side"
)  # fmt: skip


def test_the_six_week_table_gives_the_contrast_of_the_two_events_with_a_week_a_side():
    expected = {
        make("contrast", ev=ev, age="1", seg=seg, stat=stat): text
        for (ev, seg), values in CONTRASTS.items()
        for stat, text in zip(CONTRAST_STATS, values, strict=True)
    }

    assert texts(six_weeks(), "contrast") == expected  # the other four events have no 7 days
    assert not texts(case(), "contrast")  # the two weeks of the case have no event with 7 a side


def test_the_six_week_table_gives_the_cells_of_the_older_window_the_onset_and_the_installs_lag():
    six = six_weeks()
    lag = make("relation", metric=DAU, win="W1", seg=IOS, ev="ev5", stat="installs_lag")

    assert {parse(location).keys["win"] for location in texts(six, "retention")} == {"W0", "W1"}
    assert texts(six, "installs")[inst(IOS, "installs_onset")] == "2026-11-23"
    assert texts(six, "relation")[lag] == "0"


# ----------------------------------------------------------------------------- the headline

# The same figures as the case's ratio table: a marginal change of -2.08 pp, which is a mix
# effect of -2.99 pp and a rate effect of +0.91 pp, and the rate of every segment up.
MOVEMENT = {"base": "37.50", "current": "35.41", "change_pp": "-0.020846"}
WHOLE = {
    "cuts": "0", "rate_effect_pp": "0.009053", "mix_effect_pp": "-0.029900", "reversal": "yes",
    "entry_exit": "none",
}  # fmt: skip
SEGMENTS = {
    IOS: ["1762", "922", "3974", "2011", "-1963", "-49.40", "44.34", "45.85",
          "0.015096", "0.008101", "61.7", "45.6", "1"],
    ANDROID: ["652", "640", "2464", "2400", "-64", "-2.60", "26.46", "26.67",
              "0.002056", "0.000953", "38.3", "54.4", "2"],
}  # fmt: skip
SEGMENT_STATS = (
    "numerator_base", "numerator_current", "denominator_base", "denominator_current",
    "denominator_change", "denominator_change_pct", "rate_base", "rate_current",
    "rate_change_pp", "rate_term_pp", "share_base", "share_current", "rank",
)  # fmt: skip


def split_key(seg: str, stat: str) -> str:
    return make("split", metric=RET, win="W1", dim="platform", seg=seg, age="1", stat=stat)


@pytest.mark.parametrize("run", [pytest.param(case, id="in-a-dau-run"), pytest.param(headline)])
def test_the_retention_movement_and_its_split_by_platform_are_the_same_in_either_headline(run):
    diagnosis = run()
    want_split = {split_key("all", stat): text for stat, text in WHOLE.items()}
    for seg, values in SEGMENTS.items():
        want_split |= {
            split_key(seg, stat): text for stat, text in zip(SEGMENT_STATS, values, strict=True)
        }

    got_movement = texts(diagnosis, "movement")
    got_split = {k: v for k, v in texts(diagnosis, "split").items() if f'"{RET}"' in k}

    assert {
        stat: got_movement[make("movement", metric=RET, win="W1", seg="all", age="1", stat=stat)]
        for stat in MOVEMENT
    } == MOVEMENT
    assert got_split == want_split


def test_a_retention_headline_reads_no_breakdown_and_closes_every_event_for_want_of_a_relation():
    prepared = prepare(ask(headline_files()))
    diagnosis = headline()
    longer = prepare(ask(headline_files(six_weeks_files())))  # a table with events to contrast

    assert prepared.questions == () and prepared.breakdown is None
    assert longer.computed.contrasts == ()
    assert not {family_of(e.location) for e in diagnosis.ledger} & {
        "relation", "candidates", "lifecycle", "contrast"
    }  # fmt: skip
    assert {e.ev: e.state for e in diagnosis.gates.events} == dict.fromkeys(
        EVENTS, CLOSED_FOR_RETENTION
    )
    # the retention range of two weeks cannot be judged and is no look; the intervals are three
    assert {stat: texts(diagnosis, "looks")[make("looks", stat=stat)] for stat in LOOKS_B} == {
        "m": "3", "k": "1", "m_series": "0", "m_intervals": "3", "m_contrasts": "0",
    }  # fmt: skip


# ----------------------------------------------------------------------------- the checks


def world(source="B", **changes):
    """The case's header and windows, the retention table of its set `source` (B has two weeks, C
    six) and the header edited by `changes`."""
    path = file_set("B")["header"]
    header = read_header(path.read_text(), source=path.name, flags={}).header
    header = replace(header, **changes)
    windows = build_windows(header.current, header.base, header.basis)
    retention = file_set(source)["retention"]
    table = read_table(retention.name, retention.read_bytes())
    return header, windows, read_retention(table, header)


def check_of(name, header, windows, table, data=None):
    return next(c for c in run_checks(header, windows, data, retention=table) if c.name == name)


def checked(name, header, windows, table):
    check = check_of(name, header, windows, table)
    return check.state, check.reason


def cell(table, start, age, seg=IOS):
    dim, value = (None, "all") if seg == "all" else seg.split("=")
    return next(
        c for c in table.cells if (c.cohort_start, c.age, c.dim, c.seg) == (start, age, dim, value)
    )


D25, D16 = date(2026, 11, 25), date(2026, 11, 16)


def blank(table):
    return replace(table, cells=tuple(
        replace(c, retained=None) if c is cell(table, D25, 1) else c for c in table.cells
    ))  # fmt: skip


def absent(table):
    return replace(table, cells=tuple(c for c in table.cells if c is not cell(table, D25, 1)))


def twice(table):
    return replace(table, cells=(*table.cells, replace(cell(table, D25, 1), line=999)))


def resized(table):
    return replace(table, cells=tuple(
        replace(c, cohort_size=c.cohort_size + 1) if c is cell(table, D16, 7) else c
        for c in table.cells
    ))  # fmt: skip


def test_a_blank_an_absent_a_repeated_cell_or_a_changing_cohort_size_fails_rows_complete():
    header, windows, table = world()
    first = cell(table, D25, 1).line
    rows = [
        (table, "passed", ""),
        (blank(table), "failed", "2026-11-25 D1 platform=iOS is blank"),
        (absent(table), "failed", "2026-11-25 D1 platform=iOS has no row"),
        (
            twice(table),
            "failed",
            f"2026-11-25 D1 platform=iOS is repeated at row 999 (first at row {first})",
        ),
        (
            resized(table),
            "failed",
            "2026-11-16 platform=iOS has cohort_size 584 at D1 and 585 at D7",
        ),
    ]

    for edit, state, reason in rows:
        assert checked("rows_complete", header, windows, edit) == (state, reason)


OTHER_LETTERS = "differ only in letter case"


@pytest.mark.parametrize(
    ("column", "renames", "state", "reason"),
    [
        pytest.param("platform", {"iOS": "Web"}, "passed", "", id="a-segment-the-breakdown-lacks"),
        pytest.param(
            "platform",
            {"iOS": "ios"},
            "failed",
            f"retention platform=ios and breakdown platform=iOS {OTHER_LETTERS}",
            id="a-value-in-other-letters",
        ),
        pytest.param(
            "platform",
            {"iOS": "ios", "Android": "android"},
            "failed",
            "2 missing or duplicate rows; first: retention platform=android and breakdown"
            f" platform=Android {OTHER_LETTERS}",
            id="two-values-in-other-letters-are-two",
        ),
        pytest.param(
            "Platform",
            {},
            "failed",
            f"retention column Platform and breakdown column platform {OTHER_LETTERS}",
            id="a-column-in-other-letters",
        ),
    ],
)
def test_a_segment_that_the_breakdown_spells_in_other_letters_fails_rows_complete(
    column, renames, state, reason
):
    header, windows, table = world()
    path = file_set("B")["breakdown"]
    data = read_breakdown(read_table(path.name, path.read_bytes()), header)
    respelt = replace(table, segment_columns=(column,), cells=tuple(
        c if c.dim is None else replace(c, dim=column, seg=renames.get(c.seg, c.seg))
        for c in table.cells
    ))  # fmt: skip

    check = check_of("rows_complete", header, windows, respelt, data)

    assert (check.state, check.reason) == (state, reason)


def test_a_cell_that_cannot_be_observed_yet_is_not_a_hole_and_age_7_is_not_read():
    # the cohort of the 29th has its day 1 on the 30th, a day that as_of 2026-11-30 has not
    # finished; the age 7 cells of the case are blank and age 7 is not declared
    header, windows, table = world(as_of=date(2026, 11, 30))
    last = cell(table, date(2026, 11, 29), 1, seg="all")
    table = replace(table, cells=tuple(replace(c, retained=None) if c is last else c
                                       for c in table.cells))  # fmt: skip

    assert any(c.retained is None and c.age == 7 for c in table.cells)
    assert checked("rows_complete", header, windows, table) == ("passed", "")


def test_the_rows_of_a_segment_column_that_do_not_add_to_the_all_row_fail_parts_sum_to_total():
    header, windows, table = world()
    bumped = cell(table, D25, 1)
    table_off = replace(table, cells=tuple(
        replace(c, retained=c.retained + 1) if c is bumped else c for c in table.cells
    ))  # fmt: skip
    alone = replace(table, segment_columns=(), cells=tuple(c for c in table.cells if c.dim is None))
    # six weeks: an iOS row of the window before the base week, which is read as well
    header_c, windows_c, long = world("C")
    older = cell(long, date(2026, 11, 10), 1)
    long_off = replace(long, cells=tuple(
        replace(c, retained=c.retained + 1) if c is older else c for c in long.cells
    ))  # fmt: skip

    assert checked("parts_sum_to_total", header, windows, table) == ("passed", "")
    assert checked("parts_sum_to_total", header_c, windows_c, long) == ("passed", "")
    for header_of, windows_of, edit in (
        (header, windows, table_off),
        (header_c, windows_c, long_off),
    ):
        assert checked("parts_sum_to_total", header_of, windows_of, edit) == (
            "failed",
            "the rows of platform do not add to the all row at D1",
        )
    assert checked("parts_sum_to_total", header, windows, alone) == (
        "not_checkable",
        "the retention table has no segment column",
    )
    assert check_of("parts_sum_to_total", header, windows, table_off).needs == (
        "a retention table whose segment rows add to its all row"
    )
    assert check_of("parts_sum_to_total", header, windows, alone).needs == (
        "a segment column in the retention table"
    )


def test_a_row_that_a_cohort_lacks_fails_parts_sum_to_total_as_a_row_that_is_not_there():
    header, windows, table = world()
    young = date(2026, 11, 29)
    no_young_cohort = replace(table, cells=tuple(c for c in table.cells if c.cohort_start != young))

    assert checked("parts_sum_to_total", header, windows, absent(table)) == (
        "failed",
        "no row for 2026-11-25 D1 platform=iOS",
    )
    assert checked("parts_sum_to_total", header, windows, no_young_cohort) == (
        "failed",
        "no row for 2026-11-29 D1 all",
    )
    in_the_lag = replace(header, retention=replace(header.retention, lag_days=2))
    assert checked("parts_sum_to_total", in_the_lag, windows, no_young_cohort) == (
        "failed",  # a cell inside the lag is provisional: its day is complete, so its row is due
        "no row for 2026-11-29 D1 all",
    )


def without_cohort(day: str):
    """An edit of the retention file that leaves out every row of the cohort of `day`."""

    def edit(text: str) -> str:
        rows, out = list(csv.reader(io.StringIO(text))), io.StringIO()
        csv.writer(out, lineterminator="\n").writerows(
            [rows[0], *(row for row in rows[1:] if row[0] != day)]
        )
        return out.getvalue()

    return edit


def read_alone(diagnosis: Diagnosis) -> dict[str, str]:
    """The entries that do not read the cohort that is left out: not the installs, which a cohort
    with no row leaves unsaid, nor the gates that read them, nor in a retention cell the size of
    the current week and the sum of the segments, which it leaves unsaid."""
    unsaid = ("cohort_size_current", "segment_sum")
    return {
        e.location: e.text
        for e in diagnosis.ledger
        if family_of(e.location) not in ("installs", "gate")
        and not (family_of(e.location) == "retention" and parse(e.location).keys["stat"] in unsaid)
    }


@pytest.mark.parametrize(
    ("as_of", "gone", "state", "reason", "unchanged"),
    [
        pytest.param(
            "2026-11-30", "2026-11-29", "passed", "", True,
            id="a-cohort-not-yet-due-is-no-row-for-the-sum-to-lack",
        ),
        pytest.param(
            "2026-12-01", "2026-11-27", "failed", "no row for 2026-11-27 D1 all", False,
            id="a-cohort-that-is-due-is",
        ),
    ],
)  # fmt: skip
def test_a_cohort_that_the_export_leaves_out_fails_the_sum_of_the_segments_only_when_it_is_due(
    as_of, gone, state, reason, unchanged
):
    files = edited(file_set("B"), "header", lambda t: t.replace("2026-12-01", as_of), scratch())
    held = run_diagnosis(ask(files)).diagnosis
    left_out = run_diagnosis(
        ask(edited(files, "retention", without_cohort(gone), scratch()))
    ).diagnosis

    check = next(c for c in left_out.computed.checks if c.name == "parts_sum_to_total")

    assert (check.state, check.reason) == (state, reason)
    assert (read_alone(left_out) == read_alone(held)) is unchanged


def from_cohort(first: str):
    """An edit of the retention file that leaves out the cohorts before `first`."""

    def edit(text: str) -> str:
        rows, out = list(csv.reader(io.StringIO(text))), io.StringIO()
        kept = [rows[0], *(row for row in rows[1:] if row[0] >= first)]
        csv.writer(out, lineterminator="\n").writerows(kept)
        return out.getvalue()

    return edit


def test_a_table_that_starts_inside_the_window_before_the_base_has_no_older_cells_to_count():
    files = edited(six_weeks_files(), "retention", from_cohort("2026-11-12"), scratch())
    diagnosis = run_diagnosis(ask(files)).diagnosis
    retention = texts(diagnosis, "retention")
    shown = {k: v for k, v in retention.items() if parse(k).keys["win"] == "W1"}
    older = {parse(k).keys["stat"] for k in retention if parse(k).keys["win"] == "W0"}
    dau_change = make("movement", metric=DAU, win="W1", seg="all", stat="change_pct")

    assert {c.name: c.state for c in diagnosis.computed.checks}["parts_sum_to_total"] == "passed"
    assert not blockers(diagnosis, "segment_sum_failed")
    assert texts(diagnosis, "movement")[dau_change] == "-7.99"
    assert shown == expected_cells()  # the current against the base is whole
    assert {seg: retention[ret(seg, "cell_state", "W0")] for seg in ("all", IOS, ANDROID)} == (
        dict.fromkeys(("all", IOS, ANDROID), "missing")
    )
    assert not older & {"cohort_size_base", "segment_sum"}  # the window before is not whole


@pytest.mark.parametrize(
    ("as_of", "lag", "ages", "state", "reason"),
    [
        pytest.param(date(2026, 12, 1), 0, (1,), "passed", "", id="every-cell-observable"),
        pytest.param(
            date(2026, 11, 30), 0, (1,), "failed",
            "the D1 cell of cohort 2026-11-29 is not yet observable", id="a-day-not-yet-complete",
        ),
        pytest.param(
            date(2026, 12, 1), 2, (1,), "not_checkable",
            "2 cells; first: the D1 cell of cohort 2026-11-28 is provisional",
            id="within-the-lag",
        ),
        pytest.param(
            date(2026, 11, 30), 2, (1,), "failed",
            "the D1 cell of cohort 2026-11-29 is not yet observable",
            id="a-cell-not-yet-observable-outweighs-a-provisional-one",
        ),
        pytest.param(
            date(2026, 12, 1), 0, (7, 1), "failed",
            "6 cells; first: the D7 cell of cohort 2026-11-24 is not yet observable",
            id="the-first-declared-age-is-the-headline-age",
        ),
    ],
)  # fmt: skip
def test_the_partial_window_of_a_retention_headline_is_the_observability_of_its_cells(
    as_of, lag, ages, state, reason
):
    header, windows, table = world(as_of=as_of)
    header = replace(
        header,
        headline="retention",
        metric=RET,
        retention=replace(header.retention, lag_days=lag, ages=ages),
    )

    assert checked("partial_window", header, windows, table) == (state, reason)


@pytest.mark.parametrize(
    ("as_of", "gone", "state", "reason"),
    [
        pytest.param(
            date(2026, 11, 30), date(2026, 11, 29), "failed",
            "the D1 cell of cohort 2026-11-29 is not yet observable",
            id="a-cohort-not-yet-due-with-no-row-is-a-cell-not-yet-observable",
        ),
        pytest.param(
            date(2026, 12, 1), date(2026, 11, 25), "passed", "",
            id="a-due-cohort-with-no-row-is-for-the-rows-check",
        ),
    ],
)  # fmt: skip
def test_a_retention_headline_reads_a_cohort_with_no_row_as_a_cell_that_is_not_there(
    as_of, gone, state, reason
):
    header, windows, table = world(as_of=as_of)
    header = replace(header, headline="retention", metric=RET)
    held = replace(table, cells=tuple(c for c in table.cells if c.cohort_start != gone))

    assert checked("partial_window", header, windows, held) == (state, reason)


def test_the_partial_window_of_an_additive_headline_does_not_read_the_table():
    header, windows, table = world(as_of=date(2026, 11, 30))
    header = replace(header, headline="breakdown")

    without = next(c for c in run_checks(header, windows, None) if c.name == "partial_window")

    assert checked("partial_window", header, windows, table) == (without.state, without.reason)


# ----------------------------------------------------------------------------- the blockers


def edited_run(role, edit) -> Diagnosis:
    files = edited(file_set("B"), role, edit, scratch())
    return run_diagnosis(ask(files)).diagnosis


def bump_ios_retained(text: str) -> str:
    out, rows = io.StringIO(), list(csv.reader(io.StringIO(text)))
    for row in rows[1:]:
        if row[0] == "2026-11-25" and row[2] == "1" and row[6] == "iOS":
            row[5] = str(int(row[5]) + 1)
    csv.writer(out, lineterminator="\n").writerows(rows)
    return out.getvalue()


def with_data_through(text: str) -> str:
    return text.rstrip("\n") + "\ndata_through: 2026-11-29 14:00\n"


REVERSAL = (
    "platform at D1: the overall rate moves against the rate of every segment:"
    " read the splits as marginal"
)


def blockers(diagnosis: Diagnosis, code: str) -> list[tuple[str, str, str]]:
    return [(b.where, b.text, b.clears) for b in diagnosis.gates.blockers if b.code == code]


@pytest.mark.parametrize(
    ("make_run", "code", "found"),
    [
        pytest.param(
            case, "retention_no_history", [(
                "", "the retention range cannot be judged: fewer than 6 observable windows",
                "earlier cohorts at the declared age",
            )], id="two-weeks-have-no-history",
        ),
        pytest.param(six_weeks, "retention_no_history", [], id="six-weeks-have-history"),
        pytest.param(
            lambda: edited_run("header", with_data_through),
            "retention_no_history",
            [],
            id="a-range-that-a-failed-check-withheld-says-nothing",
        ),
        pytest.param(case, "cells_not_observable", [], id="the-case-has-every-cell"),
        pytest.param(
            lambda: edited_run("header", lambda t: t.replace("2026-12-01", "2026-11-30")),
            "cells_not_observable",
            [("", "3 retention cells are not yet observable or provisional",
              "wait, or `retention.lag_days`")],
            id="the-last-cohort-is-not-yet-observable",
        ),
        pytest.param(
            lambda: edited_run("header", lambda t: t.replace("lag_days: 0", "lag_days: 2")),
            "cells_not_observable",
            [("", "3 retention cells are not yet observable or provisional",
              "wait, or `retention.lag_days`")],
            id="the-last-cohorts-are-within-the-lag",
        ),
        pytest.param(
            case, "reversal",
            [("platform at D1", REVERSAL, "none: a reading rule, the splits are marginal")],
            id="a-retention-split-is-told-by-its-age",
        ),
        pytest.param(case, "segment_sum_failed", [], id="the-case-adds-up"),
        pytest.param(
            lambda: edited_run("retention", bump_ios_retained),
            "segment_sum_failed",
            [("platform", "the rows of platform do not add to the all row", "a corrected export")],
            id="a-platform-that-does-not-add-up",
        ),
    ],
)  # fmt: skip
def test_the_blockers_of_the_retention_table_name_what_is_wrong_and_what_clears_it(
    make_run, code, found
):
    assert blockers(make_run(), code) == found


def test_a_failed_partial_window_names_itself_on_a_contrast_cell_as_on_any_other_entry():
    files = edited(
        six_weeks_files(),
        "header",
        with_data_through,
        scratch(),
    )
    diagnosis = run_diagnosis(ask(files)).diagnosis
    held = "withheld (check failed: partial window)"

    assert f"| ev5 | platform=iOS | D1 | {' | '.join([held] * 6)} |" in tables.contrast_table(
        diagnosis.ledger
    )


# ----------------------------------------------------------------------------- the premise


def test_the_brief_is_read_against_the_retention_change_and_names_one_segment():
    quotes = PremiseQuotes(
        size="fell 8% week over week",
        direction="fell 8% week over week",
        segment="iOS looks worst",
        cause="",
        other_metric="D1 retention also looks down",
        paragraph_of=dict.fromkeys(("size", "direction", "segment", "cause", "other_metric"), 2),
    )

    prepared = prepare(ask(file_set("B")), quotes)
    names = segment_names(prepared.computed)

    assert prepared.computed.premise.other_metric_agrees == (
        "yes: the brief says down; the computed change in D1 retention of installs is negative"
    )
    assert (prepared.computed.premise.segment, len(names) == len(set(names))) == (IOS, True)


# ----------------------------------------------------------------------------- what is printed

RETENTION_HEADS = (
    "| segment | cells | installs base | installs current | retained base | retained current"
    " | base % (Wilson) | current % (Wilson) | change (x100 = pp) | level % | segments add to all |"
)
RETENTION_B = [
    "D1 retention of installs, D1, current against base",
    "",
    RETENTION_HEADS,
    "| " + " | ".join(["---"] * 11) + " |",
    "| all | observable | 6438 | 4411 | 2414 | 1562 | 36.32 to 38.69 | 34.01 to 36.83"
    " | -0.039204 to -0.002390 | 95.0 | n/a |",
    "| platform=Android | observable | 2464 | 2400 | 652 | 640 | 24.52 to 28.50"
    " | 24.69 to 28.74 | -0.026312 to 0.030447 | 97.5 | yes |",
    "| platform=iOS | observable | 3974 | 2011 | 1762 | 922 | 42.58 to 46.11 | 43.37 to 48.35"
    " | -0.015362 to 0.045641 | 97.5 | yes |",
    "",
    f"definition: {DEFINITION}",
    "D7 is in the file and not declared in the header: listed, not compared",
]
INSTALLS_B = [
    "| segment | installs base | installs current | change % | first day below base"
    " | days below base | installs onset |",
    "| --- | --- | --- | --- | --- | --- | --- |",
    "| all | 6438 | 4411 | -31.48 | 2026-11-23 | 7 | n/a |",
    "| platform=Android | 2464 | 2400 | -2.60 | 2026-11-24 | 3 | n/a |",
    "| platform=iOS | 3974 | 2011 | -49.40 | 2026-11-23 | 7 | n/a |",
]
# Of series of daily installs with no change (20,000 draws of the generator's install process).
NULL_RATES = [
    "",
    "In series of daily installs with no change at all (about 520 a day; 20,000 draws of an"
    " install process, seed 7):",
    "- a first day below the base week (above for a rise) exists in 94% and is the first day of"
    " the window in 48%",
    "- all 7 days are below in 4.4% and 6 or more in 14%",
    "- an installs onset exists in 19%",
    "A date alone is no finding: a sentence about it states the change and the days with it.",
]
CONTRAST_HEADS = (
    "| event | scope | age | before % | from % | change (x100 = pp) | interval (x100 = pp)"
    " | level % | days each side |"
)


def test_the_retention_and_contrast_tables_print_the_entries_of_the_ledger():
    diagnosis = case()

    assert tables.retention_tables(diagnosis.ledger, diagnosis.computed) == RETENTION_B
    assert tables.contrast_table(six_weeks().ledger) == [
        CONTRAST_HEADS,
        "| " + " | ".join(["---"] * 9) + " |",
        "| ev4 | platform=Android | D1 | 28.10 | 26.38 | -0.017171 | -0.042337 to 0.007980"
        " | 95.0 | 7 |",
        "| ev5 | platform=iOS | D1 | 42.65 | 45.57 | 0.029156 | 0.005974 to 0.052331 | 95.0 | 7 |",
    ]


SIZES_ONLY = [
    "| segment | installs base | installs current | change % |",
    "| --- | --- | --- | --- |",
    "| all | 6438 | 4411 | -31.48 |",
    "| platform=Android | 2464 | 2400 | -2.60 |",
    "| platform=iOS | 3974 | 2011 | -49.40 |",
]


@pytest.mark.parametrize(
    ("recipe", "lines"),
    [
        pytest.param(
            recipes.LEDGER["weekcohorts"],
            [*SIZES_ONLY, "", "the daily installs of the scope were not read"],
            id="week-cohorts-have-no-timing",
        ),
        pytest.param(
            recipes.LedgerRecipe(remove=(recipes.Where(families=("installs",)),)),
            ["the installs of the scope were not read"],
            id="no-installs",
        ),
    ],
)
def test_installs_without_a_timing_or_without_any_say_that_they_were_not_read(recipe, lines):
    diagnosis = case()
    ledger = recipes.apply(diagnosis.ledger, recipe, windows=diagnosis.computed.windows)

    assert tables.installs_table(ledger) == lines


def total_only_without_the_29th(text: str) -> str:
    """The retention file as the all rows only, without any row of the cohort of the 29th."""
    rows = list(csv.reader(io.StringIO(text)))
    kept = [rows[0][:6]] + [r[:6] for r in rows[1:] if r[6] == "all" and r[0] != "2026-11-29"]
    out = io.StringIO()
    csv.writer(out, lineterminator="\n").writerows(kept)
    return out.getvalue()


def test_a_cohort_that_is_not_yet_due_and_has_no_row_is_not_0_installs():
    # as_of the 30th, the cohort of the 29th has no D1 cell yet and the file leaves it out: nothing
    # is a hole, and the installs of the current window are the six cohorts that the file holds
    files = edited(file_set("B"), "retention", total_only_without_the_29th, scratch())
    files = edited(files, "header", lambda t: t.replace("2026-12-01", "2026-11-30"), scratch())

    diagnosis = run_diagnosis(ask(files)).diagnosis

    assert {c.name: c.state for c in diagnosis.computed.checks}["rows_complete"] == "passed"
    assert texts(diagnosis, "installs") == {}
    assert section(render_markdown(diagnosis), "Installs") == [
        "the installs of the scope were not read"
    ]
    cells = texts(diagnosis, "retention")
    assert cells[ret("all", "cohort_size_base")] == "6438"
    assert ret("all", "cohort_size_current") not in cells  # the six cohorts are not the window


def test_the_report_has_a_retention_section_and_an_installs_section_between_where_and_the_log():
    markdown = render_markdown(case())
    found = headings(markdown)
    where = section(markdown, "Where")

    assert found.index("## Where") < found.index("## Retention") < found.index("## Installs")
    assert found.index("## Installs") < found.index("## What coincides")
    assert section(markdown, "Retention")[: len(RETENTION_B)] == RETENTION_B
    assert section(markdown, "Installs") == [*INSTALLS_B, *NULL_RATES]
    assert any("this run has 12" in line for line in tables.onset_lines(case().ledger))
    assert "D1 retention of installs, D1" in where
    assert (
        "| D1 retention of installs, D1 | current against base | 37.50 | 35.41 | -0.020846 |"
        in section(markdown, "What moved")
    )
    assert (
        "| iOS | 1762 | 922 | 3974 | 2011 | -1963 | -49.40 | 44.34 | 45.85 | 0.015096 | 0.008101"
        " | 61.7 | 45.6 | 1 |"
    ) in where
    assert (
        "rate effect (x100 = pp): 0.009053; mix effect (x100 = pp): -0.029900; reversal: yes;"
        " entry and exit: none; values beyond the top: 0"
    ) in where


def test_the_command_reads_the_retention_file_and_a_retention_headline_needs_no_breakdown(
    capsys: pytest.CaptureFixture[str], tmp_path: Path
):
    files, only = file_set("B"), headline_files()
    runs = {
        "case": [f"--{r}={files[r]}" for r in ("header", "breakdown", "retention", "players")],
        "headline": [f"--{r}={only[r]}" for r in ("header", "retention", "changelog")],
    }

    for name, flags in runs.items():
        status = main(["diagnose", "--no-model", *flags, f"--out={tmp_path / name}"])

        assert (status, capsys.readouterr().out) == (0, "")
        markdown = (tmp_path / name / "diagnosis.md").read_text(encoding="utf-8")
        assert {"## Retention", "## Installs"} <= set(headings(markdown))
        assert "| platform=iOS | 3974 | 2011 | -49.40 | 2026-11-23 | 7 | n/a |" in markdown
