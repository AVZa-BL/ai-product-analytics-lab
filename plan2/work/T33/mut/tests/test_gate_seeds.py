"""The order rule of a product action is a property of the draft, not a reading of the data.

On three seeds of the case's files (set A: the change log and no retention table) the gate of the
iOS release is open and its rival, the acquisition of new players, cannot be read. A holdout of
that release is refused until an `investigate` sentence that reads a source of the rival stands
in the report, and the same action passes the rule with it. The seeds change every figure of the
data and none of this, so only the rule of the order is asserted, never a figure, a count or a
state that a seed could move (a gate that closed would refuse the first holdout for another
reason and fail the line above it).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from tests import recipes, rules_harness
from tests.case_data import file_set

SEEDS = (44, 1, 2)
ROWS = json.loads((Path(__file__).parent / "data" / "rules" / "reasons.json").read_text())
HOLDOUT = next(row for row in ROWS if row["id"] == "D16-order" and row["ok"])


def order_problems(row: dict[str, Any]) -> list[str]:
    found = [f"{problem.code} {problem.message}" for problem in rules_harness.run(row)]
    return [line for line in found if line.startswith("D16 condition 7")]


@pytest.mark.parametrize("seed", SEEDS)
def test_a_holdout_waits_for_the_investigation_of_its_rival_on_every_seed(
    seed: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    files = recipes.Data(files=file_set("A", seed))
    made = rules_harness._run(files)
    monkeypatch.setattr(rules_harness, "fixture", lambda name: made)

    assert order_problems({**HOLDOUT, "prior": []}) != []
    assert order_problems(HOLDOUT) == []
