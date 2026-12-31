"""The reversal form of D10 (`although the rate rose in both <noun>`) names what it lacks.

The rows of tests/data/rules fail the form on its effects and its rate terms; here is the form that
cites everything but one entry, the overall change or the reversal entry, which no row leaves out.
"""

from __future__ import annotations

import pytest

from tests.rules_harness import load_rows, refusal, run

PASS = next(row for name, row in load_rows().items() if name.endswith("D10-reversal-pass"))


@pytest.mark.parametrize(
    ("stat", "lacks"),
    [
        ("change_pp", "the overall change (movement change_pp)"),
        ("reversal", "the reversal entry"),
    ],
)
def test_the_reversal_form_that_does_not_cite_the_overall_change_or_the_reversal_entry_is_refused(
    stat: str, lacks: str
) -> None:
    row = {
        **PASS,
        "ok": False,
        "why": f"D10 reversal form: the form cites {lacks}",
        "cites": [cite for cite in PASS["cites"] if f'stat="{stat}"' not in cite],
    }

    assert refusal(row, run(row)) is None
