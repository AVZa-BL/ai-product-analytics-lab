"""Two planted causes of a ratio, and a funnel, through the command: what each leaves in
diagnosis.md.

The tables are written here, as the files of a run, and the report is read back as a person reads
it. The tables and the figures of the printed lines are typed by hand, apart from the code; what
each table function prints in full is tested in test_ratio_pipeline.py. Nothing needs a network, a
key or a model.
"""

import pytest

from analyst_iv_diagnose.cli import main
from tests.test_ratio_pipeline import (
    D1,
    FUNNEL_HEADER,
    LATER,
    NESTED,
    RATIO_HEADER,
    REVERSAL,
    WINDOW,
    M,
    funnel_csv,
    ratio_csv,
    row,
)

# iOS loses 20 points of retention and Android gains them, with the same installs on both.
OFFSET = ratio_csv(
    ("platform",),
    [("iOS", 60, 100), ("Android", 40, 100)],
    [("iOS", 40, 100), ("Android", 60, 100)],
)
BLOCKER = (
    f"- reversal: platform: {REVERSAL}. Clears with: none: a reading rule, the splits are marginal."
)

PLANTED = [
    pytest.param(
        OFFSET,
        [
            row(M, WINDOW, "50.00", "50.00", "0.000000"),
            row(
                *["Android", "40", "60", "100", "100", "0", "0.00", "40.00", "60.00"],
                *["0.200000", "0.100000", "50.0", "50.0", "1"],
            ),
            row(
                *["iOS", "60", "40", "100", "100", "0", "0.00", "60.00", "40.00"],
                *["-0.200000", "-0.100000", "50.0", "50.0", "2"],
            ),
            "rate effect (x100 = pp): 0.000000; mix effect (x100 = pp): 0.000000; "
            "reversal: no; entry and exit: none; values beyond the top: 0",
        ],
        False,
        id="two-segments-offset-each-other",
    ),
    pytest.param(
        D1,
        [
            row(M, WINDOW, "37.50", "35.41", "-0.020846"),
            "rate effect (x100 = pp): 0.009053; mix effect (x100 = pp): -0.029900; "
            "reversal: yes; entry and exit: none; values beyond the top: 0",
            REVERSAL,
            BLOCKER,
        ],
        True,
        id="the-total-moves-against-every-segment",
    ),
]


def report(folder, header, table):
    """The status of the command on a header and a breakdown, and the lines of its report."""
    (folder / "header.md").write_text(header)
    (folder / "breakdown.csv").write_text(table)
    out = folder / "out"
    status = main(
        [
            *["diagnose", "--header", str(folder / "header.md")],
            *["--breakdown", str(folder / "breakdown.csv"), "--no-model", "--out", str(out)],
        ]
    )
    written = out / "diagnosis.md"
    return status, written.read_text(encoding="utf-8").splitlines() if written.exists() else []


@pytest.mark.parametrize(("table", "printed", "reversal"), PLANTED)
def test_the_command_prints_what_a_planted_cause_of_a_ratio_leaves_in_the_effects(
    tmp_path, table, printed, reversal
):
    status, lines = report(tmp_path, RATIO_HEADER, table)

    assert status == 0
    assert [line for line in printed if line not in lines] == []
    # the blocker is a line of Not shown, and only a table whose total moves against its segments
    # has it
    assert [line for line in lines if line.startswith("- reversal:")] == (
        [BLOCKER] if reversal else []
    )


def test_the_command_prints_the_contribution_of_each_step_of_a_funnel(tmp_path):
    status, lines = report(tmp_path, FUNNEL_HEADER, funnel_csv(NESTED, LATER))

    assert status == 0
    assert row("Purchase conversion", WINDOW, "15.00", "18.00", "0.030000") in lines
    # the table is the whole of its section, between what moved and what is not shown
    start = lines.index("## Funnel") + 2
    assert lines[start : start + 5] == [
        row("step", "rate base %", "rate current %", "contribution (x100 = pp)"),
        row(*["---"] * 4),
        row("Signup", "60.00", "50.00", "-0.030333"),
        row("Checkout", "50.00", "60.00", "0.030167"),
        row("Purchase", "50.00", "60.00", "0.030167"),
    ]
    headings = [line for line in lines if line.startswith("## ")]
    assert (
        headings.index("## What moved")
        < headings.index("## Funnel")
        < headings.index("## Not shown")
    )
