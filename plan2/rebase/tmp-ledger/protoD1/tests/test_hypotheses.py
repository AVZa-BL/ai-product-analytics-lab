"""The cause table, the words that type a hypothesis and the fit of a prediction, so far as the
entries of the ledger can read it.

The table and the lists are typed again here, by hand, so that a word changed in the code is seen.
A fit is read from entries written in the test, with the case's own shares of the change and of the
base for platform, so that every figure is one that the case prints. Nothing needs a network, a
key or a model.
"""

from fractions import Fraction
from types import SimpleNamespace

import pytest
from analyst_iv_diagnose.ledger import Ledger

from analyst_iv_diagnose.computed_table import number_fact, words_fact
from analyst_iv_diagnose.hypotheses import (
    CAUSE_KINDS,
    CAUSE_TABLE,
    FIT_STATES,
    INSTRUMENTATION_WORDS,
    PAUSE_WORDS,
    PREDICTS,
    PRODUCT_CHECKS,
    UNREAD_PHRASES,
    Fit,
    admits_instrumentation,
    cause_kind_of,
    fit,
)
from analyst_iv_diagnose.locations import make

METRIC = "Daily active players"
KINDS = (
    "release_content",
    "acquisition",
    "campaign",
    "holiday",
    "instrumentation",
    "other_external",
)
SHARE = "the scope's share was not read"
RETENTION = "retention was not read"
NEW_PLAYERS = "new players were not read"
PHRASES = (
    SHARE,
    RETENTION,
    "the retention contrast has too few comparable cohort days",
    "the retention contrast does not exclude zero",
    "the scope is not a segment column of the retention table",
    NEW_PLAYERS,
    "installs changed by less than the move floor",
)
FORMS = (
    "SDK",
    "SDKs",
    "tracking change",
    "tracking changes",
    "logging",
    "bug",
    "bugs",
    "bot",
    "bots",
    "telemetry",
    "definition change",
    "definition changes",
)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        pytest.param(CAUSE_KINDS, KINDS, id="cause-kinds"),
        pytest.param(tuple(CAUSE_TABLE), KINDS, id="the-rows-of-the-cause-table"),
        pytest.param(
            PREDICTS,
            (
                "segment_holds_movement",
                "rate_moves_with_movement",
                "new_players_move_with_movement",
                "none",
            ),
            id="predictions",
        ),
        pytest.param(
            FIT_STATES,
            ("fits", "same sign, size not read", "does_not_fit", "cannot_say"),
            id="fit-states",
        ),
        pytest.param(
            PRODUCT_CHECKS,
            ("rollback", "pause", "holdout", "ramp", "experiment"),
            id="product-checks",
        ),
        pytest.param(UNREAD_PHRASES, PHRASES, id="unread-phrases"),
        pytest.param(
            PAUSE_WORDS,
            ("pause", "paused", "stop", "stopped", "halt", "halted", "suspend", "suspended"),
            id="pause-words",
        ),
        pytest.param(INSTRUMENTATION_WORDS, FORMS, id="instrumentation-words"),
    ],
)
def test_the_closed_lists_hold_their_words_in_their_order(value, expected):
    assert value == expected


def checks(*kinds):
    return {kind: kinds for kind in ("rollback", "holdout", "ramp", "experiment")}


@pytest.mark.parametrize(
    (
        "kind",
        "event_kinds",
        "predicts",
        "split_by",
        "read_sources",
        "audit_sources",
        "by_age",
        "tests",
    ),
    [
        pytest.param(
            "release_content",
            ("release", "experiment_ramp"),
            ("segment_holds_movement", "rate_moves_with_movement", "none"),
            True,
            ("release_notes", "sdk_changelog"),
            (),
            True,
            {**checks("release", "experiment_ramp"), "pause": ("release",)},
            id="release_content",
        ),
        pytest.param(
            "acquisition",
            (),
            ("new_players_move_with_movement", "segment_holds_movement", "none"),
            True,
            ("acquisition_calendar", "marketing_calendar", "store_listing_history"),
            (),
            True,
            {},
            id="acquisition",
        ),
        pytest.param(
            "campaign",
            ("campaign",),
            ("segment_holds_movement", "new_players_move_with_movement", "none"),
            True,
            ("marketing_calendar",),
            (),
            True,
            {"pause": ("campaign",)},
            id="campaign",
        ),
        pytest.param(
            "holiday",
            ("holiday",),
            ("segment_holds_movement", "none"),
            False,
            ("holiday_calendar",),
            (),
            True,
            {},
            id="holiday",
        ),
        pytest.param(
            "instrumentation",
            ("tracking_change", "definition_change"),
            ("none",),
            False,
            ("tracking_plan", "sdk_changelog"),
            ("sdk_changelog", "server_logs", "tracking_plan"),
            False,
            {},
            id="instrumentation",
        ),
        pytest.param(
            "other_external",
            ("incident",),
            ("segment_holds_movement", "none"),
            True,
            ("incident_log", "experiment_readout"),
            (),
            True,
            {},
            id="other_external",
        ),
    ],
)
def test_each_cause_kind_declares_and_tests_what_the_table_says(
    kind, event_kinds, predicts, split_by, read_sources, audit_sources, by_age, tests
):
    row = CAUSE_TABLE[kind]

    assert row.kind == kind
    assert row.event_kinds == event_kinds
    assert row.predicts == predicts
    assert row.split_by is split_by
    assert row.read_sources == read_sources
    assert row.audit_sources == audit_sources
    assert row.break_location_by_age is by_age
    assert dict(row.product_checks) == tests


