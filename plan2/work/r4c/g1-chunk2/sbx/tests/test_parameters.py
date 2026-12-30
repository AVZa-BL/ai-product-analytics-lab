"""The 20 `parameters` entries, the constants the code reads and the text caps.

Typed by hand, apart from the code, so that a moved default or a list that no longer matches its
text fails here. A row is (name, constant, held, class, text): the `name` of the entry, the module
constant that holds the same figure, what that constant holds, the class of the entry's `value`
and the text the entry writes. A list is a `list` statistic of class words whose value is its text.
"""

from fractions import Fraction

import pytest

from analyst_iv_diagnose import parameters

# in the order of the family: the 14 single rows (the caps are the twelfth), then the six lists
ROWS = [
    ("n_min", "N_MIN", 4, "cnt", "4"),
    ("p_min_act", "P_MIN_ACT", Fraction(1, 10), "val", "0.1"),
    ("p_reference", "P_REFERENCE", Fraction(5, 100), "pct1", "5.0"),
    ("k_weeks", "K_WEEKS", 4, "cnt", "4"),
    ("L", "L_DAYS", 14, "cnt", "14"),
    ("share_floor", "SHARE_FLOOR", Fraction(1, 10), "pct1", "10.0"),
    ("gross_floor", "GROSS_FLOOR", Fraction(1, 10), "pct1", "10.0"),
    ("move_floor", "MOVE_FLOOR", Fraction(1, 10), "pct1", "10.0"),
    ("top_segments", "TOP_SEGMENTS", 10, "cnt", "10"),
    ("contrast_min_days", "CONTRAST_MIN_DAYS", 7, "cnt", "7"),
    ("max_cites", "MAX_CITES", 16, "cnt", "16"),
    (
        "max_sentences",
        "MAX_SENTENCES",
        {
            "premise": 5,
            "what_moved": 4,
            "range": 4,
            "where": 16,
            "coincides": 6,
            "reasons": 6,
            "conclusions": 4,
            "recommendations": 6,
        },
        "words",
        "premise 5, what_moved 4, range 4, where 16, coincides 6, reasons 6, conclusions 4, "
        "recommendations 6 (51 in all)",
    ),
    ("funnel_steps_max", "FUNNEL_STEPS_MAX", 6, "cnt", "6"),
    ("change_log_max", "CHANGE_LOG_MAX", 30, "cnt", "30"),
    (
        "read_source",
        "READ_SOURCES",
        (
            "acquisition_calendar",
            "marketing_calendar",
            "holiday_calendar",
            "release_notes",
            "sdk_changelog",
            "store_listing_history",
            "incident_log",
            "tracking_plan",
            "experiment_readout",
        ),
        "words",
        "acquisition_calendar, marketing_calendar, holiday_calendar, release_notes, sdk_changelog, "
        "store_listing_history, incident_log, tracking_plan, experiment_readout",
    ),
    (
        "instrumentation_audit",
        "AUDIT_SOURCES",
        ("sdk_changelog", "server_logs", "tracking_plan"),
        "words",
        "sdk_changelog, server_logs, tracking_plan",
    ),
    ("share_percent", "SHARE_PERCENT", (5, 10, 20), "words", "5%, 10%, 20%"),
    ("duration_weeks", "DURATION_WEEKS", (1, 2, 4), "words", "1, 2, 4"),
    ("within_days", "WITHIN_DAYS", (7, 14, 28), "words", "7, 14, 28"),
    (
        "event_kinds",
        "EVENT_KINDS",
        (
            "release",
            "campaign",
            "incident",
            "holiday",
            "experiment_ramp",
            "definition_change",
            "tracking_change",
        ),
        "words",
        "release, campaign, incident, holiday, experiment_ramp, definition_change, "
        "tracking_change",
    ),
]


def test_the_twenty_entries_come_in_the_order_of_the_family():
    assert [entry.name for entry in parameters.PARAMETERS] == [row[0] for row in ROWS]


@pytest.mark.parametrize(
    ("name", "constant", "held", "klass", "text"), ROWS, ids=[row[0] for row in ROWS]
)
def test_a_parameter_is_the_entry_the_family_writes_and_the_constant_the_code_reads(
    name, constant, held, klass, text
):
    entry = {entry.name: entry for entry in parameters.PARAMETERS}[name]
    in_words = klass == "words"
    value = text if in_words else held
    assert (entry.klass, entry.stat, entry.text) == (klass, "list" if in_words else "value", text)
    assert (type(entry.value), entry.value) == (type(value), value)
    read = getattr(parameters, constant)
    assert (type(read), read) == (type(held), held)
    if isinstance(held, dict):
        assert list(read) == list(held)


def test_a_sentence_is_capped_at_400_characters_500_for_coincides_and_650_for_an_action():
    caps = (parameters.TEXT_CHARS, parameters.TEXT_CHARS_F4, parameters.TEXT_CHARS_ACTION)
    assert caps == (400, 500, 650)
