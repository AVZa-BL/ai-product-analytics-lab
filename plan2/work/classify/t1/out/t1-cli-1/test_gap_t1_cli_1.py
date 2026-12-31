"""The origin of a run's answers, as the command writes it: only --replay makes it hand-written."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from analyst_iv_diagnose import cli
from analyst_iv_diagnose.cli import main
from tests.case_data import edited, file_set


@pytest.mark.parametrize("live", [False, True], ids=["no-model", "live-model"])
def test_a_run_that_is_not_a_replay_has_no_replay_origin(
    capsys: pytest.CaptureFixture[str], tmp_path: Path, monkeypatch: pytest.MonkeyPatch, live: bool
) -> None:
    """Without --replay, diagnosis.json says null: a live run is not "hand-written"."""
    files = file_set("A")
    if live:  # a header with no as_of stops the run for answers before any model step is asked
        drop_as_of = lambda text: "".join(  # noqa: E731
            line for line in text.splitlines(keepends=True) if not line.startswith("as_of:")
        )
        files = edited(files, "header", drop_as_of, tmp_path)
        monkeypatch.setattr(cli, "AnthropicProposer", lambda *, model: object())
    out = tmp_path / "out"
    argv = ["diagnose", "--header", str(files["header"]), "--breakdown", str(files["breakdown"])]
    argv += ["--out", str(out)] + ([] if live else ["--no-model"])

    status = main(argv)
    capsys.readouterr()

    assert status == (5 if live else 0)
    assert json.loads((out / "diagnosis.json").read_text(encoding="utf-8"))["replay_origin"] is None
