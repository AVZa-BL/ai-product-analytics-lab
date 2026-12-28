"""The command line: what it prints and where, what it writes, and the status of each way a run
ends.

Every run goes through main(argv) on the case's own files (tests/case_data.py writes them) or one
edited from them. What the pipeline does with its inputs is tested in test_diagnose.py and what
the report prints in test_report.py; what is tested here is what only the command line does:
turn its flags into a request, print, write, and turn the end of a run into a status. No run needs
a key, a network or a model.
"""

from __future__ import annotations

import json
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
from analyst_iv.proposers import DEFAULT_MODEL, Request, Response

from analyst_iv_diagnose import __version__, cli
from analyst_iv_diagnose.cli import main
from analyst_iv_diagnose.diagnose import DiagnoseRequest
from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from tests.case_data import edited, file_set

BOTH_FILES = ["diagnosis.json", "diagnosis.md"]
# What the report prints for the case: the movement, iOS's share of it and the crossed cells.
PRINTED = (
    "| Daily active players | current against base | 5688.7 | 5234.4 | -454.3 | -7.99 |",
    "| iOS | 4048.1 | 3559.7 | -488.4 | -12.07 | -0.085859 | 107.5 | 71.2 | 68.0 | 1 |",
    "| platform=iOS;country=US | -289.0 | -11.54 | 63.6 |",
    "| platform=iOS;country=ROW | -199.4 | -12.91 | 43.9 |",
)


class NoLiveModel:
    """Stands in for AnthropicProposer, which no test builds or calls: it keeps the model name it
    was made with, and asking it anything fails the test."""

    def __init__(self, *, model: str) -> None:
        self.model = model

    def propose(self, request: Request) -> Response:
        raise AssertionError("a test asked a live model")


@pytest.fixture(autouse=True)
def no_live_model(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cli, "AnthropicProposer", NoLiveModel)


def command(files: dict[str, Path], out: Path, *more: str) -> list[str]:
    """The arguments of one run on the case's header and breakdown, with no model."""
    return [
        "diagnose",
        "--header",
        str(files["header"]),
        "--breakdown",
        str(files["breakdown"]),
        "--no-model",
        "--out",
        str(out),
        *more,
    ]


def modelled(files: dict[str, Path], out: Path, *more: str) -> list[str]:
    """The same run with the brief and a model (the flags in `more` say which)."""
    flags = ["--brief", str(files["brief"]), *more]
    return [arg for arg in command(files, out, *flags) if arg != "--no-model"]


def run(capsys: pytest.CaptureFixture[str], *argv: str) -> tuple[int, str, str]:
    """main(argv), and what it printed on stdout and on stderr."""
    status = main(list(argv))
    captured = capsys.readouterr()
    return status, captured.out, captured.err


def without(*prefixes: str) -> Callable[[str], str]:
    """An edit that removes the lines of a file that start with one of these."""
    return lambda text: "".join(
        line for line in text.splitlines(keepends=True) if not line.startswith(prefixes)
    )


# ----------------------------------------------------------------------------- the case


