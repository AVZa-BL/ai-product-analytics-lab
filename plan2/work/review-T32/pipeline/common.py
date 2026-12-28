"""Helpers of the pipeline probes: run the command on files under the probe folder."""

from __future__ import annotations

import contextlib
import io
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).parent
CASE = HERE / "case44"
RUNS = HERE / "runs"
sys.dont_write_bytecode = True

from analyst_iv_diagnose.cli import main  # noqa: E402


def variant(name: str, **files: str | None) -> dict[str, Path]:
    """A folder `name` that holds the case files, with some replaced by the given text (None drops
    the role). Returns role -> path."""
    folder = HERE / "variants" / name
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    paths = {}
    for role, file in (
        ("header", "header.md"),
        ("brief", "brief.md"),
        ("breakdown", "breakdown.csv"),
        ("changelog", "changelog.csv"),
        ("retention", "retention.csv"),
        ("players", "players.csv"),
    ):
        if role in files:
            if files[role] is None:
                continue
            (folder / file).write_text(files[role])
        else:
            (folder / file).write_bytes((CASE / file).read_bytes())
        paths[role] = folder / file
    return paths


def run(
    name: str,
    paths: dict[str, Path],
    *roles: str,
    flags: list[str] | None = None,
    replay: Path | None = None,
    no_model: bool = True,
) -> tuple[int, str, str, str]:
    """Run the command with the given roles; returns (exit, stderr, report.md, report.json)."""
    out = RUNS / name
    if out.exists():
        shutil.rmtree(out)
    argv = ["diagnose", "--out", str(out)]
    for role in roles:
        argv += [f"--{role}", str(paths[role])]
    argv += flags or []
    if replay is not None:
        argv += ["--replay", str(replay)]
    elif no_model:
        argv += ["--no-model"]
    err = io.StringIO()
    with contextlib.redirect_stderr(err):
        code = main(argv)
    md = (out / "diagnosis.md").read_text() if (out / "diagnosis.md").exists() else ""
    js = (out / "diagnosis.json").read_text() if (out / "diagnosis.json").exists() else ""
    return code, err.getvalue(), md, js


def section(md: str, title: str) -> str:
    lines = md.split("\n")
    out, on = [], False
    for line in lines:
        if line.startswith("## "):
            on = line == f"## {title}"
            continue
        if on:
            out.append(line)
    return "\n".join(out).strip()


def ledger_of(js: str) -> list[dict]:
    return json.loads(js)["ledger"]
