"""The fixtures of the rules' rows: the case and its eighteen variants.

A data recipe changes the files of the case before a run reads them. A ledger recipe puts entries
into the ledger of another fixture and deletes others, and exists only for the rows of the
verifier: it says what the entries read, not how the data came to give them. A `put` replaces the
entry at its location, in place, or adds one after the last entry; a `remove` that matches no
entry is an error, because a fixture that did not take effect would let a row pass for the wrong
reason. The harness computes the gates again from the ledger that a recipe gives and writes their
`gate` entries again, so a recipe that changes what a gate reads needs no `put` for them.

At the end are the three builders that two test files each would otherwise write twice.
"""

from __future__ import annotations

import atexit
import csv
import io
import shutil
import tempfile
from collections import defaultdict
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field, replace
from datetime import date, timedelta
from pathlib import Path
from typing import Final, Literal

from analyst_iv_diagnose.computed_table import FILE, Computed, label_of
from analyst_iv_diagnose.decompose import analyse
from analyst_iv_diagnose.gates import EventGate
from analyst_iv_diagnose.header import Header
from analyst_iv_diagnose.ledger import Entry, Ledger
from analyst_iv_diagnose.locations import family_of, make, parse
from analyst_iv_diagnose.periods import Windows
from analyst_iv_diagnose.quality import run_checks
from analyst_iv_diagnose.readers.breakdown import read_breakdown
from analyst_iv_diagnose.readers.table import read_table
from analyst_iv_diagnose.vocab import Unit
from tests.case_data import DAY_PAIR_FLAGS, edited, file_set

METRIC: Final = "Daily active players"
IOS: Final = "platform=iOS"


class RecipeError(Exception):
    """A recipe that cannot take effect on the ledger it is given."""


# ---------------------------------------------------------------------------------------- data


@dataclass(frozen=True, kw_only=True)
class Data:
    """The files of a fixture by role, and the flags that give its windows."""

    files: Mapping[str, Path]
    current: str | None = None
    base: str | None = None


def _folder() -> Path:
    folder = Path(tempfile.mkdtemp(prefix="fixture-"))
    atexit.register(shutil.rmtree, folder, ignore_errors=True)
    return folder


def _appended(*lines: str) -> Callable[[str], str]:
    return lambda text: "".join([text.rstrip("\n"), "\n", *(f"{line}\n" for line in lines)])


# The second of the two values of `tier`, a part of every cell of the case. Its daily total over
# the base week is 4,000 and over the current week 3,876, which is a change of -3.10% to the
# hundredth, and a part of the cell that is the balancing one takes what the other cells leave.
_BASE_DAYS: Final = (572, 571, 571, 572, 571, 571, 572)
_CURRENT_DAYS: Final = (554, 554, 554, 554, 554, 553, 553)
_TIER_TWO: Final = {
    **{date(2026, 11, 16) + timedelta(n): total for n, total in enumerate(_BASE_DAYS)},
    **{date(2026, 11, 23) + timedelta(n): total for n, total in enumerate(_CURRENT_DAYS)},
}
_BALANCING_CELL: Final = ("Android", "US")


def _with_tier(text: str) -> str:
    """The breakdown with a third column, `tier`: each cell is cut into the parts `1` and `2`, the
    total row is the total of both, and every dimension still adds up to the total."""
    days: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in csv.DictReader(io.StringIO(text)):
        days[row["period"]].append(row)
    out = io.StringIO()
    table = csv.writer(out, lineterminator="\n")
    table.writerow(["period", "platform", "country", "tier", "value"])
    for day, rows in days.items():
        cells = [row for row in rows if row["platform"] != "(total)"]
        two = {(row["platform"], row["country"]): round(int(row["value"]) / 10) for row in cells}
        if (target := _TIER_TWO.get(date.fromisoformat(day))) is not None:
            others = sum(part for cell, part in two.items() if cell != _BALANCING_CELL)
            two[_BALANCING_CELL] = target - others
        for row in rows:
            if row["platform"] == "(total)":
                table.writerow([day, "(total)", "(total)", "(total)", row["value"]])
                continue
            part = two[(row["platform"], row["country"])]
            for tier, value in (("1", int(row["value"]) - part), ("2", part)):
                table.writerow([day, row["platform"], row["country"], tier, value])
    return out.getvalue()


def _partial_failed() -> Data:
    header = _appended("data_through: 2026-11-29 14:00")
    return Data(files=edited(file_set("B"), "header", header, _folder()))


