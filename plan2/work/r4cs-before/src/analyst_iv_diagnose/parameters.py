"""Parameters, registered lists and caps as data. A leaf: imports nothing of the package.

Every parameter is a row with the class and the text its `parameters` entry writes; the registered
lists and the per-section caps are tuples. Nothing here is computed.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Final, Literal

EntryClass = Literal["cnt", "val", "pct2", "pct1", "pp", "p4", "ratio2", "day", "words"]
Section = Literal[
    "premise",
    "what_moved",
    "range",
    "where",
    "coincides",
    "reasons",
    "conclusions",
    "recommendations",
]
EventKind = Literal[
    "release",
    "campaign",
    "incident",
    "holiday",
    "experiment_ramp",
    "definition_change",
    "tracking_change",
]


@dataclass(frozen=True, kw_only=True)
class Parameter:
    """One parameter as its `parameters` entry writes it."""

    name: str  # the `name` key of the entry
    value: Fraction | int | str  # a Fraction for a percent, an int for a count, text for a list
    klass: EntryClass  # class of the `value` stat; "words" for a `list` stat
    stat: Literal["value", "list"]
    text: str  # the entry text: "4", "0.1", "5.0", "5%, 10%, 20%"
    used_by: str  # what reads it, in words
    note: str


_SOURCES = (
    "acquisition_calendar, marketing_calendar, holiday_calendar, release_notes, sdk_changelog, "
    "store_listing_history, incident_log, tracking_plan, experiment_readout"
)
_CAPS = (
    "premise 5, what_moved 4, range 4, where 16, coincides 6, reasons 6, conclusions 4, "
    "recommendations 6 (51 in all)"
)

# The 20 `parameters` entries, in this order: the 14 single-value rows, then the six registered
# lists. retention.lag_days and retention.ages are read by the header and the interval levels are
# printed by the retention entries, so none of the three is an entry here.
PARAMETERS: Final[tuple[Parameter, ...]] = (
    Parameter(
        name="n_min",
        value=4,
        klass="cnt",
        stat="value",
        text="4",
        used_by="the usual range",
        note="the rank is refused below it",
    ),
    Parameter(
        name="p_min_act",
        value=Fraction(1, 10),
        klass="val",
        stat="value",
        text="0.1",
        used_by="the word `unusual`; condition 2 of the product-action gate",
        note="what acts must have at least the history that a word needs (so n is at least 9)",
    ),
    Parameter(
        name="p_reference",
        value=Fraction(5, 100),
        klass="pct1",
        stat="value",
        text="5.0",
        used_by="the 5% line (`five_percent_unreachable`, `provide_data`)",
        note="`five_percent_n` (19) is derived from it, not a parameter",
    ),
    Parameter(
        name="k_weeks",
        value=4,
        klass="cnt",
        stat="value",
        text="4",
        used_by="the onset",
        note="onset baseline: the weeks before the candidate day; needs 42 days",
    ),
    Parameter(
        name="L",
        value=14,
        klass="cnt",
        stat="value",
        text="14",
        used_by="relations, candidates, the chance count",
        note="the candidate window and the overlap window, in days",
    ),
    Parameter(
        name="share_floor",
        value=Fraction(1, 10),
        klass="pct1",
        stat="value",
        text="10.0",
        used_by="shares, relations, the share words",
        note="a share under it, of the absolute net change, is withheld",
    ),
    Parameter(
        name="gross_floor",
        value=Fraction(1, 10),
        klass="pct1",
        stat="value",
        text="10.0",
        used_by="shares",
        note=(
            "10% of the sum of the absolute segment changes: the shares of a whole dimension are "
            "withheld when the net change is small against the gross movements"
        ),
    ),
    Parameter(
        name="move_floor",
        value=Fraction(1, 10),
        klass="pct1",
        stat="value",
        text="10.0",
        used_by="the fit of `new_players_move_with_movement`",
        note="installs must have moved by at least this much, in the movement's direction",
    ),
    Parameter(
        name="top_segments",
        value=10,
        klass="cnt",
        stat="value",
        text="10",
        used_by="the entries of a split",
        note="entries per dimension; the printed table holds every row",
    ),
    Parameter(
        name="contrast_min_days",
        value=7,
        klass="cnt",
        stat="value",
        text="7",
        used_by="the event contrast",
        note="cohort days a side, in whole weeks; below it there is no contrast",
    ),
    Parameter(
        name="max_cites",
        value=16,
        klass="cnt",
        stat="value",
        text="16",
        used_by="the evidence check",
        note="the most ledger ids one sentence may cite",
    ),
    Parameter(
        name="max_sentences",
        value=_CAPS,
        klass="words",
        stat="list",
        text=_CAPS,
        used_by="the draft",
        note="one cap per section so that the last sections are not the ones cut",
    ),
    Parameter(
        name="funnel_steps_max",
        value=6,
        klass="cnt",
        stat="value",
        text="6",
        used_by="the funnel",
        note="at most 5 step rates, 32 evaluations",
    ),
    Parameter(
        name="change_log_max",
        value=30,
        klass="cnt",
        stat="value",
        text="30",
        used_by="the change log",
        note="derived from the ledger limit",
    ),
    Parameter(
        name="read_source",
        value=_SOURCES,
        klass="words",
        stat="list",
        text=_SOURCES,
        used_by="`investigate` sentences",
        note="the sources a reading may name",
    ),
    Parameter(
        name="instrumentation_audit",
        value="sdk_changelog, server_logs, tracking_plan",
        klass="words",
        stat="list",
        text="sdk_changelog, server_logs, tracking_plan",
        used_by="`investigate` sentences of the cause kind instrumentation",
        note="the sources an audit may name",
    ),
    Parameter(
        name="share_percent",
        value="5%, 10%, 20%",
        klass="words",
        stat="list",
        text="5%, 10%, 20%",
        used_by="the `expect` of a run_check",
        note="the shares of the scope a holdout, ramp or experiment may hold out",
    ),
    Parameter(
        name="duration_weeks",
        value="1, 2, 4",
        klass="words",
        stat="list",
        text="1, 2, 4",
        used_by="the `expect` of a run_check",
        note="the weeks a holdout, ramp or experiment may run",
    ),
    Parameter(
        name="within_days",
        value="7, 14, 28",
        klass="words",
        stat="list",
        text="7, 14, 28",
        used_by="the `expect` of a run_check",
        note="the days a rollback or pause may be read within",
    ),
    Parameter(
        name="event_kinds",
        value="release, campaign, incident, holiday, experiment_ramp, "
        "definition_change, tracking_change",
        klass="words",
        stat="list",
        text="release, campaign, incident, holiday, experiment_ramp, "
        "definition_change, tracking_change",
        used_by="the change log",
        note="the closed list of event kinds",
    ),
)

N_MIN: Final[int] = 4
P_MIN_ACT: Final[Fraction] = Fraction(1, 10)
P_REFERENCE: Final[Fraction] = Fraction(5, 100)
K_WEEKS: Final[int] = 4
L_DAYS: Final[int] = 14
SHARE_FLOOR: Final[Fraction] = Fraction(1, 10)
GROSS_FLOOR: Final[Fraction] = Fraction(1, 10)
MOVE_FLOOR: Final[Fraction] = Fraction(1, 10)
TOP_SEGMENTS: Final[int] = 10
CONTRAST_MIN_DAYS: Final[int] = 7
MAX_CITES: Final[int] = 16
FUNNEL_STEPS_MAX: Final[int] = 6
CHANGE_LOG_MAX: Final[int] = 30
MAX_SENTENCES: Final[dict[Section, int]] = {
    "premise": 5,
    "what_moved": 4,
    "range": 4,
    "where": 16,
    "coincides": 6,
    "reasons": 6,
    "conclusions": 4,
    "recommendations": 6,
}
TEXT_CHARS: Final[int] = 400
TEXT_CHARS_F4: Final[int] = 500  # every `coincides` sentence, whatever its frame
TEXT_CHARS_ACTION: Final[int] = 650  # a product action

READ_SOURCES: Final[tuple[str, ...]] = (
    "acquisition_calendar",
    "marketing_calendar",
    "holiday_calendar",
    "release_notes",
    "sdk_changelog",
    "store_listing_history",
    "incident_log",
    "tracking_plan",
    "experiment_readout",
)
AUDIT_SOURCES: Final[tuple[str, ...]] = ("sdk_changelog", "server_logs", "tracking_plan")
SHARE_PERCENT: Final[tuple[int, ...]] = (5, 10, 20)
DURATION_WEEKS: Final[tuple[int, ...]] = (1, 2, 4)
WITHIN_DAYS: Final[tuple[int, ...]] = (7, 14, 28)
EVENT_KINDS: Final[tuple[EventKind, ...]] = (
    "release",
    "campaign",
    "incident",
    "holiday",
    "experiment_ramp",
    "definition_change",
    "tracking_change",
)
