"""The gate of every logged event: its seven conditions, its state, its rivals and fits, the three
entries it writes, the lines the report prints for it and the notice beside a free-text action.

The case is file set A, the files with a change log and no retention table and no players file, so
whatever needs those reads as not read. The states of the six events are the contract's own. A
change that the log or the ledger cannot give is made on the case's ledger, by a put at the
location of the entry, or by one more row in its log. Nothing here needs a network, a key or a
model.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import replace

import pytest

from analyst_iv_diagnose import hypotheses, tables
from analyst_iv_diagnose.diagnose import prepare
from analyst_iv_diagnose.draft import DraftReport
from analyst_iv_diagnose.gates import (
    compute_gates,
    gate_facts,
    offered_events,
    product_test_state,
    statement,
)
from analyst_iv_diagnose.hypotheses import CAUSE_KINDS, Fit
from analyst_iv_diagnose.locations import family_of, make
from analyst_iv_diagnose.parameters import PARAMETERS
from analyst_iv_diagnose.readers.changelog import Scope
from analyst_iv_diagnose.report import Diagnosis, render_markdown
from tests import recipes
from tests.case_data import edited, file_set
from tests.test_diagnose import lines_without
from tests.test_log_pipeline import (
    QUOTES,
    M,
    ask,
    case,
    day_pair_run,
    ratio_run,
    relation,
    with_row,
)
from tests.test_report import HOSTILE, INVISIBLE, headings, section, shape
from tests.test_report_sections import say

SHARE = "the scope's share was not read"
RETENTION = "retention was not read"
NEW_PLAYERS = "new players were not read"
SAME_SIGN = "same sign, size not read"
NOT_CHECKABLE = "partial window, late-arriving data, definition or tracking change, players tie-out"
ACQUISITION = "acquisition_calendar, marketing_calendar or store_listing_history"
RELEASE_SOURCES = "release_notes or sdk_changelog"
NOTICE = (
    "This recommendation is in the model's own words and is checked only by the gate, the cites, "
    "the event frames and the word lists; a paraphrase of a causal recommendation can pass. "
    "Read it before it is used."
)
RELATIONS = "closed: relations are computed for additive headlines"
HOLIDAY = "closed: the cause kind holiday has no product test (9.1)"
CAMPAIGN = "closed: the campaign has no product test (9.1)"
DAY_PAIR = "closed: no onset on a day pair"
CHECK_FAILED = "closed at condition 1: a data check failed"
SCOPE_MOVED = "closed at condition 3: the scope did not move with the net change"
NOT_BEFORE = "closed at condition 4: the event does not precede the onset within 14 days"
NOT_LOCATED = "the onset is not located"
NO_ONSET = (
    "no onset was found: no day of the pair is shown to start a move in the headline's direction"
    " that lasts to the end of the current window"
)
STATES = {
    "ev1": SCOPE_MOVED,
    "ev2": NOT_BEFORE,
    "ev3": NOT_BEFORE,
    "ev4": SCOPE_MOVED,
    "ev5": "open",
    "ev6": HOLIDAY,
}
OPEN_TAIL = "; a product action only after condition 7 is met"
ACQUISITION_RIVAL = (
    f"acquisition: new_players_move_with_movement cannot_say ({NEW_PLAYERS}); "
    f"discharged only by a read_source of {ACQUISITION}"
)
RELEASE_RIVAL = (
    f"rate_moves_with_movement cannot_say ({RETENTION}); "
    f"discharged only by a read_source of {RELEASE_SOURCES}"
)
EV5 = [
    f"ev5 iOS 3.4 (release, scope platform=iOS): gate.state open{OPEN_TAIL}",
    f"  1 pass; not checkable, to be named: {NOT_CHECKABLE}",
    "  2 pass; beyond_all, n 12, p_min 0.0769 (at most 0.1); base window within"
    " (no base_window_unusual)",
    "  3 pass; scope_moved yes: 107.5% of the net change against 71.2% of the base",
    "  4 pass; onset 2026-11-23, lag 4 days, in the window",
    "  5 sentence; 2 other events within 14 days of the onset, 1 in its scope, the log may be"
    " incomplete; coverage caveat printed",
    f"  6 pass; segment_holds_movement {SAME_SIGN} (predicted by any cause confined to"
    " platform=iOS);",
    f"          rate_moves_with_movement cannot_say ({RETENTION})",
    "  7 order; rival acquisition: new_players_move_with_movement cannot_say"
    f" ({NEW_PLAYERS}), which does not discharge it;",
    "          needs an investigate sentence for platform=iOS with read_source"
    f" {ACQUISITION} earlier in the report",
]
EV5_FINAL = [
    *EV5[:-2],
    "  7 discharged by a recommendation (`gate.rival`), not by a reading: rival acquisition"
    f" cannot_say ({NEW_PLAYERS})",
]
FAILED_CHECK = recipes.Put(
    location=make("check", name="partial_window", stat="state"),
    text="failed: the last day is partial; checkable with: a complete window",
)
PAUSE = "2026-11-20,,campaign,platform=iOS,,iOS paid acquisition: paid user acquisition paused"
PUSH = "2026-11-20,,campaign,platform=iOS,,iOS paid push: a new paid campaign"


def put(location, text):
    return recipes.Put(location=location, text=text)


def range_of(stat):
    return make("range", metric=M, win="W1", seg="all", stat=stat)


def gates_with(*puts, prepared=None):
    """The gates of the case after these entries are put into its ledger."""
    prepared = prepared or case()
    recipe = recipes.LedgerRecipe(put=puts)
    ledger = recipes.apply(prepared.ledger, recipe, windows=prepared.windows)
    return compute_gates(
        ledger, header=prepared.header, events=prepared.computed.events, has_brief=True
    )


def gate_of(gates, ev):
    return next(g for g in gates.events if g.ev == ev)


def numbered(lines, number):
    """The line of one condition in a gate line."""
    return next(line for line in lines if line.startswith(f"  {number} "))


def row_run(tmp_path, row):
    """The case with one more row in its log."""
    return prepare(ask(with_row(tmp_path, row)), QUOTES)


# ----------------------------------------------------------------------------- the states


def test_the_six_events_of_the_case_have_these_gate_states_and_only_ev5_is_offered():
    gates = case().gates

    assert {g.ev: g.state for g in gates.events} == STATES
    assert [g.ev for g in gates.events if g.open] == ["ev5"]
    assert offered_events(gates) == ("ev5",)
    assert {"run_check", "product_action"} <= set(gates.actions)


@pytest.mark.parametrize(
    ("puts", "ev", "state", "number", "reading"),
    [
        pytest.param(
            [FAILED_CHECK],
            "ev5",
            CHECK_FAILED,
            1,
            "FAIL; partial window failed",
            id="a-check-failed",
        ),
        pytest.param(
            [put(range_of("position"), "within")],
            "ev5",
            "closed at condition 2: the move is not outside the usual range with the history an"
            " action needs",
            2,
            "FAIL; within, n 12, p_min 0.0769 (needs beyond_all, n of at least 4, p_min of at"
            " most 0.1)",
            id="within-the-usual-range",
        ),
        pytest.param(
            [], "ev1", SCOPE_MOVED, 3, "FAIL; scope_moved no", id="the-scope-did-not-move"
        ),
        pytest.param(
            [
                put(relation("platform=iOS", "ev5", "scope_moved"), "cannot_say"),
                put(relation("platform=iOS", "ev5", "scope_share"), ""),
            ],
            "ev5",
            SCOPE_MOVED,
            3,
            "FAIL; scope_moved cannot_say",
            id="the-scope-cannot-say",
        ),
        pytest.param(
            [],
            "ev2",
            NOT_BEFORE,
            4,
            "FAIL; the event does not precede the onset within 14 days",
            id="the-event-is-too-old",
        ),
        pytest.param(
            [put(relation("platform=iOS", "ev5", "onset"), "none")],
            "ev5",
            f"closed at condition 4: {NO_ONSET}",
            4,
            f"FAIL; {NO_ONSET}",
            id="no-onset",
        ),
        pytest.param(
            [put(relation("platform=iOS", "ev5", "onset"), "not_located")],
            "ev5",
            f"closed at condition 4: {NOT_LOCATED}",
            4,
            f"FAIL; {NOT_LOCATED}",
            id="an-onset-that-is-not-located",
        ),
        pytest.param(
            [put(relation("platform=iOS", "ev5", "scope_share"), "-10.0")],
            "ev5",
            "closed at condition 6: segment_holds_movement does_not_fit",
            6,
            "FAIL; segment_holds_movement does_not_fit (platform=iOS moved against the net change:"
            " -10.0% of it)",
            id="a-prediction-does-not-fit",
        ),
    ],
)
def test_the_first_condition_that_fails_closes_the_event_with_its_reason(
    puts, ev, state, number, reading
):
    gates = gates_with(*puts)

    lines = tables.gate_line(gates, ev, final=False)

    assert (gate_of(gates, ev).state, gate_of(gates, ev).open) == (state, False)
    assert numbered(lines, number) == f"  {number} {reading}"
    assert lines[0].endswith(f"gate.state {state}")


@pytest.mark.parametrize(
    ("puts", "open_"),
    [
        pytest.param([put(range_of("n"), "4")], True, id="n-at-n-min"),
        pytest.param([put(range_of("n"), "3")], False, id="n-below-n-min"),
        pytest.param([put(range_of("p_min"), "0.1000")], True, id="p-min-at-p-min-act"),
        pytest.param([put(range_of("p_min"), "0.1001")], False, id="p-min-above-p-min-act"),
        pytest.param(
            [put(relation("platform=iOS", "ev5", "scope_share"), "-9.9")],
            True,
            id="a-share-above-minus-the-floor",
        ),
        pytest.param(
            [put(relation("platform=iOS", "ev5", "scope_share"), "-10.0")],
            False,
            id="a-share-at-minus-the-floor",
        ),
    ],
)
def test_ev5_stays_open_at_each_boundary_of_the_conditions_and_closes_beyond_it(puts, open_):
    assert gate_of(gates_with(*puts), "ev5").open is open_


def test_a_headline_with_no_relations_closes_every_event_before_any_other_rule():
    prepared = case()
    retention = replace(prepared.header, headline="retention")
    gates = compute_gates(
        prepared.ledger, header=retention, events=prepared.computed.events, has_brief=True
    )

    assert {g.state for g in gates.events} == {RELATIONS}
    assert {g.rivals for g in gates.events} == {()}
    assert {g.unread for g in gates.events} == {()}


def test_a_ratio_headline_has_no_relations_and_says_the_rival_was_not_computed(tmp_path):
    gates = ratio_run(tmp_path).gates

    assert [(g.ev, g.state, g.rival) for g in gates.events] == [
        ("ev1", RELATIONS, "acquisition: not computed")
    ]


def test_a_day_pair_closes_the_events_that_have_a_product_test_and_the_holiday_keeps_its_reason(
    tmp_path,
):
    gates = day_pair_run(tmp_path).gates

    assert {g.ev: g.state for g in gates.events} == {
        **{f"ev{n}": DAY_PAIR for n in range(1, 6)},
        "ev6": HOLIDAY,
    }
    assert {g.rival for g in gates.events} == {"acquisition: not computed"}


def test_a_failed_check_leaves_the_rival_not_read_and_nothing_unread():
    gates = gates_with(FAILED_CHECK)
    texts = {f.location: f.text for f in gate_facts(gates)}

    assert {(g.rival, g.unread) for g in gates.events} == {("acquisition: not read", ())}
    assert {texts[make("gate", ev=g.ev, stat="unread")] for g in gates.events} == {"nothing"}


@pytest.mark.parametrize(
    ("row", "state", "rivals"),
    [
        pytest.param(PAUSE, CAMPAIGN, ["acquisition", "ev4", "ev5"], id="a-campaign-that-pauses"),
        pytest.param(PUSH, "open", ["acquisition", "ev4", "ev5"], id="a-campaign-that-does-not"),
    ],
)
def test_a_campaign_has_a_product_test_only_when_its_text_holds_no_pause_word(
    tmp_path, row, state, rivals
):
    gates = row_run(tmp_path, row).gates

    assert gate_of(gates, "ev7").state == state
    assert [r.ev for r in gate_of(gates, "ev7").rivals] == rivals


def test_a_scope_that_is_no_column_of_the_table_has_no_relation_and_no_share(tmp_path):
    gates = row_run(tmp_path, "2026-11-20,,release,region=EU,,EU patch: a fix").gates

    ev7 = gate_of(gates, "ev7")
    lines = tables.gate_line(gates, "ev7", final=False)

    assert ev7.state == f"closed at condition 3: {SHARE}"
    assert [(f.predicts, f.state, f.unread) for f in ev7.fits] == [
        ("segment_holds_movement", "cannot_say", SHARE),
        ("rate_moves_with_movement", "cannot_say", SHARE),
    ]
    assert numbered(lines, 3) == f"  3 FAIL; not read ({ev7.state})"
    assert numbered(lines, 4) == f"  4 FAIL; not read ({ev7.state})"
    assert ev7.unread.count(SHARE) == 1  # two fits say it, and it is said once


def test_a_failed_data_check_withholds_the_relations_so_the_scope_and_the_onset_are_not_read(
    tmp_path,
):
    """A day with no rows fails the check of rows, which withholds every entry of every relation:
    they have no text, so neither the share nor the onset was read, and line 4 says so as line 3
    does. `the onset is not located` is a reading of an onset that was read."""
    files = edited(file_set("A"), "breakdown", lines_without("2026-10-10,"), tmp_path)

    gates = prepare(ask(files), QUOTES).gates

    assert {g.ev: g.state for g in gates.events} == {
        **{f"ev{n}": CHECK_FAILED for n in range(1, 6)},
        "ev6": HOLIDAY,
    }
    for g in gates.events:
        lines = tables.gate_line(gates, g.ev, final=False)
        read = f"FAIL; not read ({g.state})"
        assert [numbered(lines, 3), numbered(lines, 4)] == [f"  3 {read}", f"  4 {read}"]


@pytest.mark.parametrize(
    ("kind_", "text", "new_players", "closed"),
    [
        pytest.param("release", "iOS 3.4: a release", "cannot_say", None, id="a-release"),
        pytest.param("holiday", "Thanksgiving", "cannot_say", HOLIDAY, id="a-holiday"),
        pytest.param("campaign", "Halloween event", "cannot_say", None, id="a-campaign"),
        pytest.param(
            "campaign",
            "Halloween event: paid acquisition halted",
            "cannot_say",
            CAMPAIGN,
            id="a-campaign-with-a-pause-word",
        ),
        pytest.param(
            "campaign", "Halloween event", "fits", CAMPAIGN, id="a-campaign-whose-fit-fits"
        ),
    ],
)
def test_the_product_test_of_an_event_follows_its_cause_kind_its_words_and_its_own_fit(
    kind_, text, new_players, closed
):
    event = replace(case().computed.events[0], kind=kind_, text=text)
    fits = (
        Fit(
            predicts="new_players_move_with_movement",
            state=new_players,
            unread=None,
            reads=(),
            scope="all",
            detail="",
        ),
    )

    assert product_test_state(event, fits) == closed


# ----------------------------------------------------------------------------- fits and rivals


@pytest.mark.parametrize(
    ("ev", "expected"),
    [
        pytest.param(
            "ev5",
            [
                (
                    "segment_holds_movement",
                    SAME_SIGN,
                    None,
                    "predicted by any cause confined to platform=iOS",
                ),
                ("rate_moves_with_movement", "cannot_say", RETENTION, RETENTION),
            ],
            id="a-scope-with-a-share",
        ),
        pytest.param(
            "ev1",
            [
                ("segment_holds_movement", "cannot_say", SHARE, SHARE),
                ("rate_moves_with_movement", "cannot_say", RETENTION, RETENTION),
            ],
            id="a-withheld-share",
        ),
        pytest.param(
            "ev3",
            [
                ("segment_holds_movement", "cannot_say", SHARE, SHARE),
                ("new_players_move_with_movement", "cannot_say", NEW_PLAYERS, NEW_PLAYERS),
            ],
            id="a-campaign",
        ),
        pytest.param(
            "ev6", [("segment_holds_movement", "cannot_say", SHARE, SHARE)], id="a-holiday"
        ),
    ],
)
def test_an_event_has_a_fit_for_each_prediction_its_cause_kind_allows_but_none(ev, expected):
    gates = case().gates

    fits = gate_of(gates, ev).fits

    assert [(f.predicts, f.state, f.unread, f.detail) for f in fits] == expected


def test_the_fit_of_an_event_reads_the_entries_of_its_relation_and_nothing_else():
    prepared = case()
    ids = {e.location: e.id for e in prepared.ledger}
    share = gate_of(prepared.gates, "ev5").fits[0]

    assert share.reads == (
        ids[relation("platform=iOS", "ev5", "scope_share")],
        ids[relation("platform=iOS", "ev5", "scope_share_base")],
    )
    assert share.scope == "platform=iOS"


@pytest.mark.parametrize("moved", ["no", "cannot_say"])
def test_a_scope_that_did_not_move_with_the_net_change_is_never_read_as_the_same_sign(moved):
    # the share of ev5 (107.5%) is above its share of the base (71.2%), but the scope is not moved
    gates = gates_with(put(relation("platform=iOS", "ev5", "scope_moved"), moved))

    share = gate_of(gates, "ev5").fits[0]

    assert (share.predicts, share.state, share.unread) == (
        "segment_holds_movement",
        "cannot_say",
        SHARE,
    )


@pytest.mark.parametrize("kind_", CAUSE_KINDS)
def test_the_distinguishing_predictions_are_the_kinds_own_but_the_share_and_none(kind_):
    expected = {
        "release_content": ("rate_moves_with_movement",),
        "acquisition": ("new_players_move_with_movement",),
        "campaign": ("new_players_move_with_movement",),
    }

    assert hypotheses.distinguishing(kind_) == expected.get(kind_, ())


def test_the_rivals_of_a_release_are_acquisition_first_and_the_events_of_other_kinds_near_it():
    gates = case().gates

    assert [(r.ev, r.cause_kind, r.predicts) for r in gate_of(gates, "ev5").rivals] == [
        ("acquisition", "acquisition", "new_players_move_with_movement")
    ]
    window = gate_of(gates, "ev3").rivals
    release = ("release_notes", "sdk_changelog")
    assert [(r.ev, r.cause_kind, r.predicts, r.fit.state, r.sources) for r in window] == [
        (
            "acquisition",
            "acquisition",
            "new_players_move_with_movement",
            "cannot_say",
            ("acquisition_calendar", "marketing_calendar", "store_listing_history"),
        ),
        ("ev4", "release_content", "rate_moves_with_movement", "cannot_say", release),
        ("ev5", "release_content", "rate_moves_with_movement", "cannot_say", release),
    ]


@pytest.mark.parametrize(
    ("row", "rivals"),
    [
        pytest.param(PUSH, ["acquisition", "ev7"], id="a-campaign-in-the-window"),
        pytest.param(
            "2026-11-23,,campaign,all,,Black Friday: a sale",
            ["acquisition", "ev7"],
            id="a-campaign-on-the-onset-day",
        ),
        pytest.param(
            "2026-11-24,,campaign,all,,Black Friday: a sale",
            ["acquisition"],
            id="a-campaign-the-day-after-the-onset",
        ),
        pytest.param(
            "2026-11-05,2026-11-09,campaign,all,,Halloween again: a push",
            ["acquisition", "ev7"],
            id="a-campaign-that-ends-14-days-before-the-onset",
        ),
        pytest.param(
            "2026-11-05,2026-11-08,campaign,all,,Halloween again: a push",
            ["acquisition"],
            id="a-campaign-that-ends-15-days-before-the-onset",
        ),
        pytest.param(
            "2026-11-20,,release,platform=iOS,,iOS 3.4.1: a patch",
            ["acquisition"],
            id="an-event-of-the-same-cause-kind",
        ),
        pytest.param(
            "2026-11-20,,holiday,all,,Black Friday: a holiday",
            ["acquisition"],
            id="an-event-with-no-distinguishing-prediction",
        ),
    ],
)
def test_the_candidate_window_of_the_rivals_is_the_14_days_up_to_the_onset(tmp_path, row, rivals):
    gates = row_run(tmp_path, row).gates

    assert [r.ev for r in gate_of(gates, "ev5").rivals] == rivals


# ----------------------------------------------------------------------------- the entries


@pytest.mark.parametrize(
    ("ev", "rival", "unread"),
    [
        pytest.param(
            "ev5", ACQUISITION_RIVAL, f"{NOT_CHECKABLE}, {RETENTION}", id="the-open-event"
        ),
        pytest.param(
            "ev1",
            ACQUISITION_RIVAL,
            f"{NOT_CHECKABLE}, {SHARE}, {RETENTION}",
            id="a-withheld-share",
        ),
        pytest.param(
            "ev3",
            f"{ACQUISITION_RIVAL} / ev4 (release_content): {RELEASE_RIVAL}"
            f" / ev5 (release_content): {RELEASE_RIVAL}",
            f"{NOT_CHECKABLE}, {SHARE}, {NEW_PLAYERS}",
            id="a-campaign-with-two-rivals",
        ),
    ],
)
def test_each_event_has_three_gate_entries_with_its_state_its_rivals_and_what_was_not_read(
    ev, rival, unread
):
    ledger = case().ledger
    texts = {e.location: e.text for e in ledger}

    found = [texts[make("gate", ev=ev, stat=stat)] for stat in ("state", "rival", "unread")]

    assert found == [STATES[ev], rival, unread]


def test_the_gate_entries_come_after_every_other_family_three_for_each_event_in_log_order():
    entries = list(case().ledger)
    gate = [e for e in entries if family_of(e.location) == "gate"]

    assert entries[-len(gate) :] == gate
    assert [e.location for e in gate] == [
        make("gate", ev=f"ev{n}", stat=stat)
        for n in range(1, 7)
        for stat in ("state", "rival", "unread")
    ]


def test_new_players_not_read_is_a_blocker_while_the_rival_acquisition_cannot_say():
    gates = case().gates
    found = [b for b in gates.blockers if b.code == "new_players_not_read"]

    assert [(b.where, b.text) for b in found] == [
        (
            "",
            "new players were not read: the prediction new_players_move_with_movement is"
            " cannot_say",
        )
    ]
    assert [b.code for b in gates.blockers][-4:] == [
        "overlaps",
        "overlaps",
        "new_players_not_read",
        "time_of_year",
    ]
    assert "new_players_not_read" not in {b.code for b in case(log=False).gates.blockers}


# ----------------------------------------------------------------------------- the lines


def test_the_gate_line_of_the_open_event_has_seven_conditions_and_line_7_is_discharged_at_the_end():
    gates = case().gates

    assert tables.gate_line(gates, "ev5", final=False) == EV5
    assert tables.gate_line(gates, "ev5", final=True) == EV5_FINAL
    assert [(c.number, c.state) for c in gate_of(gates, "ev5").conditions] == [
        (1, "pass"),
        (2, "pass"),
        (3, "pass"),
        (4, "pass"),
        (5, "sentence"),
        (6, "pass"),
        (7, "order"),
    ]


def test_a_rival_that_still_fits_is_said_so_in_the_final_line():
    gates = case().gates
    ev5 = gate_of(gates, "ev5")
    rival = ev5.rivals[0]
    fits = replace(rival.fit, state="fits", unread=None, detail="the new players rose with it")
    held = replace(
        gates,
        events=tuple(
            replace(g, rivals=(replace(rival, fit=fits),)) if g.ev == "ev5" else g
            for g in gates.events
        ),
    )

    assert tables.gate_line(held, "ev5", final=True)[-1] == (
        "  7 discharged by a recommendation (`gate.rival`), not by a reading: rival acquisition"
        " still fits (the new players rose with it)"
    )


@pytest.mark.parametrize(
    ("ev", "header"),
    [
        pytest.param(
            "ev1",
            f"ev1 Android 3.1 (release, scope platform=Android): gate.state {SCOPE_MOVED}",
            id="ev1",
        ),
        pytest.param(
            "ev3", f"ev3 Halloween event (campaign, scope all): gate.state {NOT_BEFORE}", id="ev3"
        ),
        pytest.param(
            "ev6", f"ev6 US Thanksgiving (holiday, scope all): gate.state {HOLIDAY}", id="ev6"
        ),
    ],
)
def test_a_closed_event_prints_its_state_without_the_tail_and_always_seven_conditions(ev, header):
    lines = tables.gate_line(case().gates, ev, final=False)

    assert lines[0] == header
    assert [line[2] for line in lines if re.match(r"  \d ", line)] == list("1234567")


@pytest.mark.parametrize("ev", ["ev1", "ev4"])
def test_an_event_on_a_series_that_never_fell_reads_that_no_onset_was_found(ev):
    """Android has onset `none` in the case, and its relations say `in_window` no: the line reads
    the onset and not the window, and not the onset that is not located, which a move that began
    before the base window has."""
    lines = tables.gate_line(case().gates, ev, final=False)

    assert numbered(lines, 4) == f"  4 FAIL; {NO_ONSET}"


def test_the_statement_names_the_events_by_id_kind_and_state_and_never_by_the_logs_words():
    kinds = {"ev3": "campaign", "ev6": "holiday"}

    lines = statement(case().gates)

    assert lines[-6:] == [
        f"{ev} ({kinds.get(ev, 'release')}): gate.state {state}"
        + (OPEN_TAIL if state == "open" else "")
        for ev, state in STATES.items()
    ]


# A plain line, and the one line that holds a code span of code's own: `gate.rival`.
SAFE_LINES = [("text", [], []), ("text", ["`", "`"], [])]


@pytest.mark.parametrize("name", HOSTILE)
def test_the_words_of_the_log_and_the_brief_reach_the_report_escaped_and_never_the_statement(name):
    """The text is the event's name and scope and the quote that the brief names it by."""
    prepared, text = case(), HOSTILE[name]
    ev5 = replace(
        prepared.computed.events[4],
        name=text,
        text=f"{text}: x",
        scope=Scope(pairs=(("platform", text),)),
    )
    events = (*prepared.computed.events[:4], ev5, prepared.computed.events[5])
    recipe = recipes.LedgerRecipe(
        put=(
            put(make("premise", stat="cause_text"), text),
            put(
                make("event", ev="ev5", stat="description"),
                f"ev5 | 2026-11-23 | release | platform=iOS | {text}: x",
            ),
        )
    )
    ledger = recipes.apply(prepared.ledger, recipe, windows=prepared.windows)
    gates = compute_gates(ledger, header=prepared.header, events=events, has_brief=True)
    lines = [
        *tables.gate_line(gates, "ev5", final=False),
        *tables.gate_line(gates, "ev5", final=True),
    ]
    named = tables.named_cause_row(ledger, gates)

    assert shape("\n".join(named)) == [("item", [], [])]
    assert all(entry in SAFE_LINES for entry in shape("\n".join(lines)))
    assert not any(
        unicodedata.category(c) in INVISIBLE for c in "\n".join([*lines, *named]) if c != "\n"
    )
    assert text not in "\n".join(statement(gates))