def event(kind, text=""):
    """What `cause_kind_of` and `admits_instrumentation` read of a row of the change log."""
    return SimpleNamespace(kind=kind, text=text)


@pytest.mark.parametrize(
    ("kind", "text", "cause_kind"),
    [
        pytest.param(
            "experiment_ramp", "ramp to 50%", "release_content", id="a-ramp-is-a-release-content"
        ),
        pytest.param(
            "incident", "SDK crash on launch", "other_external", id="the-text-never-moves-the-kind"
        ),
    ],
)
def test_an_event_has_the_one_cause_kind_of_its_kind(kind, text, cause_kind):
    assert cause_kind_of(event(kind, text)) == cause_kind


@pytest.mark.parametrize(
    ("text", "admitted"),
    [
        pytest.param("sdk update", True, id="a-word-in-lower-case"),
        pytest.param("Bot traffic filter", True, id="a-word-with-a-capital-letter"),
        pytest.param("tracking  \n change", True, id="any-white-space-between-the-words"),
        pytest.param("a new robot enemy", False, id="a-listed-word-ends-a-longer-one"),
        pytest.param("a bottleneck at login", False, id="a-listed-word-begins-a-longer-one"),
        pytest.param("tracking", False, id="half-of-a-phrase"),
    ],
)
def test_an_event_admits_instrumentation_when_its_text_holds_a_word_of_the_class(text, admitted):
    assert admits_instrumentation(event("release", text)) is admitted


def pct(dim, seg, stat, percent, *, win="W1", age=None):
    """A fact of the split of the headline, written as the ledger writes a share: in percent."""
    keys = {"metric": METRIC, "win": win, "dim": dim, "seg": seg, "stat": stat}
    if age is not None:  # the split of a retention rate at an age has the metric of its own
        keys |= {"metric": "D1 retention of installs", "age": age}
    return number_fact(make("split", **keys), "pct1", Fraction(percent) / 100)


def where(scope, stat):
    dim = "(crossed)" if ";" in scope else scope.split("=")[0]
    return make("split", metric=METRIC, win="W1", dim=dim, seg=scope, stat=stat)


def ledger_of(ios=("107.5", "71.2"), extra=()):
    """The case's shares of the net change and of the base for platform, in percent, as the
    pipeline leaves them: Android's share is under the share floor and withheld, and the crossed
    cell of iOS and the US has a share and no share of the base. The iOS pair is the one given."""
    facts = []
    for seg, share, base in (("platform=iOS", *ios), ("platform=Android", "-7.5", "28.8")):
        facts += [
            pct("platform", seg, "share_of_change", share),
            pct("platform", seg, "share_base", base),
        ]
    facts.append(pct("(crossed)", "platform=iOS;country=US", "share_of_change", "63.6"))
    ledger = Ledger().extended([*facts, *extra])
    under_the_floor = where("platform=Android", "share_of_change")
    return ledger.withhold(e.id for e in ledger if e.location == under_the_floor)


BOTH = ("share_of_change", "share_base")
SAME_SIGN = "same sign, size not read"


def confined(scope):
    return f"predicted by any cause confined to {scope}"


