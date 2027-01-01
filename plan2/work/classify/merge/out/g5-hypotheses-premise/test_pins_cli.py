"""Pins what the command writes as the origin of a run's answers, which the rest of the suite left
unpinned: only --replay makes it hand-written."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from tests.case_data import file_set
from tests.test_cli import command, run


def test_a_run_that_is_not_a_replay_has_no_replay_origin(
    capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    out = tmp_path / "out"

    assert run(capsys, *command(file_set("A"), out))[0] == 0

    assert json.loads((out / "diagnosis.json").read_text(encoding="utf-8"))["replay_origin"] is None