# ----------------------------------------------------------------------------- the report


def run_of(prepared):
    return Diagnosis(
        header=prepared.header,
        records=(),
        ledger=prepared.ledger,
        computed=prepared.computed,
        gates=prepared.gates,
        closed=None,
        kept=None,
        dropped=(),
        questions=(),
        logs=(),
        parameters=PARAMETERS,
        no_model=False,
        replay_origin="hand-written",
    )


def printed(*sentences):
    return render_markdown(replace(run_of(case()), kept=DraftReport(sentences=sentences)))


def test_the_gate_line_of_every_event_is_printed_under_what_coincides_after_the_events_table():
    gates = case().gates
    markdown = printed()

    assert section(markdown, "What coincides") == [
        *tables.events_table(case().ledger),
        *(line for g in gates.events for line in ["", *tables.gate_line(gates, g.ev, final=False)]),
    ]


def test_a_kept_action_is_followed_by_the_gate_line_of_its_event_and_a_free_text_one_by_a_notice():
    act = {"cause_kind": "release_content", "segment": "platform=iOS", "event": "ev5"}
    check = say(1, "recommendations", "Run a check.", action="run_check", **act)
    product = say(2, "recommendations", "Do it.", action="product_action", **act)
    bare = say(3, "recommendations", "Do that.", action="product_action")
    monitor = say(4, "recommendations", "Watch it.", action="monitor")

    markdown = printed(product, bare, monitor, check)

    gate = tables.gate_line(case().gates, "ev5", final=True)
    assert section(markdown, "Recommendations") == [
        "- S4 (acts): Watch it.",
        "- S1 (acts, platform=iOS, ev5): Run a check.",
        "",
        *gate,
        "- S2 (acts, platform=iOS, ev5): Do it.",
        f"  {NOTICE}",
        "",
        *gate,
        "- S3 (acts): Do that.",
        f"  {NOTICE}",
    ]


