"""Three readings of the fits that no other test pins: the acquisition rival of an event with no
relation, the net change of a headline that has no percent, and the sign of the new players against
a headline that moved by less than one percent. Each figure is written in the test."""

from __future__ import annotations

from datetime import date

from analyst_iv_diagnose.hypotheses import rivals
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.readers.changelog import Event, Scope
from tests.test_gate_states_retention import IOS, NEW, M, installs_rows, ledger_of, read
from tests.test_lifecycle_pipeline import new_players_fit


def test_acquisition_is_read_in_the_scope_of_an_event_that_has_no_relation():
    """An event with no cell in the breakdown still has the installs of its scope read."""
    event = Event(
        id="ev9",
        start=date(2026, 11, 20),
        end=date(2026, 11, 20),
        end_given=False,
        kind="release",
        scope=Scope(pairs=(("platform", "iOS"),)),
        rollout_share=None,
        text="iOS 3.4: a new tutorial",
        name="iOS 3.4",
    )
    ledger = ledger_of(*installs_rows("-49.40"))  # the headline fell, the installs of iOS with it

    found = [(r.ev, r.fit.state, r.fit.unread) for r in rivals(ledger, event, (event,))]

    assert found == [("acquisition", "fits", None)]


def test_a_headline_with_no_percent_is_read_by_its_change():
    """An additive headline over a base of 0 has a change and no change in percent."""
    change = make("movement", metric=M, win="W1", seg="all", stat="change")
    _, installs = installs_rows("-49.40")

    result = read(NEW, (change, "10468.9"), installs, scope=IOS, event=None)

    assert (result.state, result.unread) == ("does_not_fit", None)  # it rose, the installs fell


def test_new_players_move_with_a_headline_that_moved_by_less_than_one_percent():
    """One new player more of ten, against a rise of 0.50%: the sign decides, not its product."""
    _, found = new_players_fit((11, 10, "10.00"), movement="0.50")

    assert (found.state, found.unread) == ("fits", None)
