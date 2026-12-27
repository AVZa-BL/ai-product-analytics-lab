"""The command line: what it prints and where, what it writes, and the status of each way a run
ends.

Every run goes through main(argv) on real files: the committed briefs, table and hand-written
replays, the clean export that tests/clean_export.py writes, and replays edited here from them.
The model is a replay, so no run needs a key or a network (the one run that is live has no
credentials and ends before any call). What the pipeline does with its inputs is tested where it
lives (test_readout.py runs the whole chain, test_readout_counts.py the counts path); what is
tested here is what only the command line does: pick the proposer, print, write, and turn the end
of a run into a status.
"""

from __future__ import annotations

import json
import subprocess
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
from analyst_iv import __version__, cli, report
from analyst_iv.proposers import DEFAULT_MODEL, ProposerError
from tests.clean_export import write_export

from analyst_iv_diagnose.cli import main

ROOT = Path(__file__).resolve().parents[1]
BRIEFS, REPLAYS, SUMMARIES = (
    ROOT / "examples" / name for name in ("briefs", "replays", "summaries")
)
EXPORT = ("experiment_assignments.csv", "experiment_exposures.csv", "experiment_outcomes.csv")
BOTH_FILES = ["readout.json", "readout.md"]

# The per-arm summary of the examples (a brief and a table: no per-player data) and the clean
# brief; the brief comes first because the committed replays cite the ids of the inputs in order.
SUMMARY = (BRIEFS / "offer-summary.md", SUMMARIES / "offer-summary.csv")
SUMMARY_REPLAYS = (REPLAYS / "offer-summary.map.json", REPLAYS / "offer-summary.draft.json")
CLEAN_BRIEF = BRIEFS / "clean-offer.md"
CLEAN_REPLAYS = (REPLAYS / "clean-offer.map.json", REPLAYS / "clean-offer.draft.json")


def readout(inputs: Sequence[Path], replays: Sequence[Path], out: Path, *more: str) -> list[str]:
    """The arguments of one run; with no replay file the model is the live one."""
    replayed = [argument for path in replays for argument in ("--replay", str(path))]
    return ["readout", "--inputs", *map(str, inputs), *replayed, "--out", str(out), *more]


def run(capsys: pytest.CaptureFixture[str], *argv: str) -> tuple[int, str, str]:
    """main(argv), and what it printed on stdout and on stderr."""
    status = main(list(argv))
    captured = capsys.readouterr()
    return status, captured.out, captured.err


def committed(name: str) -> dict[str, Any]:
    """The one call of a committed replay file, to edit."""
    (call,) = json.loads((REPLAYS / name).read_text(encoding="utf-8"))["calls"]
    return call


def replay_file(path: Path, *calls: dict[str, Any]) -> Path:
    document = {"format": "analyst-iv-replay/1", "origin": "hand-written", "calls": list(calls)}
    path.write_text(json.dumps(document), encoding="utf-8")
    return path


# ----------------------------------------------------------------------------- exit statuses


@dataclass(frozen=True)
class Case:
    """One way a run can end. `tail` is how stderr ends: its last lines each start with these, in
    this order (progress lines may come before). `files` is what --out then holds: the two files
    and nothing else, or None for not even the folder."""

    argv: list[str]
    status: int
    tail: tuple[str, ...]
    files: list[str] | None


