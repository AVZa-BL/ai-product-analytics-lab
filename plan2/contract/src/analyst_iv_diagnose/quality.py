"""The seven data checks and their three states; all seven entries exist from the first run."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Final, Literal

from analyst_iv_diagnose.header import Header
from analyst_iv_diagnose.periods import Windows
from analyst_iv_diagnose.problems import Question
from analyst_iv_diagnose.readers.breakdown import Breakdown
from analyst_iv_diagnose.readers.changelog import Event
from analyst_iv_diagnose.readers.players import Players
from analyst_iv_diagnose.readers.retention import RetentionTable

CheckName = Literal[
    "window_shape",
    "partial_window",
    "rows_complete",
    "parts_sum_to_total",
    "late_arriving_data",
    "definition_or_tracking_change",
    "players_tie_out",
]
CHECK_NAMES: Final[tuple[CheckName, ...]] = (
    "window_shape",
    "partial_window",
    "rows_complete",
    "parts_sum_to_total",
    "late_arriving_data",
    "definition_or_tracking_change",
    "players_tie_out",
)
# The words a product action must name when a check is not_checkable.
SHORT_NAMES: Final[Mapping[CheckName, str]] = {
    "window_shape": "window shape",
    "partial_window": "partial window",
    "rows_complete": "missing or duplicate rows",
    "parts_sum_to_total": "parts sum to total",
    "late_arriving_data": "late-arriving data",
    "definition_or_tracking_change": "definition or tracking change",
    "players_tie_out": "players tie-out",
}
CheckState = Literal["passed", "failed", "not_checkable"]
CheckAction = Literal["rerun_when_complete", "fix_tracking", "provide_data", "investigate"]


@dataclass(frozen=True, kw_only=True)
class Check:
    """One check and what it found."""

    name: CheckName
    state: CheckState
    reason: str  # "" when passed
    needs: str  # the input that would make it checkable ("" when passed)
    withholds: tuple[str, ...]  # families whose entries a failure withholds; () for none
    action: CheckAction | None


@dataclass(frozen=True, kw_only=True)
class Withhold:
    """What a failed check withholds from the ledger and the action it allows."""

    windows: Literal["none", "W1", "every"]  # the W1 entries only, or every window pair
    families: tuple[str, ...]
    action: CheckAction | None


_ENTRY_FAMILIES: Final[tuple[str, ...]] = (
    "movement",
    "split",
    "funnel",
    "range",
    "relation",
    "candidates",
    "installs",
    "retention",
    "contrast",
)

# The one table: a failed check to the families it withholds and the action it allows.
WITHHOLDS: Final[Mapping[CheckName, Withhold]] = {
    "window_shape": Withhold(windows="none", families=(), action=None),
    "partial_window": Withhold(
        windows="W1", families=_ENTRY_FAMILIES, action="rerun_when_complete"
    ),
    "rows_complete": Withhold(windows="every", families=_ENTRY_FAMILIES, action="fix_tracking"),
    "parts_sum_to_total": Withhold(
        windows="every", families=_ENTRY_FAMILIES, action="fix_tracking"
    ),
    "late_arriving_data": Withhold(windows="none", families=(), action="provide_data"),
    "definition_or_tracking_change": Withhold(windows="none", families=(), action="fix_tracking"),
    "players_tie_out": Withhold(windows="every", families=("lifecycle",), action="fix_tracking"),
}


def run_checks(
    header: Header,
    windows: Windows,
    breakdown: Breakdown | None,
    *,
    retention: RetentionTable | None = None,
    changelog: tuple[Event, ...] | None = None,
    players: Players | None = None,
) -> tuple[Check, ...]:
    """Run the seven checks in CHECK_NAMES order; an absent input gives not_checkable."""
    raise NotImplementedError


def window_shape_questions(header: Header) -> tuple[Question, ...]:
    """The window mismatches, one Question each (exit 5); a mismatch is never a check state."""
    raise NotImplementedError
