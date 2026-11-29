"""The committed release studies (design section 30, section 11): that the files are what the module
makes, and that the figures the rules quote are in them."""

import json
import subprocess
import sys
from pathlib import Path

import pytest
import release_rates_table
import release_simulation as simulation

from referee.release_methods import nearest_cell

ROOT = Path(__file__).resolve().parent.parent
NULL = json.loads((ROOT / "docs/simulations/release_null.json").read_text(encoding="utf-8"))
POWER = json.loads((ROOT / "docs/simulations/release_power.json").read_text(encoding="utf-8"))
REPS = NULL["reps"]
GRID = [c for c in NULL["cells"] if c["drift_per_week"] == 0 and not c["heavy_tail"]]


def test_the_committed_table_is_what_the_generator_makes() -> None:
    made = subprocess.run(
        [sys.executable, str(ROOT / "tests" / "release_rates_table.py")],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    assert (ROOT / "src/referee/release_rates_table.py").read_text(encoding="utf-8") == made
    assert release_rates_table.render(NULL) == made


def test_the_files_hold_the_grid_the_module_makes_in_the_order_it_makes_it() -> None:
    expected = simulation.null_cells(REPS)
    got = [
        (
            c["weeks"],
            c["horizon"],
            c["seasonality"],
            c["ar"],
            c["noise"],
            c["drift_per_week"],
            c["heavy_tail"],
            c["reps"],
        )
        for c in NULL["cells"]
    ]
    assert got == [(a[1], a[2], a[3], a[4], a[5], a[6], a[7], a[8]) for a in expected]
    assert len(GRID) == 162 and REPS == simulation.REPS == 5_000
    assert [(c["noise"], c["truth"], c["size"]) for c in POWER["cells"]] == [
        (cell[1], cell[2], cell[3]) for cell in simulation.power_cells(REPS)
    ]
    assert NULL["seed"] == POWER["seed"] == simulation.STUDY_SEED


def test_a_cell_is_the_same_cell_every_time() -> None:
    args = (7, 8, 14, 0.10, 0.3, 0.15, 0.0, False, 60)
    assert simulation.cell_null(args) == simulation.cell_null(args)
    assert simulation.cell_null(args)["reps"] == 60


def test_the_figures_the_rules_quote_are_in_the_files() -> None:
    """REL-011, REL-012, REL-013 and REL-018 print these (the rule texts and design section 30)."""
    coverage = [c["inside_days"] / c["days"] for c in GRID]
    assert min(coverage) > 0.934 and max(coverage) < 0.954  # within 1.5 points of 95%
    assert max(c["persist_5of7_any"] for c in GRID) / REPS < 0.015  # daily reading, any day
    assert max(c["persist_4of7_any"] for c in GRID) / REPS < 0.036  # the looser candidate
    over = {tol: sum(c[f"shown_{tol}"] / REPS > 0.05 for c in GRID) for tol in (0.03, 0.05, 0.1)}
    assert over == {0.03: 42, 0.05: 27, 0.1: 8}  # cells whose false breach exceeds 5%
    assert 0.017 < min(c["trend_flagged"] for c in GRID) / REPS < 0.018
    assert 0.092 < max(c["trend_flagged"] for c in GRID) / REPS < 0.093
    flat, shifted = NULL["mix"]
    assert (flat["flagged"] / flat["reps"], shifted["flagged"] / shifted["reps"]) == (0.036, 1.0)
    trend = {c["drift_per_week"]: c for c in NULL["cells"] if c["drift_per_week"]}
    assert round(trend[0.01]["inside_days"] / trend[0.01]["days"], 3) == 0.919
    assert 0.11 < trend[0.01]["trend_flagged"] / REPS < 0.12  # a trend of 1% a week, found 11%


def test_the_power_study_reads_a_step_and_a_fade_at_each_look() -> None:
    by = {(c["noise"], c["truth"], c["size"]): c for c in POWER["cells"]}
    big = by[(0.15, "step", 0.2)]
    small = by[(0.15, "step", 0.05)]
    assert big["shown_0.05_day28"] / REPS > 0.95 and small["shown_0.05_day28"] / REPS < 0.1
    fade = by[(0.15, "fade", 0.2)]
    assert fade["shown_0.05_day7"] > fade["shown_0.05_day28"]  # a fading change is seen early


@pytest.mark.parametrize("position", [0, 70, 161])
def test_the_nearest_cell_of_a_series_is_one_of_the_grid(position: int) -> None:
    cell = GRID[position]
    near = nearest_cell(
        cell["weeks"], cell["horizon"], cell["seasonality"], cell["ar"], cell["noise"]
    )
    assert near["band_coverage"] == cell["inside_days"] / cell["days"]
    assert near["shown_3"] == cell["shown_0.03"] / REPS
    assert (near["weeks"], near["horizon"]) == (cell["weeks"], cell["horizon"])


def test_a_series_between_cells_takes_the_nearest_noise_on_a_log_scale() -> None:
    assert nearest_cell(8, 28, 0.1, 0.3, 0.30)["noise_pct"] == 40  # 0.30 is nearer 0.40 than 0.15
    assert nearest_cell(8, 28, 0.1, 0.3, 0.20)["noise_pct"] == 15
    assert nearest_cell(7, 30, 0.1, 0.3, 0.15)["weeks"] == 8  # the closest window, then horizon
    assert nearest_cell(6, 28, 0.1, 0.3, 0.15)["weeks"] in (4, 8)


# --- Re-running cells (-m study): the files are what the code makes -----------------------------


@pytest.mark.study
@pytest.mark.parametrize("index", [0, 53, 100, 161])
def test_a_null_cell_is_made_again_exactly(index: int) -> None:
    args = simulation.null_cells(REPS)[index]
    assert simulation.cell_null(args) == NULL["cells"][index]


@pytest.mark.study
def test_the_misfit_cells_the_mix_cells_and_a_power_cell_are_made_again_exactly() -> None:
    cells = simulation.null_cells(REPS)
    assert simulation.cell_null(cells[-1]) == NULL["cells"][-1]  # heavy tails, sigma 1
    assert simulation.cell_null(cells[-4]) == NULL["cells"][-4]  # a trend of 0.5% a week
    assert [
        simulation.cell_mix((i, shift, REPS // 5)) for i, shift in enumerate((False, True))
    ] == NULL["mix"]
    assert simulation.cell_power(simulation.power_cells(REPS)[5]) == POWER["cells"][5]
