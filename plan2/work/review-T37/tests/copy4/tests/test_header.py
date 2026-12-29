"""The run header: its 21 closed keys, what is refused, what is asked, and the windows it gives.

The case's own header file is the fixture of the reading, and the window tests build their
expected dates by hand, apart from the code. Texts that the case does not hold (a key given twice,
a value outside its set, a line end, an invisible character) are built here from the keys that
every header needs.
"""

from __future__ import annotations

import re
from datetime import date

import pytest

from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.header import (
    HEADER_KEYS,
    Header,
    PlayersSpec,
    RetentionSpec,
    leading_header,
    read_header,
)
from analyst_iv_diagnose.periods import DateRange, Windows, build_windows
from tests.case_data import DAY_PAIR_FLAGS, file_set

SOURCE = "header.md"
KEY_LIST = ", ".join(HEADER_KEYS)
PERIOD_WORDS = (
    "an ISO range such as 2026-11-23..2026-11-29, one ISO date, or an ISO week such as 2026-W48"
)
WEEKLY = "basis: weekly is not week_over_week or day_vs_week_earlier"


def unknown(key: str) -> str:
    return f"{key} is not a header key; the keys are {KEY_LIST}"


def span(first: str, last: str | None = None) -> DateRange:
    return DateRange(first=date.fromisoformat(first), last=date.fromisoformat(last or first))


CURRENT = span("2026-11-23", "2026-11-29")
BASE = span("2026-11-16", "2026-11-22")

# The keys without which a run cannot start, in the order of HEADER_KEYS.
NEEDED = {
    "metric": "Daily active players",
    "definition": "distinct players with a session on a UTC day, per day",
    "current": "2026-11-23..2026-11-29",
    "base": "2026-11-16..2026-11-22",
    "basis": "week_over_week",
    "as_of": "2026-12-01",
    "time_zone": "UTC",
}
RETENTION = {
    "retention.metric": "D1 retention of installs",
    "retention.kind": "on",
    "retention.return_event": "any session",
    "retention.anchor_event": "install",
    "retention.denominator": "all_installs",
    "retention.window_model": "calendar",
}
PLAYERS = {
    "players.active": "a session on the day",
    "players.first_seen": "the date of the first session",
}
EVERY_KEY = {
    "metric": "D1 retention of installs",
    "headline": "retention",
    "definition": "installs that come back on the day after the install, per install day",
    "current": "2026-W48",
    "base": "2026-W47",
    "basis": "week_over_week",
    "aggregation": "as_given",
    "as_of": "2026-12-01",
    "data_through": "2026-11-29T14:00",
    "time_zone": "Europe/Berlin",
    "funnel_steps": "visit > signup > purchase",
    "retention.metric": "D1 retention of installs",
    "retention.kind": "bracket 7-13",
    "retention.return_event": "any session",
    "retention.anchor_event": "install",
    "retention.denominator": "opened",
    "retention.window_model": "24h",
    "retention.lag_days": "2",
    "retention.ages": "7, 1,30",
    "players.active": "a session on the day",
    "players.first_seen": "the date of the first session",
}


def text_of(pairs: dict[str, str | None]) -> str:
    """`key: value` lines in the order given; a value of None leaves its line out."""
    return "".join(f"{key}: {value}\n" for key, value in pairs.items() if value is not None)


def read_pairs(pairs, flags=None):
    return read_header(text_of(pairs), source=SOURCE, flags=flags or {})


def read_case_header(name="A", flags=None):
    path = file_set(name)["header"]
    return read_header(path.read_text(), source=path.name, flags=flags or {})


def test_the_case_header_reads_with_no_question_and_gives_the_three_windows():
    got = read_case_header()
    assert got.questions == ()
    assert got.header == Header(
        metric="Daily active players",
        headline="breakdown",
        definition=(
            "distinct players with at least one session on a UTC calendar day, per day; weekly"
            " figure is the mean of the seven daily values"
        ),
        current=CURRENT,
        base=BASE,
        basis="week_over_week",
        aggregation="mean",
        as_of=date(2026, 12, 1),
        data_through=None,
        time_zone="UTC",
        funnel_steps=(),
        retention=RetentionSpec(
            metric="D1 retention of installs",
            kind="on",
            return_event="any session",
            anchor_event="install",
            denominator="all_installs",
            window_model="calendar",
            lag_days=0,
            ages=(1,),
        ),
        players=PlayersSpec(
            active="at least one session on the UTC calendar day",
            first_seen="the UTC date of the first session",
        ),
        source="header.md",
    )
    assert build_windows(got.header.current, got.header.base, got.header.basis) == Windows(
        current=CURRENT, base=BASE, before=span("2026-11-09", "2026-11-15"), basis="week_over_week"
    )