def _noretention() -> Data:
    skipped = ("retention", "players")
    return Data(files={r: p for r, p in file_set("B").items() if r not in skipped})


def _tier() -> Data:
    return Data(files=edited(file_set("B"), "breakdown", _with_tier, _folder()))


def _daypair() -> Data:
    return Data(files=file_set("day_pair"), **DAY_PAIR_FLAGS)


def _retention6w() -> Data:
    return Data(files={**file_set("B"), "retention": file_set("C")["retention"]})


def _named_marker() -> Data:
    """The case without retention, where ev5 is named `iOS 3.4 to improve onboarding`: a name that
    holds a purpose marker."""

    def renamed(text: str) -> str:
        return text.replace("iOS 3.4: new tutorial", "iOS 3.4 to improve onboarding: new tutorial")

    return Data(files=edited(_noretention().files, "changelog", renamed, _folder()))


PAUSE: Final = (
    "2026-11-23,,campaign,platform=iOS,,"
    "iOS paid acquisition pause: iOS paid user acquisition paused"
)


def _campaign_logged() -> Data:
    return Data(files=edited(file_set("B"), "changelog", _appended(PAUSE), _folder()))


def _lag_one() -> Data:
    """A retention lag of one day: every cell of the case is complete but within the lag of the last
    complete day, so it is provisional and no look compares two of them."""

    def header(text: str) -> str:
        return text.replace("retention.lag_days: 0", "retention.lag_days: 1")

    return Data(files=edited(file_set("B"), "header", header, _folder()))


DATA: Final[Mapping[str, Callable[[], Data]]] = {
    "partial_failed": _partial_failed,
    "noretention": _noretention,
    "tier": _tier,
    "daypair": _daypair,
    "retention6w": _retention6w,
    "campaign_logged": _campaign_logged,
    "named_marker": _named_marker,
    "lag1": _lag_one,
}

# ---------------------------------------------------------------------------------------- ledger


@dataclass(frozen=True, kw_only=True)
class Where:
    """The entries a `remove` deletes: of these families, of this segment, with these statistics.
    Every key that is given must hold."""

    families: tuple[str, ...] | None = None
    seg: str | None = None
    stats: tuple[str, ...] | None = None

    def matches(self, location: str) -> bool:
        if family_of(location) is None:  # an entry of a sender's file
            return False
        found = parse(location)
        return (
            (self.families is None or found.kind in self.families)
            and (self.seg is None or found.keys.get("seg") == self.seg)
            and (self.stats is None or found.keys.get("stat") in self.stats)
        )


@dataclass(frozen=True, kw_only=True)
class Put:
    """An entry as the recipe says it: where it is, what it reads, its number and its unit."""

    location: str
    text: str
    value: float | None = None
    unit: Unit | None = None


@dataclass(frozen=True, kw_only=True)
class LedgerRecipe:
    """What a ledger fixture does to the ledger of another fixture (the case, unless it says), and
    the headline of the header that the gates read it under (that of the other fixture, unless it
    says)."""

    base: str = "case"
    put: tuple[Put, ...] = ()
    remove: tuple[Where, ...] = field(default_factory=tuple)
    headline: Literal["breakdown", "retention"] | None = None


def _range(stat: str, text: str, value: float | None = None) -> Put:
    location = make("range", metric=METRIC, win="W1", seg="all", stat=stat)
    return Put(location=location, text=text, value=value)


def _installs(stat: str, text: str, value: float | None = None, unit: Unit | None = None) -> Put:
    location = make("installs", win="W1", dim="platform", seg=IOS, stat=stat)
    return Put(location=location, text=text, value=value, unit=unit)


def _check(name: str, stat: str, text: str, value: float | None = None) -> Put:
    return Put(location=make("check", name=name, stat=stat), text=text, value=value)


def _no_installs_below(*, seg: str | None = None) -> Where:
    return Where(families=("installs",), seg=seg, stats=("first_day_below_base", "days_below_base"))


def _installs_rose_by(current: str, change_pct: str, percent: float) -> LedgerRecipe:
    return LedgerRecipe(
        put=(
            _installs("current", current, float(current)),
            _installs("change_pct", change_pct, percent, "percent"),
            _installs("first_day_below_base", "none"),
            _installs("days_below_base", "0", 0.0),
        )
    )


def _movement(stat: str, text: str, value: float, unit: Unit | None = None) -> Put:
    location = make("movement", metric=METRIC, win="W1", seg="all", stat=stat)
    return Put(location=location, text=text, value=value, unit=unit)


