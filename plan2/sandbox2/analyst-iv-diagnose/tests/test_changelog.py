"""The change log reader: what a row becomes, and what it refuses.

The case's own log is the fixture of the reading. Every refusal is a small file written here, so
that each expected message is typed by hand, apart from the code.
"""

import csv
import io
from datetime import date

import pytest

from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.ledger import one_line
from analyst_iv_diagnose.readers.changelog import Event, Scope, event_name, read_changelog
from analyst_iv_diagnose.readers.table import read_table
from tests.case_data import file_set

NAME = "changelog.csv"
HEAD = "start,end,kind,scope,rollout_share,text\n"
KINDS = "release, campaign, incident, holiday, experiment_ramp, definition_change, tracking_change"
BAD_SCOPE = "is not all or dimension=value pairs joined by ;"
BAD_DATE = "is not an ISO date (2026-11-23)"
BAR = "holds ' | ', which separates the parts of an event"


def read(text: str) -> tuple[Event, ...]:
    return read_changelog(read_table(NAME, text.encode()))


def log_row(scope: str, text: str) -> str:
    """A log of one event with these scope and text cells, quoted as a CSV writer quotes them."""
    out = io.StringIO()
    csv.writer(out, lineterminator="\n").writerow(["2026-11-02", "", "release", scope, "", text])
    return HEAD + out.getvalue()


def refusal(text: str) -> InputError:
    with pytest.raises(InputError) as caught:
        read(text)
    return caught.value


def test_the_case_log_is_read_in_file_order():
    table = read_table(NAME, file_set("A")["changelog"].read_bytes())
    read_back = [
        (
            e.id,
            e.start,
            e.end,
            e.end_given,
            e.kind,
            e.scope.pairs,
            e.rollout_share,
            e.text,
            e.name,
        )
        for e in read_changelog(table)
    ]
    assert read_back == [
        (
            "ev1",
            date(2026, 9, 17),
            date(2026, 9, 17),
            False,
            "release",
            (("platform", "Android"),),
            None,
            "Android 3.1: new character skins",
            "Android 3.1",
        ),
        (
            "ev2",
            date(2026, 10, 8),
            date(2026, 10, 8),
            False,
            "release",
            (("platform", "iOS"),),
            None,
            "iOS 3.2: performance fixes",
            "iOS 3.2",
        ),
        (
            "ev3",
            date(2026, 10, 22),
            date(2026, 11, 2),
            True,
            "campaign",
            (),
            None,
            "Halloween event",
            "Halloween event",
        ),
        (
            "ev4",
            date(2026, 11, 17),
            date(2026, 11, 17),
            False,
            "release",
            (("platform", "Android"),),
            None,
            "Android 3.5: seasonal event and store listing refresh",
            "Android 3.5",
        ),
        (
            "ev5",
            date(2026, 11, 19),
            date(2026, 11, 19),
            False,
            "release",
            (("platform", "iOS"),),
            None,
            "iOS 3.4: new tutorial and SDK update",
            "iOS 3.4",
        ),
        (
            "ev6",
            date(2026, 11, 26),
            date(2026, 11, 26),
            False,
            "holiday",
            (),
            None,
            "US Thanksgiving",
            "US Thanksgiving",
        ),
    ]


def test_the_optional_columns_may_be_missing_and_the_columns_may_come_in_any_order():
    (event,) = read(
        "text,scope,kind,start\n"
        "Beta : wave 1: iOS first,platform=iOS;country=US,experiment_ramp,2026-11-02\n"
    )
    assert (event.end, event.end_given, event.rollout_share) == (date(2026, 11, 2), False, None)
    assert event.scope.pairs == (("platform", "iOS"), ("country", "US"))
    assert event.text == "Beta : wave 1: iOS first"
    assert event.name == "Beta"  # up to the first colon, trimmed


def test_a_rollout_share_is_kept_as_written_and_an_end_is_kept_when_given():
    events = read(
        HEAD + "2026-11-02,2026-11-09,release,all,about a quarter,Wave\n"
        "2026-11-10,,campaign,all,,Burst\n"
        "2026-11-11,2026-11-11,holiday,all,,One day\n"  # an end on the start day is allowed
    )
    assert [(e.end, e.end_given, e.rollout_share) for e in events] == [
        (date(2026, 11, 9), True, "about a quarter"),
        (date(2026, 11, 10), False, None),
        (date(2026, 11, 11), True, None),
    ]


def test_every_event_kind_of_the_closed_list_is_read():
    rows = "".join(f"2026-11-02,,{kind},all,,Name\n" for kind in KINDS.split(", "))
    assert [e.kind for e in read(HEAD + rows)] == KINDS.split(", ")