@pytest.mark.parametrize(
    ("scope", "ios", "state", "unread", "read", "detail"),
    [
        pytest.param(
            "platform=iOS",
            ("107.5", "71.2"),
            SAME_SIGN,
            None,
            BOTH,
            confined("platform=iOS"),
            id="ios-holds-107-percent-of-the-change-against-71-of-the-base",
        ),
        pytest.param(
            "platform=Android",
            ("107.5", "71.2"),
            "cannot_say",
            SHARE,
            (),
            SHARE,
            id="android-share-is-withheld-so-nothing-is-read",
        ),
        pytest.param(
            "platform=iOS;country=US",
            ("107.5", "71.2"),
            "cannot_say",
            SHARE,
            ("share_of_change",),
            SHARE,
            id="a-crossed-cell-has-no-share-of-the-base",
        ),
        pytest.param(
            "platform=iOS",
            ("71.3", "71.2"),
            SAME_SIGN,
            None,
            BOTH,
            confined("platform=iOS"),
            id="just-above-the-base-share",
        ),
        pytest.param(
            "platform=iOS",
            ("71.2", "71.2"),
            "cannot_say",
            SHARE,
            BOTH,
            SHARE,
            id="equal-to-the-base-share-is-not-above-it",
        ),
        pytest.param(
            "platform=iOS",
            ("-10.0", "71.2"),
            "does_not_fit",
            None,
            BOTH,
            "platform=iOS moved against the net change: -10.0% of it",
            id="exactly-minus-the-share-floor-does-not-fit",
        ),
        pytest.param(
            "platform=iOS",
            ("-9.9", "71.2"),
            "cannot_say",
            SHARE,
            BOTH,
            SHARE,
            id="above-minus-the-share-floor-is-not-read",
        ),
    ],
)
def test_a_segment_holds_the_movement_when_its_share_of_the_change_is_above_its_share_of_the_base(
    scope, ios, state, unread, read, detail
):
    ledger = ledger_of(ios)
    ids = {entry.location: entry.id for entry in ledger}

    result = fit(
        ledger, "segment_holds_movement", scope=scope, event=None, headline_kind="additive"
    )

    assert result == Fit(
        predicts="segment_holds_movement",
        state=state,
        unread=unread,
        reads=tuple(ids[where(scope, stat)] for stat in read),
        scope=scope,
        detail=detail,
    )


@pytest.mark.parametrize(
    "other",
    [
        pytest.param(
            pct("platform", "platform=iOS", "share_of_change", "-50.0", win="W0"), id="base-window"
        ),
        pytest.param(
            pct("platform", "platform=iOS", "share_base", "120.0", age="1"), id="retention-age"
        ),
        pytest.param(
            words_fact(make("check", name="partial_window", stat="state"), "passed"),
            id="an-entry-of-another-family",
        ),
    ],
)
def test_only_the_split_of_the_headline_in_the_current_window_is_read(other):
    ask = {"scope": "platform=iOS", "event": None, "headline_kind": "additive"}

    read = fit(ledger_of(extra=(other,)), "segment_holds_movement", **ask)

    assert read == fit(ledger_of(), "segment_holds_movement", **ask)
    assert read.state == SAME_SIGN


def test_a_crossed_cell_that_moved_against_the_net_change_does_not_fit_without_a_base_share():
    scope = "platform=Android;country=ROW"
    ledger = ledger_of(extra=(pct("(crossed)", scope, "share_of_change", "-20.0"),))
    share = next(entry.id for entry in ledger if entry.location == where(scope, "share_of_change"))

    result = fit(
        ledger, "segment_holds_movement", scope=scope, event=None, headline_kind="additive"
    )

    assert result == Fit(
        predicts="segment_holds_movement",
        state="does_not_fit",
        unread=None,
        reads=(share,),
        scope=scope,
        detail=f"{scope} moved against the net change: -20.0% of it",
    )


@pytest.mark.parametrize(
    ("predicts", "event_id", "headline_kind", "unread"),
    [
        pytest.param("segment_holds_movement", "ev5", "additive", SHARE, id="event-share"),
        pytest.param("rate_moves_with_movement", "ev5", "additive", RETENTION, id="event-rate"),
        pytest.param(
            "new_players_move_with_movement",
            None,
            "additive",
            NEW_PLAYERS,
            id="segment-new-players",
        ),
        pytest.param("rate_moves_with_movement", "ev5", "ratio", SHARE, id="ratio-no-relation"),
        pytest.param(
            "new_players_move_with_movement", "ev5", "funnel", SHARE, id="funnel-no-relation"
        ),
        pytest.param(
            "rate_moves_with_movement", "ev5", "retention", SHARE, id="retention-no-relation"
        ),
    ],
)
def test_what_the_entries_cannot_read_is_cannot_say_with_the_phrase_of_what_was_not_read(
    predicts, event_id, headline_kind, unread
):
    result = fit(
        ledger_of(), predicts, scope="platform=iOS", event=event_id, headline_kind=headline_kind
    )

    assert result == Fit(
        predicts=predicts,
        state="cannot_say",
        unread=unread,
        reads=(),
        scope="platform=iOS",
        detail=unread,
    )


def test_none_is_cannot_say_with_no_phrase_even_for_a_headline_with_no_relation():
    result = fit(ledger_of(), "none", scope="platform=iOS", event="ev5", headline_kind="ratio")

    assert result == Fit(
        predicts="none",
        state="cannot_say",
        unread=None,
        reads=(),
        scope="platform=iOS",
        detail="",
    )