_NOT_CHECKABLE: Final = "not_checkable: {}; checkable with: {}"

LEDGER: Final[Mapping[str, LedgerRecipe]] = {
    "short": LedgerRecipe(put=(_range("n", "4", 4.0), _range("p_min", "0.2000", 0.2))),
    "tiny": LedgerRecipe(
        put=(
            _range("n", "2", 2.0),
            _range("p_min", "0.3333", 0.3333),
            _range("position", "cannot_be_judged"),
            _range("onset", "none"),
        )
    ),
    "within": LedgerRecipe(put=(_range("position", "within"),)),
    "lean": LedgerRecipe(
        put=(
            _check(
                "parts_sum_to_total",
                "state",
                _NOT_CHECKABLE.format("no (total) row", "a (total) row"),
            ),
            _check(
                "players_tie_out",
                "state",
                _NOT_CHECKABLE.format("no players file", "a players file"),
            ),
            _check("(all)", "n_passed", "2", 2.0),
            _check("(all)", "n_not_checkable", "5", 5.0),
        )
    ),
    "ratio": LedgerRecipe(
        base="retention6w",
        remove=(Where(families=("relation", "candidates")),),
        headline="retention",
    ),
    "weekcohorts": LedgerRecipe(
        remove=(
            Where(
                families=("installs",),
                stats=("first_day_below_base", "days_below_base", "installs_onset"),
            ),
        )
    ),
    "noinstalls": LedgerRecipe(remove=(Where(families=("installs",)),)),
    "installs_up": _installs_rose_by("4570", "15.00", 15.0),
    "installs_small": _installs_rose_by("4133", "4.00", 4.0),
    "rise": LedgerRecipe(
        put=(
            _movement("change", "454.3", 454.3),
            _movement("change_pct", "7.99", 7.99, "percent"),
            _installs("change_pct", "49.40", 49.4, "percent"),
            _installs("first_day_above_base", "2026-11-23"),
            _installs("days_above_base", "7", 7.0),
        ),
        remove=(_no_installs_below(seg=IOS),),
    ),
}


def apply(ledger: Ledger, recipe: LedgerRecipe, *, windows: Windows) -> Ledger:
    """The ledger of the recipe: its entries put, the entries it removes deleted, and the ids
    numbered again from E1 in the order that is left."""
    rows = list(ledger)
    for put in recipe.put:
        at = next((n for n, entry in enumerate(rows) if entry.location == put.location), None)
        if at is not None:  # the entry keeps its label, its place and its trust
            rows[at] = replace(rows[at], text=put.text, value=put.value, unit=put.unit)
            continue
        rows.append(
            Entry(
                id="",
                label=label_of(put.location),
                text=put.text,
                value=put.value,
                unit=put.unit,
                file=FILE,
                location=put.location,
                trust="computed",
            )
        )
    for where in recipe.remove:
        kept = [entry for entry in rows if not where.matches(entry.location)]
        if len(kept) == len(rows):
            raise RecipeError(f"the recipe removes {where}, and the ledger holds no such entry")
        rows = kept
    return Ledger(replace(entry, id=f"E{number}") for number, entry in enumerate(rows, start=1))


# ------------------------------------------------------------------------------------- builders


def case_computed(header: Header, windows: Windows) -> Computed:
    """The case's breakdown through the checks and the arithmetic of the run."""
    path = file_set("A")["breakdown"]
    data = read_breakdown(read_table(path.name, path.read_bytes()), header)
    analysis = analyse(data, windows, header)
    return Computed(
        header=header,
        windows=windows,
        checks=run_checks(header, windows, data),
        movements=(analysis.movement,),
        additive=analysis.additive,
    )


def two_weeks(columns: str, base: Mapping[str, object], current: Mapping[str, object]) -> str:
    """A breakdown of the case's two weeks, one period each: a cell is its dimension values joined
    by commas."""
    lines = [f"period,{columns},value"]
    for period, cells in (("2026-W47", base), ("2026-W48", current)):
        lines += [f"{period},{cell},{value}" for cell, value in cells.items()]
    return "\n".join(lines) + "\n"


def event_gate(ev: str, state: str) -> EventGate:
    """The gate of an event that says only its state: no condition, rival, fit or unread check."""
    return EventGate(
        ev=ev,
        conditions=(),
        state=state,
        open=state == "open",
        rivals=(),
        fits=(),
        unread=(),
        line=f"{ev} gate line: {state}",
    )
