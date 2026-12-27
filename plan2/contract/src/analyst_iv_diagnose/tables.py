"""What code prints: the tables, lines and fixed texts of the report. Pure.

Every table is built from ledger entries read by location, so a table never shows a figure the
ledger does not hold. The one exception is `split_tables`, which prints the rows beyond the top
segments from the typed splits.
"""

from __future__ import annotations

from analyst_iv_diagnose.computed_table import Computed
from analyst_iv_diagnose.draft import ClosedSets, Dropped, Sentence
from analyst_iv_diagnose.gates import Blocker, Gates
from analyst_iv_diagnose.header import Header
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.parameters import K_WEEKS


def escape_prose(text: str) -> str:
    """Text from a file or a model, made safe to print inside Markdown."""
    raise NotImplementedError


def code_span(text: str) -> str:
    """A Markdown code span that holds the text whatever it contains."""
    raise NotImplementedError


def mapping_block(header: Header, closed: ClosedSets | None, *, header_source: str) -> list[str]:
    """The header as parsed, the windows, the basis, the closed sets (None before the draft)."""
    raise NotImplementedError


def checks_table(ledger: Ledger) -> list[str]:
    """The `check` entries; each state names the input that would make it checkable."""
    raise NotImplementedError


def parameters_table(ledger: Ledger) -> list[str]:
    """The `parameters` entries."""
    raise NotImplementedError


def movement_table(ledger: Ledger) -> list[str]:
    """The `movement` entries."""
    raise NotImplementedError


def range_table(ledger: Ledger) -> list[str]:
    """The `range` entries of the total and of each scope."""
    raise NotImplementedError


def onset_lines(ledger: Ledger) -> list[str]:
    """The onset, the no-change rates, the run's n and the sentence that an onset is no test."""
    raise NotImplementedError


def split_tables(ledger: Ledger, computed: Computed | None) -> list[str]:
    """Every row of each split, labelled marginal; rows beyond the top come from `computed`."""
    raise NotImplementedError


def reversal_lines(ledger: Ledger) -> list[str]:
    """The reversal line for each dimension whose overall rate moves against every segment."""
    raise NotImplementedError


def funnel_table(ledger: Ledger) -> list[str]:
    """The `funnel` entries."""
    raise NotImplementedError


def retention_tables(ledger: Ledger) -> list[str]:
    """The `retention` entries: cell states and intervals."""
    raise NotImplementedError


def installs_table(ledger: Ledger) -> list[str]:
    """The `installs` entries: the change, the timing and the null rates."""
    raise NotImplementedError


def lifecycle_table(ledger: Ledger) -> list[str]:
    """The `lifecycle` entries of both transitions."""
    raise NotImplementedError


def events_table(ledger: Ledger) -> list[str]:
    """One row per event with its evidence level and the chance count beside it."""
    raise NotImplementedError


def looks_line(ledger: Ledger) -> str:
    """The line `k of m looks exceeded`."""
    raise NotImplementedError


def named_cause_row(ledger: Ledger, gates: Gates) -> list[str]:
    """The cause the brief names: its quote, its resolved event and the fits."""
    raise NotImplementedError


def gate_line(gates: Gates, ev: str, *, final: bool) -> list[str]:
    """The gate line of one event; final prints line 7 as discharged by a recommendation."""
    raise NotImplementedError


def fit_line(ledger: Ledger, gates: Gates, sentence: Sentence) -> str:
    """The fit of a hypothesis's prediction, recomputed from the entries it names."""
    raise NotImplementedError


def support_line(sentence: Sentence, *, fall: bool) -> str:
    """What a run_check expects to see; `fall` says whether the headline fell."""
    raise NotImplementedError


def data_needs_line(check: str, k_weeks: int = K_WEEKS) -> str:
    """The data a run_check needs; 7 * k_weeks is evaluated."""
    raise NotImplementedError


def free_text_notice() -> str:
    """The fixed notice printed beside every free-text product action."""
    raise NotImplementedError


def blocker_line(blocker: Blocker) -> str:
    """The line `- <code>: <text> Clears with: <input>.` that the final text must hold."""
    raise NotImplementedError


def not_shown(gates: Gates) -> list[str]:
    """Every blocker with its clearing input."""
    raise NotImplementedError


def not_supported(dropped: tuple[Dropped, ...]) -> list[str]:
    """The dropped sentences by code and place, never by text."""
    raise NotImplementedError
