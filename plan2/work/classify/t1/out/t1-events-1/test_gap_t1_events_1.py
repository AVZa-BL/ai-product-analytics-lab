"""The count of listed events whose own scope moved with the net change (`n_window_scope`)."""

from analyst_iv_diagnose.events import candidates, relations
from tests.test_events import ANDROID, CELLS, IOS, WINDOWS, event, onset, splits_of


def test_n_window_scope_counts_the_listed_events_whose_scope_moved_with_the_net_change():
    """Of the events listed in the candidate window, only those whose scope moved are counted."""
    # iOS holds all of the net change (moved), Android lost nothing (did not move); all three events
    # are in the candidate window of the iOS onset, so 2 of the 3 listed are in a scope that moved.
    log = (
        event(1, "2026-11-21", scope=IOS),
        event(2, "2026-11-22", scope=IOS),
        event(3, "2026-11-22", scope=ANDROID),
    )
    onsets = {"platform=iOS": onset("2026-11-23")}
    found = relations(log, WINDOWS, splits_of(CELLS), onsets)
    assert [r.scope_moved for r in found] == ["yes", "yes", "no"]
    (entry,) = candidates(log, WINDOWS, onsets, found)
    assert (entry.n_in_L, entry.n_window_scope) == (3, 2)
