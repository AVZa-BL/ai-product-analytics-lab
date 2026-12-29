"""The order rule of a product action is a property of the draft, not a reading of the data.

On three seeds of the case's files the gate of the iOS release is open and its rival, the
acquisition of new players, is not a fit that clears it: with the change log and no retention table
(set A) it cannot be read, and with the two-week table (set B) the installs fell with the movement,
so the rival fits. In both a holdout of that release is refused until an `investigate` sentence that
reads a source of the rival stands in the report, and the same action passes the rule with it. The
seeds change every figure of the data and none of this, so only the rule of the order is asserted,
never a figure, a count or a state that a seed could move (a gate that closed would refuse the
first holdout for another reason and fail the line above it).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from tests import recipes, rules_harness
from tests.case_data import file_set

SEEDS = (44, 1, 2)
RULES = Path(__file__).parent / "data" / "rules"


def order_problems(row: dict[str, Any]) -> list[str]:
    found = [f"{problem.code} {problem.message}" for problem in rules_harness.run(row)]
    return [line for line in found if line.startswith("D16 condition 7")]


@pytest.mark.parametrize("seed", SEEDS)
@pytest.mark.parametrize(
    ("role_set", "rules", "fixture"),
    [
        pytest.param("A", "reasons.json", "noretention", id="without-the-table"),
        pytest.param("B", "contrast.json", "case", id="with-the-table"),
    ],
)
def test_a_holdout_waits_for_the_investigation_of_its_rival_on_every_seed(
    role_set: str, rules: str, fixture: str, seed: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    rows = json.loads((RULES / rules).read_text())
    holdout = next(
        row for row in rows if row["id"] == "D16-order" and row["ok"] and row["fixture"] == fixture
    )
    made = rules_harness._run(recipes.Data(files=file_set(role_set, seed)))
    monkeypatch.setattr(rules_harness, "fixture", lambda name: made)

    assert order_problems({**holdout, "prior": []}) != []
    assert order_problems(holdout) == []