def test_each_header_line_is_a_parsed_fact_at_its_own_line():
    path = file_set("A")["header"]
    lines = path.read_text().splitlines()
    facts = read_case_header().facts
    assert [(fact.label, fact.text, fact.location) for fact in facts] == [
        (*line.split(": ", 1), f"line {number}") for number, line in enumerate(lines, start=1)
    ]
    assert all(
        (fact.file, fact.trust, fact.value, fact.unit) == (path.name, "parsed", None, None)
        for fact in facts
    )


def test_a_header_may_hold_all_21_keys():
    assert tuple(EVERY_KEY) == HEADER_KEYS and len(HEADER_KEYS) == 21
    got = read_pairs(EVERY_KEY)
    assert got.questions == () and len(got.facts) == 21
    assert got.header == Header(
        metric="D1 retention of installs",
        headline="retention",
        definition="installs that come back on the day after the install, per install day",
        current=CURRENT,
        base=BASE,
        basis="week_over_week",
        aggregation="as_given",
        as_of=date(2026, 12, 1),
        data_through="2026-11-29 14:00",
        time_zone="Europe/Berlin",
        funnel_steps=("visit", "signup", "purchase"),
        retention=RetentionSpec(
            metric="D1 retention of installs",
            kind="bracket 7-13",
            return_event="any session",
            anchor_event="install",
            denominator="opened",
            window_model="24h",
            lag_days=2,
            ages=(7, 1, 30),
        ),
        players=PlayersSpec(
            active="a session on the day", first_seen="the date of the first session"
        ),
        source=SOURCE,
    )


def test_the_keys_a_run_needs_are_enough():
    assert read_pairs(NEEDED).header == Header(
        metric="Daily active players",
        headline="breakdown",
        definition="distinct players with a session on a UTC day, per day",
        current=CURRENT,
        base=BASE,
        basis="week_over_week",
        aggregation=None,
        as_of=date(2026, 12, 1),
        data_through=None,
        time_zone="UTC",
        funnel_steps=(),
        retention=None,
        players=None,
        source=SOURCE,
    )


def test_a_retention_set_without_a_lag_or_ages_takes_the_defaults():
    spec = read_pairs(NEEDED | RETENTION).header.retention
    assert (spec.lag_days, spec.ages) == (0, (1, 7, 30))