@pytest.mark.parametrize(
    ("text", "name"),
    [
        ("Maintenance 02:00-04:00 UTC: DB migration", "Maintenance 02"),
        ("Hotfix v3:beta rollout", "Hotfix v3"),
    ],
)
def test_the_name_of_an_event_ends_at_its_first_colon_though_no_space_follows(text, name):
    (event,) = read(log_row("all", text))
    assert event.name == event_name(text) == name


@pytest.mark.parametrize(
    ("scope", "text", "read_scope", "read_text", "name"),
    [
        pytest.param(
            "platform=iOS",
            "Stage 4\nhotfix: canary group",
            (("platform", "iOS"),),
            "Stage 4 hotfix: canary group",
            "Stage 4 hotfix",
            id="a-line-break",
        ),
        pytest.param(
            "platform=Smart\nTV",
            "Stage 4\u2028hotfix:\t canary   group",
            (("platform", "Smart TV"),),
            "Stage 4 hotfix: canary group",
            "Stage 4 hotfix",
            id="a-line-separator-a-tab-and-runs-of-spaces",
        ),
    ],
)
def test_a_scope_and_a_text_are_read_with_each_run_of_white_space_as_one_space(
    scope, text, read_scope, read_text, name
):
    (event,) = read(log_row(scope, text))
    assert (event.scope.pairs, event.text, event.name) == (read_scope, read_text, name)
    assert one_line(event.text) == event.text  # what the model is shown is what the verifiers hold


@pytest.mark.parametrize(
    ("scope", "text"),
    [
        (Scope(pairs=()), "all"),
        (Scope(pairs=(("platform", "iOS"),)), "platform=iOS"),
        (Scope(pairs=(("platform", "iOS"), ("country", "US"))), "platform=iOS;country=US"),
    ],
)
def test_a_scope_reads_back_as_the_log_wrote_it(scope, text):
    assert scope.text() == text
    (event,) = read(HEAD + f"2026-11-02,,release,{text},,Name\n")
    assert event.scope == scope


@pytest.mark.parametrize(
    ("one", "other", "meet"),
    [
        ("all", "platform=iOS", True),
        ("platform=iOS", "platform=iOS", True),
        ("platform=iOS", "platform=Android", False),  # two values of one dimension
        ("platform=iOS", "country=US", True),  # another dimension is free
        ("platform=iOS;country=US", "platform=iOS", True),
        ("platform=iOS;country=US", "platform=Android", False),
        ("platform=iOS;country=US", "country=ROW;platform=iOS", False),
        ("platform=iOS;country=US", "country=US", True),
    ],
)
def test_two_scopes_intersect_unless_they_hold_different_values_of_one_dimension(one, other, meet):
    events = read(
        HEAD + f"2026-11-02,,release,{one},,One\n" + f"2026-11-02,,release,{other},,Other\n"
    )
    assert events[0].scope.intersects(events[1].scope) is meet
    assert events[1].scope.intersects(events[0].scope) is meet