def ok(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """The clean export, the brief and the two replays of the demo: Referee runs for real."""
    write_export(tmp / "export", days=21)
    argv = readout([CLEAN_BRIEF, *(tmp / "export" / name for name in EXPORT)], CLEAN_REPLAYS, out)
    return Case(argv, 0, (f"status: ok; wrote readout.md, readout.json to {out}",), BOTH_FILES)


def inputs_in_two_groups(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """--inputs given once for the brief and once for the table: both are read, in this order, as
    they are when the files follow one flag."""
    replayed = [argument for path in SUMMARY_REPLAYS for argument in ("--replay", str(path))]
    argv = ["readout", "--inputs", str(SUMMARY[0]), "--inputs", str(SUMMARY[1]), *replayed]
    return Case(
        [*argv, "--out", str(out)],
        0,
        (f"status: ok; wrote readout.md, readout.json to {out}",),
        BOTH_FILES,
    )


def trimmed(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """The first sentence of the draft says 24311 where the table says 24310, on every attempt:
    after the two repairs it is dropped, and the report is written without it."""
    call = committed("offer-summary.draft.json")
    sentence = call["answer"]["sentences"][0]
    sentence["text"] = sentence["text"].replace("24310 units", "24311 units")
    drafts = replay_file(tmp / "drafts.json", call, call, call)
    argv = readout(SUMMARY, (SUMMARY_REPLAYS[0], drafts), out)
    line = f"status: trimmed (1 sentence(s) not supported); wrote readout.md, readout.json to {out}"
    return Case(argv, 1, (line,), BOTH_FILES)


def needs_answers(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """A brief and no data: the map maps no column, so the report lists what is missing."""
    plan = committed("clean-offer.map.json")
    plan["answer"]["data"] = []
    argv = readout([CLEAN_BRIEF], [replay_file(tmp / "map.json", plan)], out)
    line = f"status: needs_answers; wrote readout.md, readout.json to {out}"
    return Case(argv, 5, (line,), BOTH_FILES)


def unreadable_input(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """Two rows wider than the header: the message, then every problem on a line of its own."""
    (tmp / "results.csv").write_text("player_id,x\np1,1,2\np2,1,2\n", encoding="utf-8")
    tail = (
        "analyst-iv: error: results.csv: ",
        "  - results.csv: row 2 ",
        "  - results.csv: row 3 ",
    )
    return Case(readout([tmp / "results.csv"], SUMMARY_REPLAYS, out), 2, tail, None)


def unreadable_input_once(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """One row wider than the header: the message names it, and it is not printed twice."""
    (tmp / "results.csv").write_text("player_id,x\np1,1,2\np2,1\n", encoding="utf-8")
    tail = ("analyst-iv: error: results.csv: ",)
    return Case(readout([tmp / "results.csv"], SUMMARY_REPLAYS, out), 2, tail, None)


def input_name_too_long(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """A file name of 300 characters: the system will not look at it, and that is the sender's
    input and not a bug."""
    path = tmp / f"{'r' * 300}.csv"
    tail = (f"analyst-iv: error: {path}: cannot be read: File name too long; ",)
    return Case(readout([path], SUMMARY_REPLAYS, out), 2, tail, None)


def out_name_too_long(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """A folder name of 300 characters, which is found before anything is paid for."""
    tail = ("analyst-iv: error: --out cannot be used: [Errno 36] File name too long: ",)
    return Case(readout(SUMMARY, SUMMARY_REPLAYS, tmp / ("o" * 300)), 2, tail, None)


def refused_by_referee(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """Three assignment times with no zone: Referee refuses the export, in its words, all three."""
    write_export(tmp / "export", days=21)
    assignments = tmp / "export" / EXPORT[0]
    lines = assignments.read_text(encoding="utf-8").split("\n")
    for number in (1, 2, 3):
        lines[number] = lines[number].replace("Z,", ",", 1)
    assignments.write_text("\n".join(lines), encoding="utf-8")
    argv = readout([CLEAN_BRIEF, *(tmp / "export" / name for name in EXPORT)], CLEAN_REPLAYS, out)
    tail = (
        "map attempt 1: no problems",
        "analyst-iv: error: Referee refused the data: the experiment export has 3 problems",
        "  - experiment_assignments.csv:2: ",
        "  - experiment_assignments.csv:3: ",
        "  - experiment_assignments.csv:4: ",
    )
    return Case(argv, 2, tail, None)


def unwritable_out(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """A folder to be made under a file: only writing finds that out, so the model was asked and
    the run is lost, but it is a bad --out and not a bug."""
    (tmp / "a-file").write_text("", encoding="utf-8")
    argv = readout(SUMMARY, SUMMARY_REPLAYS, tmp / "a-file" / "out")
    tail = (
        "map attempt 1: no problems",
        "draft attempt 1: no problems",
        "analyst-iv: error: [Errno 20] Not a directory: ",
    )
    return Case(argv, 2, tail, None)


def internal_error(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """A bug in the pipeline: not a bad input, so not 2."""

    def boom(*args: Any, **kwargs: Any) -> None:
        raise RuntimeError("boom")

    patch.setattr(cli, "run_readout", boom)
    return Case(
        readout(SUMMARY, SUMMARY_REPLAYS, out),
        3,
        ("analyst-iv: internal error: RuntimeError: boom",),
        None,
    )


def render_bug(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """A bug in the renderer, found when the report is made: the model was paid for, and nothing is
    written, not even the folder."""

    def boom(*args: Any, **kwargs: Any) -> None:
        raise RuntimeError("boom in the renderer")

    patch.setattr(report, "render_markdown", boom)
    tail = ("analyst-iv: internal error: RuntimeError: boom in the renderer",)
    return Case(readout(SUMMARY, SUMMARY_REPLAYS, out), 3, tail, None)


def reference_too_long_to_read(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """The sentence of the brief that says which arm is the control ends in a character reference
    of 5,000 digits, a reference to no character that Python cannot read: the run goes on as if
    it were any other mark, and ends in a status of its own, not in an internal error (3)."""
    text = SUMMARY[0].read_text(encoding="utf-8")
    assert "is the control;" in text
    brief = tmp / "offer-summary.md"
    brief.write_text(text.replace("is the control;", "is the control &#" + "9" * 5000 + ";;"))
    argv = readout([brief, SUMMARY[1]], SUMMARY_REPLAYS, out)
    return Case(argv, 0, (f"status: ok; wrote readout.md, readout.json to {out}",), BOTH_FILES)


def used_up_replay(tmp: Path, out: Path, patch: pytest.MonkeyPatch) -> Case:
    """The map answer and no draft: what was done is printed, then the model fails the run."""
    argv = readout(SUMMARY, SUMMARY_REPLAYS[:1], out)
    tail = (
        "map attempt 1: no problems",
        "analyst-iv: error: the replay has only 0 draft call(s), but another was needed",
    )
    return Case(argv, 4, tail, None)


@pytest.mark.parametrize(
    "build",
    [
        ok,
        inputs_in_two_groups,
        trimmed,
        needs_answers,
        unreadable_input,
        unreadable_input_once,
        input_name_too_long,
        out_name_too_long,
        refused_by_referee,
        unwritable_out,
        internal_error,
        render_bug,
        reference_too_long_to_read,
        used_up_replay,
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
    written = sorted(path.name for path in out.iterdir()) if out.exists() else None
    assert written == case.files


@pytest.mark.parametrize(
    ("flags", "error"),
    [
        ([], "analyst-iv: error: the following arguments are required: command"),
        (
            ["readout"],
            "analyst-iv readout: error: the following arguments are required: --inputs, --out",
        ),
        (
            ["readout", "--inputs", "--out", "out"],
            "analyst-iv readout: error: argument --inputs: expected at least one argument",
        ),
    ],
    ids=["no-command", "nothing-given", "no-inputs"],
)
def test_a_wrong_flag_is_status_2_and_nothing_is_run(
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
    flags: list[str],
    error: str,
) -> None:
    asked: list[Any] = []
    monkeypatch.setattr(cli, "run_readout", lambda *args, **kwargs: asked.append(args))

    status, stdout, stderr = run(capsys, *flags)

    assert (status, stdout, asked) == (2, "", [])
    assert stderr.splitlines()[-1].startswith(error), stderr


# ----------------------------------------------------------------------------- the streams


def test_output_discipline(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    out = tmp_path / "out"

    assert run(capsys, *readout(SUMMARY, SUMMARY_REPLAYS, out)) == (
        0,
        "",
        "map attempt 1: no problems\n"
        "draft attempt 1: no problems\n"
        f"status: ok; wrote readout.md, readout.json to {out}\n",
    )
    # The version is argparse's own and, as for every program, goes to stdout.
    assert run(capsys, "--version") == (0, f"analyst-iv {__version__}\n", "")
    # So is the help of the command, which says what every exit status is.
    status, stdout, stderr = run(capsys, "readout", "--help")
    assert (status, stderr) == (0, "")
    for says in (
        "0 the readout was written and every sentence passed the checks",
        "1 it was written and at least one sentence did not pass and is listed under Not supported",
        "2 an input cannot be used, Referee refuses the data or the counts or could not run on the"
        " registered values, a flag is wrong, or --out holds results or cannot be written",
        "3 an internal error",
        "4 the model or its replay failed (no credentials, a replay used up, an answer that"
        " stayed unusable)",
        "5 the inputs do not give everything a review needs (the questions are in the report)",
    ):
        assert says in " ".join(stdout.split())


@pytest.mark.parametrize(
    ("argv", "status"), [(["--version"], 0), (["readout"], 2)], ids=["version", "readout"]
)
def test_python_dash_m_ends_with_the_status_of_main(argv: list[str], status: int) -> None:
    done = subprocess.run(
        [sys.executable, "-m", "analyst_iv", *argv], capture_output=True, text=True, check=False
    )

    assert done.returncode == status, done.stderr


# ----------------------------------------------------------------------------- results


@pytest.mark.parametrize(
    ("blocker", "message"),
    [
        ("readout.md", "{out} already holds results; use --force to replace them"),
        ("readout.json", "{out} already holds results; use --force to replace them"),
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
    monkeypatch.setattr(cli, "run_readout", lambda *args, **kwargs: asked.append(args))

    status, stdout, stderr = run(capsys, *readout(SUMMARY, SUMMARY_REPLAYS, out))

    assert (status, stdout) == (2, "")
    assert stderr == f"analyst-iv: error: {message.format(out=out)}\n"
    assert asked == []  # before any model is asked, so before any money is spent
    assert (out / blocker if blocker else out).read_text(encoding="utf-8") == "old"


def test_results_that_appear_while_the_model_works_are_not_overwritten_either(
    capsys: pytest.CaptureFixture[str], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Another run (or a person) puts a report in --out after the check and before the write."""
    out = tmp_path / "out"
    real = cli.run_readout

    def run_and_meanwhile(*args: Any, **kwargs: Any) -> Any:
        readout = real(*args, **kwargs)
        out.mkdir()
        (out / "readout.md").write_text("theirs", encoding="utf-8")
        return readout

    monkeypatch.setattr(cli, "run_readout", run_and_meanwhile)

    status, stdout, stderr = run(capsys, *readout(SUMMARY, SUMMARY_REPLAYS, out))

    assert (status, stdout) == (2, "")
    assert stderr.splitlines()[-1] == (
        f"analyst-iv: error: {out} already holds results; use --force to replace them"
    )
    assert [path.name for path in out.iterdir()] == ["readout.md"]
    assert (out / "readout.md").read_text(encoding="utf-8") == "theirs"


def test_force_replaces_the_two_files_and_nothing_else(
    capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    out = tmp_path / "out"
    out.mkdir()
    for name in ("readout.md", "readout.json", "notes.txt"):
        (out / name).write_text("old", encoding="utf-8")

    assert run(capsys, *readout(SUMMARY, SUMMARY_REPLAYS, out, "--force"))[0] == 0

    assert sorted(path.name for path in out.iterdir()) == [
        "notes.txt",
        "readout.json",
        "readout.md",
    ]
    assert (out / "notes.txt").read_text(encoding="utf-8") == "old"
    assert (out / "readout.md").read_text(encoding="utf-8").startswith("# Analyst's IV readout")
    assert json.loads((out / "readout.json").read_text(encoding="utf-8"))["status"] == "ok"


# ----------------------------------------------------------------------------- the model


def test_a_replay_never_imports_the_sdk(tmp_path: Path) -> None:
    """In a fresh interpreter, so that an import at the top of any module counts too."""
    script = (
        "import sys\n"
        "from analyst_iv.cli import main\n"
        "status = main(sys.argv[1:])\n"
        "print(status, 'anthropic' in sys.modules)\n"
    )
    argv = readout(SUMMARY, SUMMARY_REPLAYS, tmp_path / "out")

    done = subprocess.run(
        [sys.executable, "-c", script, *argv], capture_output=True, text=True, check=False
    )

    assert done.stdout.split() == ["0", "False"], done.stderr


@pytest.mark.parametrize(
    ("installed", "message"),
    [
        (False, "uv pip install --python .venv/bin/python -e '.[llm]'"),
        (True, "no credentials found"),
    ],
    ids=["without-the-sdk", "without-credentials"],
)
def test_a_live_run_without_the_sdk_or_a_key_ends_before_any_call(
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    installed: bool,
    message: str,
) -> None:
    if not installed:
        monkeypatch.setitem(sys.modules, "anthropic", None)  # `import anthropic` fails now
    out = tmp_path / "out"

    status, stdout, stderr = run(capsys, *readout(SUMMARY, (), out))

    assert (status, stdout) == (4, "")
    assert stderr.startswith("analyst-iv: error: ") and message in stderr
    assert not out.exists()


def test_the_model_flag_reaches_the_live_proposer(
    capsys: pytest.CaptureFixture[str], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    made: list[dict[str, Any]] = []

    class Stand:
        """Stands in for the live proposer: records how it is made, and ends the run."""

        def __init__(self, **options: Any) -> None:
            made.append(options)

        def propose(self, request: Any, feedback: Any) -> Any:
            raise ProposerError("stop here")

    monkeypatch.setattr(cli, "AnthropicProposer", Stand)
    live = readout(SUMMARY, (), tmp_path / "out")

    assert run(capsys, *live)[0] == 4
    assert run(capsys, *live, "--model", "claude-sonnet-5-5")[0] == 4

    assert made == [{"model": DEFAULT_MODEL}, {"model": "claude-sonnet-5-5"}]