@pytest.mark.parametrize(
    ("given", "kept"),
    [
        ("2026-11-29 14:00", "2026-11-29 14:00"),
        ("2026-11-29T14:00:30", "2026-11-29 14:00:30"),
    ],
)
def test_data_through_is_kept_with_a_space(given, kept):
    assert read_pairs(NEEDED | {"data_through": given}).header.data_through == kept


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("metric: x\nowner: y\n", f"line 2: {unknown('owner')}"),
        ("Metric: x\n", f"line 1: {unknown('Metric')}"),
        ("metric_2: x\n", f"line 1: {unknown('metric_2')}"),
        ("retention.age: 1\n", f"line 1: {unknown('retention.age')}"),
        ("players.active.of: x\n", f"line 1: {unknown('players.active.of')}"),
        ("metric: a\nmetric: b\n", "line 2: metric is given twice"),
        ("metric: a\n\n# note\ndefinition: d\nmetric: b\n", "line 5: metric is given twice"),
        ("retention.ages: 1\nretention.ages: 1\n", "line 2: retention.ages is given twice"),
        ("metric:\nmetric: b\n", "line 2: metric is given twice"),
        ("basis: weekly\n", f"line 1: {WEEKLY}"),
        ("metric: x\ncurrent: 2026-W54\n", f"line 2: current: 2026-W54 is not {PERIOD_WORDS}"),
        # the first problem of the file is the one that is named
        ("basis: weekly\nowner: y\n", f"line 1: {WEEKLY}"),
        ("owner: y\nbasis: weekly\n", f"line 1: {unknown('owner')}"),
        ("metric: a\nmetric: b\nowner: y\n", "line 2: metric is given twice"),
        # CR LF is one line end, and so is a lone CR
        ("metric: a\r\ndefinition: b\rowner: c\n", f"line 3: {unknown('owner')}"),
    ],
)
def test_a_refusal_names_the_file_the_line_and_the_words(text, message):
    with pytest.raises(InputError) as error:
        read_header(text, source=SOURCE, flags={})
    assert str(error.value) == f"{SOURCE}: {message}"


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("headline", "funnel"),
        ("headline", "Retention"),
        ("current", "2026-11-23.."),
        ("current", "2026-W54"),
        ("current", "last week"),
        ("base", "2026-11-29..2026-11-23"),
        ("basis", "weekly"),
        ("basis", "Week_over_week"),
        ("aggregation", "avg"),
        ("aggregation", "Sum"),
        ("as_of", "2026-W48"),
        ("as_of", "2026-11-23..2026-11-29"),
        ("as_of", "yesterday"),
        ("as_of", "2026-12-01 10:00"),
        ("data_through", "2026-11-29"),
        ("data_through", "2026-11-29 14:00Z"),
        ("funnel_steps", "visit > > buy"),
        ("funnel_steps", "visit >"),
        ("retention.kind", "daily"),
        ("retention.kind", "bracket 7"),
        ("retention.kind", "bracket 13-7"),
        ("retention.kind", "bracket a-b"),
        ("retention.kind", "On"),
        ("retention.kind", "on_or_before"),
        ("retention.denominator", "installs"),
        ("retention.window_model", "rolling"),
        ("retention.lag_days", "-1"),
        ("retention.lag_days", "1.5"),
        ("retention.lag_days", "two"),
        ("retention.lag_days", "10000"),
        ("retention.lag_days", "\uff11"),
        ("retention.ages", "1,,7"),
        ("retention.ages", "1,1"),
        ("retention.ages", "1;7"),
        ("retention.ages", "1,-7"),
        ("retention.ages", "10000"),
    ],
)
def test_a_value_outside_its_set_is_refused(key, value):
    with pytest.raises(InputError) as error:
        read_header(f"metric: x\n{key}: {value}\n", source=SOURCE, flags={})
    assert str(error.value).startswith(f"{SOURCE}: line 2: {key}: {value} is not ")


def test_a_header_with_nothing_in_it_asks_for_each_needed_key_in_order_in_one_form():
    got = read_header("", source=SOURCE, flags={})
    assert got.header is None and got.facts == ()
    assert [(q.kind, q.path) for q in got.questions] == [
        ("missing", f"header.{key}") for key in NEEDED
    ]
    form = re.compile(r"the header has no (?P<key>\S+); give .+ \(.+\)(?P<flag>, or pass --\S+)?")
    for question in got.questions:
        found = form.fullmatch(question.text)
        key = question.path.removeprefix("header.")
        assert found and found["key"] == key
        assert found["flag"] == (f", or pass --{key}" if key in ("current", "base") else None)


@pytest.mark.parametrize(
    ("extra", "asked"),
    [
        ({"retention.metric": "D1"}, list(RETENTION)[1:]),
        ({"retention.lag_days": "2"}, list(RETENTION)),
        ({"retention.ages": "1,7"}, list(RETENTION)),
        ({"players.active": "a session"}, ["players.first_seen"]),
        ({"players.first_seen": "the first session"}, ["players.active"]),
        ({"headline": "retention"}, list(RETENTION)),
    ],
)
def test_a_set_that_is_begun_is_asked_for_in_full(extra, asked):
    got = read_pairs(NEEDED | extra)
    assert got.header is None
    assert [(q.kind, q.path) for q in got.questions] == [("missing", f"header.{k}") for k in asked]


def test_a_retention_headline_names_the_same_metric_twice():
    same = NEEDED | RETENTION | {"headline": "retention", "metric": RETENTION["retention.metric"]}
    assert read_pairs(same).header.headline == "retention"
    differ = read_pairs(NEEDED | RETENTION | {"headline": "retention"})
    assert differ.header is None
    (question,) = differ.questions
    assert (question.kind, question.path) == ("ambiguous", "header.metric")
    assert NEEDED["metric"] in question.text and RETENTION["retention.metric"] in question.text


def test_a_key_with_no_value_is_a_missing_key_and_no_fact():
    got = read_pairs(NEEDED | {"metric": ""})
    assert [(q.kind, q.path) for q in got.questions] == [("missing", "header.metric")]
    assert [fact.label for fact in got.facts] == list(NEEDED)[1:]


