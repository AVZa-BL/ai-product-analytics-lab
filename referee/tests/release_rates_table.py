"""Make `src/referee/release_rates_table.py` from the committed release studies.

    python tests/release_rates_table.py > src/referee/release_rates_table.py

The release report prints the band's nominal coverage and, beside it, what the studies measured
for the nearest cell of their grid (design section 30, sections 5.2 and 11). The package cannot read
`docs/`, so the rows it quotes are copied into the generated module, one for each null cell of the
grid: the settings (pre weeks, horizon days, weekday amplitude and noise in whole percent, the
AR(1) coefficient in tenths) and counts out of `REPS` series, which are exact. A test runs this
command and fails if the committed module differs.
"""

import json
import sys
from pathlib import Path

SOURCE = "docs/simulations/release_null.json"
COLUMNS = (
    "weeks",
    "horizon",
    "seasonality_pct",
    "ar_tenths",
    "noise_pct",
    "inside_days",
    "days",
    "shown_3",
    "possible_3",
    "shown_5",
    "possible_5",
    "shown_10",
    "possible_10",
    "persistence_5of7_any",
    "trend_flagged",
)


def _row(cell: dict) -> tuple[int, ...]:
    return (
        cell["weeks"],
        cell["horizon"],
        round(cell["seasonality"] * 100),
        round(cell["ar"] * 10),
        round(cell["noise"] * 100),
        cell["inside_days"],
        cell["days"],
        cell["shown_0.03"],
        cell["possible_0.03"],
        cell["shown_0.05"],
        cell["possible_0.05"],
        cell["shown_0.1"],
        cell["possible_0.1"],
        cell["persist_5of7_any"],
        cell["trend_flagged"],
    )


def render(study: dict) -> str:
    rows = [_row(c) for c in study["cells"] if c["drift_per_week"] == 0 and not c["heavy_tail"]]
    lines = [
        '"""Band coverage and false-alarm rates of the release studies. GENERATED: do not edit.',
        "",
        f"Made from {SOURCE} (seed {study['seed']}) by",
        "",
        "    python tests/release_rates_table.py > src/referee/release_rates_table.py",
        "",
        "A test runs that command and fails if this file differs. `referee.release_methods."
        "nearest_cell`",
        'looks a row up. Series are synthetic: a weekday profile with AR(1) Gaussian noise."""',
        "",
        f'SOURCE = "{SOURCE}"',
        f"SEED = {study['seed']}",
        f"REPS = {study['reps']}  # series in a cell: every count below is out of this",
        "",
        "COLUMNS = (",
        *(f'    "{name}",' for name in COLUMNS),
        ")",
        "ROWS = (",
        *(f"    {row!r}," for row in rows),
        ")",
    ]
    return "\n".join(lines) + "\n"


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    sys.stdout.write(render(json.loads((root / SOURCE).read_text(encoding="utf-8"))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
