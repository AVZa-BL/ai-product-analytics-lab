"""A small synthetic A/B export that Referee reads as clean, written with the standard library only.

The draws come from `random.Random.random()` and nothing else, which Python keeps the same for a
seed, so the bytes are the same on every machine and nothing generated is committed. One generator
writes four exports: 800 players assigned over 21 days, 560 players assigned over 14 days or over
28 days (the 28-day export has the 14-day export's players, arms and purchases, with the assignment
times spread twice as far), or 600 players assigned over 5 days. Players buy within 7 days at a
rate of 0.20 in control and 0.32 in variant_b.

Two options change the files for the rows that need a fault in the data. `covariate_shift` adds a
column `pre_spend` to the outcomes file, drawn the same way in both arms and then raised by that
much in variant_b (0.0 gives a covariate that is balanced between the arms). `week_two_drift`
leaves two of every three variant_b players assigned in the second week out of every file, so that
the arms are about the same size over the test and not in that week.

Run it as a script to look at the files: python tests/clean_export.py DIR [14|28]
"""

from __future__ import annotations

import csv
import random
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

SEED = 20261127
EXPERIMENT_ID = "clean_test_2026_11"  # on every row of the export and the id of the spec
START = datetime(2026, 4, 11, tzinfo=UTC)
PLAYERS = {21: 800, 14: 560, 28: 560, 5: 600}  # days of assignment -> players
PURCHASE_RATE = {"control": 0.20, "variant_b": 0.32}
DAY = 86_400
COVARIATE = "pre_spend"  # the column that `covariate_shift` adds to the outcomes file


def _stamp(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def write_export(
    directory: str | Path,
    *,
    days: int = 21,
    covariate_shift: float | None = None,
    week_two_drift: bool = False,
) -> None:
    """Write the three CSV files of the contract into `directory` (made if it is missing)."""
    players = PLAYERS[days]
    rnd = random.Random(SEED)
    # Exactly equal arms, in a random order: the arm of each player is its rank on a random key.
    arms = [""] * players
    for rank, player in enumerate(sorted(range(players), key=lambda _: rnd.random())):
        arms[player] = "control" if rank < players // 2 else "variant_b"
    assigned = sorted(
        START + timedelta(seconds=int(rnd.random() * days * DAY)) for _ in range(players)
    )
    spend = random.Random(SEED + 1)  # a stream of its own, so the other columns keep their bytes
    assignments, exposures, outcomes = [], [], []
    for player in range(players):
        player_id = f"player_{player:05d}"
        seen = assigned[player] + timedelta(seconds=30 + int(rnd.random() * (20 * 60 - 30)))
        first_purchase = ""
        if bought := rnd.random() < PURCHASE_RATE[arms[player]]:
            delay = timedelta(seconds=3600 + int(rnd.random() * (6 * DAY - 3600)))
            first_purchase = _stamp(seen + delay)
        row = [EXPERIMENT_ID, player_id, int(bought), first_purchase]
        if covariate_shift is not None:  # about normal, mean 10 and standard deviation 2
            level = 10 + 2 * (sum(spend.random() for _ in range(12)) - 6)
            row.append(f"{level + (covariate_shift if arms[player] == 'variant_b' else 0):.3f}")
        week = (assigned[player] - START).days // 7
        if week_two_drift and arms[player] == "variant_b" and week == 1 and player % 3:
            continue
        assignments.append([EXPERIMENT_ID, player_id, arms[player], _stamp(assigned[player]), 1])
        exposures.append([EXPERIMENT_ID, player_id, _stamp(seen), 1])
        outcomes.append(row)
    folder = Path(directory)
    folder.mkdir(parents=True, exist_ok=True)
    for name, header, rows in (
        (
            "experiment_assignments.csv",
            ["experiment_id", "player_id", "arm", "assigned_at_utc", "arm_config_version"],
            assignments,
        ),
        (
            "experiment_exposures.csv",
            ["experiment_id", "player_id", "exposed_at_utc", "arm_config_version"],
            exposures,
        ),
        (
            "experiment_outcomes.csv",
            ["experiment_id", "player_id", "purchases_7d", "first_purchase_at_utc"]
            + ([COVARIATE] if covariate_shift is not None else []),
            outcomes,
        ),
    ):
        with (folder / name).open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(header)
            writer.writerows(rows)


def clean_spec() -> dict[str, Any]:
    """A fresh spec dict for these exports: 21 days, 39 players a day, +60% on a 20% rate."""
    return {
        "referee_spec_version": 1,
        "id": EXPERIMENT_ID,
        "title": "A clean synthetic offer test",
        "owner": "analytics",
        "hypothesis": {
            "null": "The variant does not change the 7-day purchase rate.",
            "alternative": "The variant raises the 7-day purchase rate.",
            "direction": "increase",
        },
        "population": {
            "randomization_unit": "player",
            "analysis_unit": "player",
            "eligibility": "Players who open the offer page.",
            "daily_eligible_units": 39,
            "exposure_trigger": "offer_page_view",
            "exposure_timing": "pre_treatment",
            "interference": "none_expected",
            "kind": "new_users",
        },
        "arms": [
            {"name": "control", "allocation": 0.5, "is_control": True},
            {"name": "variant_b", "allocation": 0.5},
        ],
        "primary_metric": {"name": "purchased_7d", "kind": "binary", "baseline": 0.20},
        "guardrails": [],
        "design": {
            "mde_relative": 0.6,
            "alpha": 0.05,
            "power": 0.8,
            "sided": "two_sided",
            "planned_duration_days": 21,
            "min_duration_days": 14,
        },
        "procedure": {
            "stopping_rule": "fixed_horizon",
            "srm_check_cadence": "daily",
            "bucketing_salt": "clean_test_2026_11",
        },
    }


if __name__ == "__main__":
    arguments = sys.argv[1:]
    if len(arguments) not in (1, 2) or arguments[1:] not in ([], ["14"], ["28"]):
        sys.exit("usage: python tests/clean_export.py DIR [14|28]")
    write_export(arguments[0], days=int(arguments[1]) if arguments[1:] else 21)