def test_lines_that_are_not_key_value_lines_are_skipped_where_they_stand():
    lines = [f"{key}: {value}" for key, value in NEEDED.items()]
    text = "\n".join(
        [
            "# Run header",
            "",
            lines[0],
            "Some prose, with: a colon",
            " owner: indented",
            "owner : x",
            "10:30 stand-up",
        ]
        + lines[1:]
    )
    got = read_header(text, source=SOURCE, flags={})
    assert got.questions == () and got.header is not None
    assert [fact.location for fact in got.facts] == ["line 3"] + [f"line {n}" for n in range(8, 14)]


@pytest.mark.parametrize(
    ("key", "word"),
    [("headline", "breakdown"), ("aggregation", "sum"), ("retention.denominator", "first_event")],
)
def test_a_word_of_a_closed_set_is_accepted(key, word):
    got = read_pairs(NEEDED | RETENTION | {key: word})
    assert got.questions == () and got.header is not None


@pytest.mark.parametrize("kind", ["on", "on_or_after", "bracket 7-13", "bracket 7-7"])
def test_a_retention_kind_is_kept_as_written(kind):
    got = read_pairs(NEEDED | RETENTION | {"retention.kind": kind})
    assert got.header.retention.kind == kind


def test_a_value_is_cleaned_like_any_other_text():
    got = read_pairs(NEEDED | {"metric": "Daily\u200b active\u00a0players "})
    assert got.header.metric == "Daily active players" == got.facts[0].text


def test_a_flag_that_says_what_the_header_says_is_no_question():
    got = read_pairs(NEEDED, flags={"current": "2026-W48", "base": "2026-W47"})
    assert got.questions == ()
    assert (got.header.current, got.header.base) == (CURRENT, BASE)


@pytest.mark.parametrize(
    ("key", "flag", "flag_range"),
    [
        ("current", "2026-W49", "2026-11-30..2026-12-06"),
        ("base", "2026-11-15..2026-11-21", "2026-11-15..2026-11-21"),
    ],
)
def test_a_flag_that_differs_from_the_header_is_one_ambiguous_question(key, flag, flag_range):
    got = read_pairs(NEEDED, flags={key: flag})
    assert got.header is None
    (question,) = got.questions
    assert (question.kind, question.path) == ("ambiguous", f"--{key}")
    assert NEEDED[key] in question.text and flag_range in question.text


@pytest.mark.parametrize(
    ("flags", "asked"),
    [({"current": "2026-W48"}, "base"), ({"base": "2026-W47"}, "current")],
)
def test_a_flag_answers_for_its_own_window_only(flags, asked):
    got = read_pairs(NEEDED | {"current": None, "base": None}, flags=flags)
    assert [(q.kind, q.path) for q in got.questions] == [("missing", f"header.{asked}")]


def test_a_flag_outside_the_grammar_is_refused_by_its_name():
    with pytest.raises(InputError) as error:
        read_pairs(NEEDED, flags={"current": "2026-W54"})
    assert str(error.value) == f"--current: 2026-W54 is not {PERIOD_WORDS}"


def test_the_day_pair_takes_its_two_days_from_the_flags():
    got = read_case_header("day_pair", flags=DAY_PAIR_FLAGS)
    assert got.questions == ()
    header = got.header
    assert build_windows(header.current, header.base, header.basis) == Windows(
        current=span("2026-11-29"),
        base=span("2026-11-22"),
        before=span("2026-11-15"),
        basis="day_vs_week_earlier",
    )


@pytest.mark.parametrize(
    ("brief", "header", "rest"),
    [
        (
            "metric: A\r\ncurrent: 2026-W48\nPlain prose.\nbase: 2026-W47\n",
            "metric: A\r\ncurrent: 2026-W48\n",
            "Plain prose.\nbase: 2026-W47\n",
        ),
        ("metric: A\rbase: 2026-W47\rProse", "metric: A\rbase: 2026-W47\r", "Prose"),
        ("metric: A\ncurrent: 2026-W48", "metric: A\ncurrent: 2026-W48", ""),
        ("metric: A\n\nmetric: B\n", "metric: A\n", "\nmetric: B\n"),
        ("# Title\nmetric: A\n", "", "# Title\nmetric: A\n"),
        ("\nmetric: A\n", "", "\nmetric: A\n"),
        ("Summary: the week fell.\nmore", "Summary: the week fell.\n", "more"),
        ("", "", ""),
    ],
)
def test_the_leading_key_value_lines_of_a_brief_are_its_header(brief, header, rest):
    assert leading_header(brief) == (header, rest)