@pytest.mark.parametrize(
    ("text", "message"),
    [
        pytest.param(
            "end,kind,scope,text\n,release,all,Name\n",
            f"{NAME}: has no column named start",
            id="no-start",
        ),
        pytest.param(
            "start,scope,text\n2026-11-02,all,Name\n",
            f"{NAME}: has no column named kind",
            id="no-kind",
        ),
        pytest.param(
            "start,kind,text\n2026-11-02,release,Name\n",
            f"{NAME}: has no column named scope",
            id="no-scope",
        ),
        pytest.param(
            "start,kind,scope\n2026-11-02,release,all\n",
            f"{NAME}: has no column named text",
            id="no-text",
        ),
        pytest.param(
            HEAD.rstrip() + ",owner\n2026-11-02,,release,all,,Name,Ann\n",
            f"{NAME}: owner is not one of start, end, kind, scope, rollout_share, text",
            id="a-column-that-is-not-read",
        ),
        pytest.param(
            HEAD + "2026-11-02,,rollout,all,,Name\n",
            f"{NAME}: row 2, column kind: rollout is not one of the event kinds {KINDS}",
            id="unknown-kind",
        ),
        pytest.param(
            HEAD + "2026-11-02,,release,,,Name\n",
            f"{NAME}: row 2, column scope: (empty) {BAD_SCOPE}",
            id="empty-scope",
        ),
        pytest.param(
            HEAD + "2026-11-02,,release,iOS,,Name\n",
            f"{NAME}: row 2, column scope: iOS {BAD_SCOPE}",
            id="scope-with-no-equals",
        ),
        pytest.param(
            HEAD + "2026-11-02,,release,platform=,,Name\n",
            f"{NAME}: row 2, column scope: platform= {BAD_SCOPE}",
            id="scope-with-no-value",
        ),
        pytest.param(
            HEAD + "2026-11-02,,release,=iOS,,Name\n",
            f"{NAME}: row 2, column scope: =iOS {BAD_SCOPE}",
            id="scope-with-no-dimension",
        ),
        pytest.param(
            HEAD + "2026-11-02,,release,platform=iOS;,,Name\n",
            f"{NAME}: row 2, column scope: platform=iOS; {BAD_SCOPE}",
            id="scope-with-an-empty-pair",
        ),
        pytest.param(
            HEAD + "2026-11-02,,release,all;platform=iOS,,Name\n",
            f"{NAME}: row 2, column scope: all;platform=iOS {BAD_SCOPE}",
            id="all-beside-a-pair",
        ),
        pytest.param(
            HEAD + "2026-11-02,,release,platform=iOS;platform=Android,,Name\n",
            f"{NAME}: row 2, column scope: platform=iOS;platform=Android {BAD_SCOPE}",
            id="two-values-of-one-dimension",
        ),
        pytest.param(
            HEAD + "23/11/2026,,release,all,,Name\n",
            f"{NAME}: row 2, column start: 23/11/2026 {BAD_DATE}",
            id="start-not-iso",
        ),
        pytest.param(
            HEAD + ",,release,all,,Name\n",
            f"{NAME}: row 2, column start: (empty) {BAD_DATE}",
            id="start-empty",
        ),
        pytest.param(
            HEAD + "2026-11-02,2026-W45,release,all,,Name\n",
            f"{NAME}: row 2, column end: 2026-W45 {BAD_DATE}",
            id="end-not-iso",
        ),
        pytest.param(
            HEAD + "2026-11-02,2026-11-01,release,all,,Name\n",
            f"{NAME}: row 2, column end: 2026-11-01 ends before it starts",
            id="end-before-start",
        ),
        pytest.param(
            HEAD + "2026-11-02,,release,all,,\n",
            f"{NAME}: row 2, column text: (empty) has no name;"
            " write the event's name, or <name>: <description>",
            id="empty-text",
        ),
        pytest.param(
            HEAD + "2026-11-02,,release,all,,: only a description\n",
            f"{NAME}: row 2, column text: : only a description has no name;"
            " write the event's name, or <name>: <description>",
            id="no-name-before-the-colon",
        ),
        pytest.param(
            HEAD + "2026-11-02,,release,all,,iOS 3.4: new tutorial | SDK update\n",
            f"{NAME}: row 2, column text: iOS 3.4: new tutorial | SDK update {BAR}",
            id="a-bar-in-the-text",
        ),
        pytest.param(
            HEAD + '2026-11-02,,release,all,,"Name\n| more"\n',
            f"{NAME}: row 2, column text: Name\n| more {BAR}",
            id="a-bar-after-a-line-break",
        ),
        pytest.param(
            HEAD + "2026-11-02,,release,platform=iOS | wk2,,Name\n",
            f"{NAME}: row 2, column scope: platform=iOS | wk2 {BAR}",
            id="a-bar-in-the-scope",
        ),
        pytest.param(
            HEAD + "2026-11-02,,release,platform=iOS |,,Name\n",
            f"{NAME}: row 2, column scope: platform=iOS | {BAR}",
            id="a-bar-at-the-end-of-the-scope",
        ),
    ],
)
def test_what_a_log_cannot_say_is_refused_with_the_phrase_that_names_it(text, message):
    assert str(refusal(text)) == message


def test_several_unreadable_cells_are_counted_and_the_first_twenty_are_kept():
    rows = "".join(f"2026-11-02,,rollout,all,,Name {n}\n" for n in range(25))
    error = refusal(HEAD + rows)
    first = f"{NAME}: row 2, column kind: rollout is not one of the event kinds {KINDS}"
    assert str(error) == f"{NAME}: 25 cell(s) cannot be read; first: {first}"
    assert len(error.problems) == 20
    assert error.problems[0] == first
    assert error.problems[-1].startswith(f"{NAME}: row 21, column kind:")


def test_thirty_events_are_read_and_a_thirty_first_is_refused():
    rows = "".join(f"2026-11-02,,release,all,,Name {n}\n" for n in range(1, 31))
    events = read(HEAD + rows)
    assert [e.id for e in events] == [f"ev{n}" for n in range(1, 31)]
    assert str(refusal(HEAD + rows + "2026-11-03,,release,all,,One more\n")) == (
        f"{NAME}: 31 events; the limit is 30; pass the part that is about the test"
    )