@pytest.mark.parametrize(
    ("rows", "row"),
    [
        pytest.param(
            None,
            '- named cause: "the new tutorial that shipped in iOS 3.4 caused it"; resolved event:'
            " ev5 (iOS 3.4); fits: "
            f"segment_holds_movement {SAME_SIGN} (predicted by any cause confined to platform=iOS);"
            f" rate_moves_with_movement cannot_say ({RETENTION})",
            id="one-event-is-named",
        ),
        pytest.param(
            "2026-11-20,,release,platform=iOS,,iOS 3.4: a second row",
            '- named cause: "the new tutorial that shipped in iOS 3.4 caused it"; resolved event:'
            " none (matches: ev5, ev7)",
            id="two-events-have-the-name",
        ),
    ],
)
def test_the_premise_opens_with_the_named_cause_the_quote_its_event_and_the_fits(
    tmp_path, rows, row
):
    prepared = case() if rows is None else row_run(tmp_path, rows)

    markdown = render_markdown(run_of(prepared))

    assert tables.named_cause_row(prepared.ledger, prepared.gates) == [row]
    assert section(markdown, "Premise") == [row]
    assert headings(markdown).index("## Premise") < headings(markdown).index("## What moved")


def test_a_run_without_a_log_prints_no_gate_line_and_resolves_no_event_for_the_named_cause():
    prepared = case(log=False)

    markdown = render_markdown(run_of(prepared))

    assert "gate.state" not in markdown
    assert tables.named_cause_row(prepared.ledger, prepared.gates) == [
        '- named cause: "the new tutorial that shipped in iOS 3.4 caused it"; resolved event: none'
    ]


def test_a_brief_that_names_no_cause_has_no_named_cause_row():
    prepared = prepare(ask(file_set("A")), replace(QUOTES, cause=""))

    assert tables.named_cause_row(prepared.ledger, prepared.gates) == []
