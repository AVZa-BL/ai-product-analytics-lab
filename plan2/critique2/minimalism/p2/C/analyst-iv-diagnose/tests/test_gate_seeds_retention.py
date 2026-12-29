"""The order rule of a product action on three seeds of the case's files with the two-week table.

With the table (set B) the acquisition rival of the iOS release is read: the installs fell with the
movement, so the rival fits and a holdout is refused until an `investigate` sentence that reads a
source of the rival stands before it, as on set A. The seeds change every figure of the data and
none of this, so only the rule of the order is asserted, never a figure, a count or a state.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from tests import recipes, rules_harness
from tests.case_data import file_set

SEEDS = (44, 1, 2)
ROWS = json.loads((Path(__file__).parent / "data" / "rules" / "contrast.json").read_text())
HOLDOUT = next(
    row for row in ROWS if row["id"] == "D16-order" and row["ok"] and row["fixture"] == "case"
)


def order_problems(row: dict[str, Any]) -> list[str]:
    found = [f"{problem.code} {problem.message}" for problem in rules_harness.run(row)]
    return [line for line in found if line.startswith("D16 condition 7")]


@pytest.mark.parametrize("seed", SEEDS)
def test_a_holdout_waits_for_the_investigation_of_its_rival_on_every_seed_with_the_table(
    seed: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    made = rules_harness._run(recipes.Data(files=file_set("B", seed)))
    monkeypatch.setattr(rules_harness, "fixture", lambda name: made)

    assert order_problems({**HOLDOUT, "prior": []}) != []
    assert order_problems(HOLDOUT) == []
