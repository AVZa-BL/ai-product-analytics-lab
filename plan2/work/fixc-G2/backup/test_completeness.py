"""The data files hold every example sentence, battery sentence and refused form of the rules.

The counts are typed here, so a row or a form that is dropped from tests/data fails this test.
The rows are the contract's example sentences and the rows that its text asks for (one for each
rule that no example reaches); the forms are the contract's lists, and the `marker_variant` forms
are the first clause of a free-text action in other words, which no list holds.
"""

from __future__ import annotations

from tests.rules_harness import load_rows
from tests.test_each_form import ROWS as FORMS

BATTERY = ("T1", "T3", "X1", "F1w", "S7", "O3", "FT2", "C14", "A1")


def test_the_data_files_hold_every_row_the_battery_and_every_form_that_the_contract_lists() -> None:
    rows = list(load_rows().values())

    found = {
        "rows": len(rows),
        "pass": sum(row["ok"] for row in rows),
        "fail": sum(not row["ok"] for row in rows),
        "battery": sorted(row["battery"] for row in rows if "battery" in row),
        "forms": sum(1 for name in FORMS if not name.startswith("marker_variant:")),
        "marker variants": sum(1 for name in FORMS if name.startswith("marker_variant:")),
    }

    assert found == {
        "rows": 214,
        "pass": 75,
        "fail": 139,
        "battery": sorted(BATTERY),
        "forms": 487,
        "marker variants": 9,
    }
