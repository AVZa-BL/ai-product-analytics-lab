"""Gap tests for `analyst_iv_diagnose.cohorts` (batch t7u-cohorts-1)."""

from pathlib import Path

import pytest

from analyst_iv_diagnose.cli import main
from tests.case_data import DAY_PAIR_FLAGS, file_set
from tests.test_cohorts import LAST_WEEK, THIS_WEEK, WEEK_HEAD


def test_a_week_table_over_a_day_pair_is_a_run_that_reads_no_cohort_of_a_day(
    capsys: pytest.CaptureFixture[str], tmp_path: Path
):
    """7-day cohorts hold no one-day window: the run ends with exit 0, not an internal error."""
    retention = tmp_path / "retention.csv"
    retention.write_text(WEEK_HEAD + LAST_WEEK + THIS_WEEK)
    files = {**file_set("day_pair"), "retention": retention}
    flags = [f"--{role}={files[role]}" for role in ("header", "breakdown", "retention", "players")]
    flags += [f"--{name}={day}" for name, day in DAY_PAIR_FLAGS.items()]

    status = main(["diagnose", "--no-model", *flags, f"--out={tmp_path / 'out'}"])

    assert (status, capsys.readouterr().out) == (0, "")
    assert (tmp_path / "out" / "diagnosis.md").is_file()
