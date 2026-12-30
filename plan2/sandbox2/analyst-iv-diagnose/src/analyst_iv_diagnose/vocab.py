# Origin: slice 1's vocab.py as its plan tree wrote it (commit d9a6907; not on main): the block
# `analyst-iv/src/analyst_iv/vocab.py`, lines 338 to 359 of
# `analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md`.
# Kept whole.
"""Closed vocabularies shared by modules that cannot import each other.

`figures` and `ledger` are both leaves of the import graph, so the two words they must agree on
live here. Types only, no behaviour.
"""

from __future__ import annotations

from typing import Literal

# Where a ledger entry came from; the order is lowest to highest trust (spec: V3, V4).
Trust = Literal["read-from-image", "parsed", "computed"]
TRUSTS: tuple[Trust, ...] = ("read-from-image", "parsed", "computed")

# How a number is to be read when it is quoted in a sentence; no unit means a plain number.
# percent: written in percent (4.2 for 4.20%). fraction: a proportion, 0.354 quoted as 35.4%.
# pp: the difference of two rates, 0.02267 quoted as 2.27 pp. money: an amount. percentile and
# basis_points: a number a sentence calls a percentile (the 95 percentile) or basis points (25 bps);
# no entry has these units, so they equal no number of an entry, only the same words in a text.
Unit = Literal["percent", "fraction", "pp", "money", "percentile", "basis_points"]
# The units an entry may have.
UNITS: tuple[Unit, ...] = ("percent", "fraction", "pp", "money")