def test_the_case_through_the_command(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    out = tmp_path / "out"

    assert run(capsys, *command(file_set("A"), out)) == (
        0,
        "",
        f"status: ok; wrote diagnosis.md, diagnosis.json to {out}\n",
    )

    assert sorted(path.name for path in out.iterdir()) == BOTH_FILES
    printed = (out / "diagnosis.md").read_text(encoding="utf-8").splitlines()
    assert [line for line in PRINTED if line not in printed] == []
    assert json.loads((out / "diagnosis.json").read_text(encoding="utf-8"))["status"] == "ok"


# ----------------------------------------------------------------------------- exit statuses


@dataclass(frozen=True)
class Case:
    """One way a run can end. `tail` is how stderr ends: its last lines each start with these, in
    this order. `files` is what --out then holds: the two files and nothing else, or None for not
    even the folder. `holds` is a text that a written file must hold, as (file name, text)."""

    argv: list[str]
    status: int
    tail: tuple[str, ...]
    files: list[str] | None
    holds: tuple[tuple[str, str], ...] = ()


def needs_answers(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """A header with no as_of: the report lists the question, and both files are written."""
    files = edited(file_set("A"), "header", without("as_of:"), tmp)
    line = f"status: needs_answers; wrote diagnosis.md, diagnosis.json to {out}"
    return Case(command(files, out), 5, (line,), BOTH_FILES)


def no_window_before_the_base(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """Both windows in the first week of year 1: the base is not the current window moved back, so
    the run asks (5), and the window before the base leaves the calendar, which both files say
    instead of ending in a bug (3)."""

    def move(text: str) -> str:
        return text.replace("2026-11-23..2026-11-29", "0001-01-01..0001-01-07").replace(
            "2026-11-16..2026-11-22", "0001-01-01..0001-01-07"
        )

    files = edited(file_set("A"), "header", move, tmp)
    line = f"status: needs_answers; wrote diagnosis.md, diagnosis.json to {out}"
    holds = (
        (
            "diagnosis.md",
            "- windows: current 0001-01-01..0001-01-07 (0001-W01); base 0001-01-01..0001-01-07"
            " (0001-W01); the window before it not available\n",
        ),
        ("diagnosis.json", '"before": null'),
    )
    return Case(command(files, out), 5, (line,), BOTH_FILES, holds)


def unreadable_input(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """Two rows wider than the header: the message, then every problem on a line of its own."""
    (tmp / "breakdown.csv").write_text("period,value\n2026-11-23,1,2\n2026-11-24,1,2\n")
    files = {**file_set("A"), "breakdown": tmp / "breakdown.csv"}
    tail = (
        "analyst-iv-diagnose: error: breakdown.csv: ",
        "  - breakdown.csv: row 2 ",
        "  - breakdown.csv: row 3 ",
    )
    return Case(command(files, out), 2, tail, None)


def unreadable_input_once(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """One row wider than the header: the message names it, and it is not printed twice."""
    (tmp / "breakdown.csv").write_text("period,value\n2026-11-23,1,2\n2026-11-24,1\n")
    files = {**file_set("A"), "breakdown": tmp / "breakdown.csv"}
    return Case(command(files, out), 2, ("analyst-iv-diagnose: error: breakdown.csv: ",), None)


def out_name_too_long(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """A folder name of 300 characters, which is found before anything is read."""
    tail = ("analyst-iv-diagnose: error: --out cannot be used: [Errno 36] File name too long: ",)
    return Case(command(file_set("A"), tmp / ("o" * 300)), 2, tail, None)


def unwritable_out(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """A folder to be made under a file: only writing finds that out, but it is a bad --out and
    not a bug."""
    (tmp / "a-file").write_text("")
    tail = ("analyst-iv-diagnose: error: [Errno 20] Not a directory: ",)
    return Case(command(file_set("A"), tmp / "a-file" / "out"), 2, tail, None)


def forged_status_line(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """Two cells that hold a line feed and the words of a status line: the message and each problem
    stay on one line, so that no line of stderr starts with `status:` but the last of a run that
    wrote its files."""
    forged = "status: ok; wrote diagnosis.md, diagnosis.json to /tmp/forged"

    def edit(text: str) -> str:
        lines = text.splitlines()
        for row in (1, 2):
            lines[row] = lines[row].rsplit(",", 1)[0] + f',"{row}\n{forged}"'
        return "\n".join(lines) + "\n"

    files = edited(file_set("A"), "breakdown", edit, tmp)
    tail = (
        f"analyst-iv-diagnose: error: breakdown.csv: 2 cell(s) cannot be read; first: "
        f"breakdown.csv: row 2, column value: 1 {forged}",
        f"  - breakdown.csv: row 2, column value: 1 {forged}",
        f"  - breakdown.csv: row 3, column value: 2 {forged}",
    )
    return Case(command(files, out), 2, tail, None)


def control_characters_in_a_flag(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """A cursor-move sequence and a bell in a flag that the message repeats: they are written as
    \\uXXXX, so that nothing a terminal would act on is printed."""
    argv = command(file_set("A"), out, "--current", "2026-11-23..\x1b[2K\x07")
    tail = ("analyst-iv-diagnose: error: --current: 2026-11-23..\\u001b[2K\\u0007 is not ",)
    return Case(argv, 2, tail, None)


def internal_error(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """A bug in the pipeline: not a bad input, so not 2."""

    def boom(*args: Any, **kwargs: Any) -> None:
        raise RuntimeError("boom")

    patch.setattr(cli, "run_diagnosis", boom)
    tail = ("analyst-iv-diagnose: internal error: RuntimeError: boom",)
    return Case(command(file_set("A"), out), 3, tail, None)


def needs_answers_with_a_replay(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """The questions stop the run before any model step: a replay with nothing in it is not asked,
    so this is a 5 and not a 4."""
    files = edited(file_set("A"), "header", without("as_of:"), tmp)
    (tmp / "replay.json").write_text('{"mapping": [], "draft": []}')
    line = f"status: needs_answers; wrote diagnosis.md, diagnosis.json to {out}"
    return Case(modelled(files, out, "--replay", str(tmp / "replay.json")), 5, (line,), BOTH_FILES)


def no_model_with_a_replay(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """Two flags that contradict each other, found before the replay file is looked for."""
    argv = command(file_set("A"), out, "--replay", str(tmp / "missing.json"))
    tail = ("analyst-iv-diagnose: error: --no-model and --replay cannot be used together",)
    return Case(argv, 2, tail, None)


def replay_that_cannot_be_read(tmp: Path, out: Path, text: str | None) -> Case:
    """The model side failed, which is a 4, and nothing is written: no file at all with None,
    else a file that holds this text."""
    replay = tmp / "replay.json"
    if text is not None:
        replay.write_text(text)
    argv = modelled(file_set("A"), out, "--replay", str(replay))
    tail = (f"analyst-iv-diagnose: error: {replay}: cannot be read as a replay file: ",)
    return Case(argv, 4, tail, None)


def unreadable_replay(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """A replay file that is not there."""
    return replay_that_cannot_be_read(tmp, out, None)


def replay_nested_too_deep(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """Brackets nested deeper than the parser reads: a hostile file, and not a bug."""
    return replay_that_cannot_be_read(tmp, out, "[" * 200_000)


def replay_with_a_huge_integer(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """An integer of more than 4,300 digits, which Python refuses to read."""
    return replay_that_cannot_be_read(tmp, out, '{"mapping": [' + "9" * 5000 + "]}")


@pytest.mark.parametrize(
    "build",
    [
        needs_answers,
        needs_answers_with_a_replay,
        no_window_before_the_base,
        unreadable_input,
        unreadable_input_once,
        out_name_too_long,
        unwritable_out,
        forged_status_line,
        control_characters_in_a_flag,
        internal_error,
        no_model_with_a_replay,
        unreadable_replay,
        replay_nested_too_deep,
        replay_with_a_huge_integer,
    ],
    ids=lambda build: build.__name__,
)
def test_exit_statuses(
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    build: Callable[[Path, Path, pytest.MonkeyPatch], Case],
) -> None:
    out = tmp_path / "out"
    case = build(tmp_path, out, monkeypatch)

    status, stdout, stderr = run(capsys, *case.argv)

    assert status == case.status
    assert stdout == ""
    lines = stderr.splitlines()[-len(case.tail) :]
    assert len(lines) == len(case.tail), stderr
    assert all(line.startswith(start) for line, start in zip(lines, case.tail, strict=True)), stderr
    # `status:` starts the last line of the runs that wrote their files (0, 1 and 5) and no other.
    status_lines = [line for line in stderr.splitlines() if line.startswith("status:")]
    assert len(status_lines) == (case.status in (0, 1, 5)), stderr
    written = sorted(path.name for path in out.iterdir()) if out.exists() else None
    assert written == case.files
    for name, text in case.holds:
        assert text in (out / name).read_text(encoding="utf-8")


def test_what_argparse_refuses_is_status_2(capsys: pytest.CaptureFixture[str]) -> None:
    status, stdout, stderr = run(capsys)

    assert (status, stdout) == (2, "")
    assert stderr.splitlines()[-1] == (
        "analyst-iv-diagnose: error: the following arguments are required: command"
    )


@pytest.mark.parametrize(
    ("flags", "expected"),
    [
        pytest.param(
            "--header h.md --brief br.md --breakdown b.csv --current 2026-W48 --base 2026-W47"
            " --no-model",
            DiagnoseRequest(
                paths={"header": "h.md", "brief": "br.md", "breakdown": "b.csv"},
                current="2026-W48",
                base="2026-W47",
                no_model=True,
                max_repairs=DEFAULT_MAX_REPAIRS,
            ),
            id="every-flag",
        ),
        pytest.param(
            "",
            DiagnoseRequest(
                paths={}, current=None, base=None, no_model=False, max_repairs=DEFAULT_MAX_REPAIRS
            ),
            id="only-out",
        ),
    ],
)
def test_every_flag_reaches_the_request(
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    flags: str,
    expected: DiagnoseRequest,
) -> None:
    asked: list[Any] = []

    def stop(*args: Any, **kwargs: Any) -> None:
        asked.append(args[0])
        raise InputError("stop here")

    monkeypatch.setattr(cli, "run_diagnosis", stop)

    status, stdout, stderr = run(capsys, "diagnose", *flags.split(), "--out", str(tmp_path / "o"))

    assert (status, stdout, asked) == (2, "", [expected])
    assert stderr == "analyst-iv-diagnose: error: stop here\n"


@pytest.mark.parametrize(
    ("flags", "chosen"),
    [
        pytest.param("", ("live", DEFAULT_MODEL), id="a-live-model-by-default"),
        pytest.param("--model other", ("live", "other"), id="a-named-model"),
        pytest.param("--no-model", None, id="none-with-no-model"),
        pytest.param("--replay {file} --model other", ("ReplayProposer", None), id="a-replay"),
    ],
)
def test_the_flags_choose_the_proposer(
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    flags: str,
    chosen: tuple[str, str | None] | None,
) -> None:
    (tmp_path / "replay.json").write_text('{"draft": []}')
    asked: list[Any] = []

    def stop(*args: Any, **kwargs: Any) -> None:
        asked.append(args[1])
        raise InputError("stop here")

    monkeypatch.setattr(cli, "run_diagnosis", stop)
    flags = flags.format(file=tmp_path / "replay.json").split()

    assert run(capsys, "diagnose", *flags, "--out", str(tmp_path / "o"))[0] == 2

    (proposer,) = asked
    if proposer is None:
        described = None
    elif isinstance(proposer, NoLiveModel):
        described = ("live", proposer.model)
    else:
        described = (type(proposer).__name__, None)
    assert described == chosen


# ----------------------------------------------------------------------------- the streams


def test_the_version_and_the_help_go_to_stdout(capsys: pytest.CaptureFixture[str]) -> None:
    # The version is argparse's own and, as for every program, goes to stdout.
    assert run(capsys, "--version") == (0, f"analyst-iv-diagnose {__version__}\n", "")
    # So is the help of the command, which says what every exit status is.
    status, stdout, stderr = run(capsys, "diagnose", "--help")
    assert (status, stderr) == (0, "")
    for code, says in (
        (cli.EXIT_OK, "diagnosis.md and diagnosis.json were written and no sentence was dropped"),
        (
            cli.EXIT_TRIMMED,
            "they were written and at least one sentence did not pass the checks and is listed"
            " under Not supported",
        ),
        (
            cli.EXIT_BAD_INPUT,
            "an input cannot be used, a flag is wrong, or --out holds results or cannot be written",
        ),
        (cli.EXIT_INTERNAL, "an internal error"),
        (
            cli.EXIT_MODEL,
            "the model or its replay failed (no credentials, a replay used up, an answer that"
            " stayed unusable)",
        ),
        (cli.EXIT_NEEDS_ANSWERS, "the inputs do not give everything a diagnosis needs"),
    ):
        assert f"{code} {says}" in " ".join(stdout.split())


@pytest.mark.parametrize(
    ("argv", "status"), [(["--version"], 0), (["diagnose"], 2)], ids=["version", "diagnose"]
)
def test_python_dash_m_ends_with_the_status_of_main(argv: list[str], status: int) -> None:
    done = subprocess.run(
        [sys.executable, "-m", "analyst_iv_diagnose", *argv],
        capture_output=True,
        text=True,
        check=False,
    )

    assert done.returncode == status, done.stderr


# ----------------------------------------------------------------------------- results


@pytest.mark.parametrize(
    ("blocker", "message"),
    [
        ("diagnosis.md", "{out} already holds results; use --force to replace them"),
        ("diagnosis.json", "{out} already holds results; use --force to replace them"),
        ("", "{out} exists and is not a folder"),
    ],
    ids=["markdown", "json", "a-file"],
)
def test_results_are_not_overwritten_without_force(
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    blocker: str,
    message: str,
) -> None:
    out = tmp_path / "out"
    if blocker:  # either of the two files alone is a result
        out.mkdir()
        (out / blocker).write_text("old", encoding="utf-8")
    else:  # a file where the folder should be
        out.write_text("old", encoding="utf-8")
    asked: list[Any] = []
    monkeypatch.setattr(cli, "run_diagnosis", lambda *args, **kwargs: asked.append(args))

    status, stdout, stderr = run(capsys, *command(file_set("A"), out))

    assert (status, stdout) == (2, "")
    assert stderr == f"analyst-iv-diagnose: error: {message.format(out=out)}\n"
    assert asked == []  # before anything is read, so before any model could be asked
    assert (out / blocker if blocker else out).read_text(encoding="utf-8") == "old"


def test_results_that_appear_while_the_run_works_are_not_overwritten_either(
    capsys: pytest.CaptureFixture[str], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Another run (or a person) puts a report in --out after the check and before the write."""
    out = tmp_path / "out"
    real = cli.run_diagnosis

    def run_and_meanwhile(*args: Any, **kwargs: Any) -> Any:
        result = real(*args, **kwargs)
        out.mkdir()
        (out / "diagnosis.md").write_text("theirs", encoding="utf-8")
        return result

    monkeypatch.setattr(cli, "run_diagnosis", run_and_meanwhile)

    status, stdout, stderr = run(capsys, *command(file_set("A"), out))

    assert (status, stdout) == (2, "")
    assert stderr.splitlines()[-1] == (
        f"analyst-iv-diagnose: error: {out} already holds results; use --force to replace them"
    )
    assert [path.name for path in out.iterdir()] == ["diagnosis.md"]
    assert (out / "diagnosis.md").read_text(encoding="utf-8") == "theirs"


def test_force_replaces_the_results(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    out = tmp_path / "out"
    out.mkdir()
    for name in BOTH_FILES:
        (out / name).write_text("old", encoding="utf-8")

    assert run(capsys, *command(file_set("A"), out, "--force"))[0] == 0

    assert (out / "diagnosis.md").read_text(encoding="utf-8") != "old"
    assert json.loads((out / "diagnosis.json").read_text(encoding="utf-8"))["status"] == "ok"
