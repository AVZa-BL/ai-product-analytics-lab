# Origin: slice 1's cli.py as its plan tree wrote it (commit d9a6907; not on main): the block
# `analyst-iv/src/analyst_iv/cli.py`, lines 41503 to 41674 of
# `analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md`.
# Kept as written there: _listed.
# Adapted here: EXIT_OK, EXIT_TRIMMED, EXIT_BAD_INPUT, EXIT_INTERNAL, EXIT_MODEL,
# EXIT_NEEDS_ANSWERS, OUTPUT_EXIT (was _EXIT), build_parser, _say, _diagnose (was _readout), main.
# New here: _proposer.
"""`analyst-iv-diagnose diagnose`: one flag per input role, the exit codes and the status line.

It does four things and nothing else: it makes the three checks that cost nothing (two flags that
contradict each other, an --out that is a file, an --out that already holds results) before
anything is paid for, makes the proposer that a model step will ask (a replay file, or the live
model; none with --no-model), runs `diagnose.run_diagnosis` and writes the two files it returns.
An --out that cannot be written in any other way (no permission, a folder to be made under a file)
is found only by the write, after the model calls.
Every status of the run is an exit status, so that a script can tell a complete diagnosis from a
trimmed one and from a stop for answers. Nothing is ever printed on stdout (but the version and the
help, which are argparse's own): progress, the last line and every error go to stderr, each as one
line (see `_say`).
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import replace
from pathlib import Path
from typing import Final

from analyst_iv.proposers import (
    DEFAULT_MODEL,
    AnthropicProposer,
    Proposer,
    ProposerError,
    ReplayProposer,
)

from analyst_iv_diagnose import __version__
from analyst_iv_diagnose.diagnose import DiagnoseRequest, run_diagnosis
from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.inputs import Role
from analyst_iv_diagnose.ledger import one_line
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from analyst_iv_diagnose.report import OUTPUT_NAMES, Status, write_outputs
from analyst_iv_diagnose.tables import _controls

EXIT_OK: Final[int] = 0
EXIT_TRIMMED: Final[int] = 1  # written, at least one sentence not supported
# With 3 and 4 no report file is written, and with 2 none is either but for one case: the two
# files are renamed one after the other, so a second rename that fails may leave a new
# diagnosis.md (see write_outputs). A report that cannot be made (3) leaves not even the folder.
EXIT_BAD_INPUT: Final[int] = 2  # an input cannot be used, bad flags, --out unusable
EXIT_INTERNAL: Final[int] = 3  # a bug
EXIT_MODEL: Final[int] = 4  # the model, or its replay, failed
EXIT_NEEDS_ANSWERS: Final[int] = 5  # questions listed in the report
OUTPUT_EXIT: Final[Mapping[Status, int]] = {
    "ok": EXIT_OK,
    "trimmed": EXIT_TRIMMED,
    "needs_answers": EXIT_NEEDS_ANSWERS,
}

# The flag of each input role that the command reads so far, in the order of --help. A role is
# added to the command by a line here: `inputs` reads all six already.
_ROLE_FLAGS: Final[Mapping[Role, str]] = {
    "header": "key: value lines in a Markdown or text file: what the metric is and which windows",
    "breakdown": "CSV, long form, one row per period and segment; needed unless the header says"
    " headline: retention",
    "retention": "CSV, long form: cohort_start, cohort_end, age, age_unit, cohort_size, retained"
    " and the segment columns; read for the retention cells, the installs timing and the event"
    " contrasts, and needed when the header says headline: retention",
    "brief": "Word, Markdown or text: what the person who asked believes about the move, read for"
    " the premise only (it maps no other input)",
    "changelog": "CSV: one row for each event that may have moved the metric (start, end, kind,"
    " scope, rollout_share, text); read for the events table, the relations and the blockers"
    " of the log",
    "players": "CSV: player_id,date,first_seen, one row for each player and active day; read for"
    " the lifecycle of the players (new, retained, resurrected, churned) and the players tie-out",
}


def build_parser() -> argparse.ArgumentParser:
    """The parser: the subcommand `diagnose` with its flags and `--version`."""
    parser = argparse.ArgumentParser(
        prog="analyst-iv-diagnose",
        description=(
            "Reads the files of a metric that moved between two windows and writes a diagnosis "
            "of where it moved, in which code computes every figure and decides what may be "
            "said. Advisory only."
        ),
    )
    parser.add_argument("--version", action="version", version=f"analyst-iv-diagnose {__version__}")
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")
    command = commands.add_parser(
        "diagnose",
        help="read the files of a metric movement and write diagnosis.md and diagnosis.json",
        description=(
            "Exit status: 0 diagnosis.md and diagnosis.json were written and no sentence was "
            "dropped, 1 they were written and at least one sentence did not pass the checks and "
            "is listed under Not supported, 2 an input cannot be used, a flag is wrong, or --out "
            "holds results or cannot be written, 3 an internal error, "
            "4 the model or its replay failed (no credentials, a replay used up, an answer that "
            "stayed unusable), 5 the inputs do not give everything a diagnosis needs (the "
            "questions are in the report). With 3 and 4 no report file is written, and with 2 "
            "none is either but for one case: the two files are written under temporary names, "
            "which needs permission to create new files in --out, and renamed one after the "
            "other, so when the second rename fails (a full disk, a directory or an immutable "
            "file where diagnosis.json goes) a new diagnosis.md may already be in place, without "
            "a diagnosis.json or, with --force, beside the old diagnosis.json; the message names "
            "the file, and a run with --force after the cause is mended replaces both. An empty "
            "--out folder may stay when it was made and a file could not be written."
        ),
    )
    for role, words in _ROLE_FLAGS.items():
        command.add_argument(f"--{role}", metavar="FILE", help=words)
    command.add_argument(
        "--current",
        metavar="RANGE",
        help="the current window instead of the header's: an ISO range such as "
        "2026-11-23..2026-11-29, one ISO date, or an ISO week such as 2026-W48",
    )
    command.add_argument(
        "--base", metavar="RANGE", help="the window to compare it with, written the same way"
    )
    command.add_argument(
        "--no-model",
        action="store_true",
        help="ask no model: write the parts that code prints",
    )
    command.add_argument(
        "--replay",
        metavar="FILE",
        help="saved answers instead of a model: a JSON object of lists, one for each task"
        " (mapping, draft); cannot be used with --no-model",
    )
    command.add_argument(
        "--model",
        metavar="MODEL",
        default=DEFAULT_MODEL,
        help=f"the model to ask (default {DEFAULT_MODEL}); ignored with --replay",
    )
    command.add_argument(
        "--out",
        required=True,
        metavar="DIR",
        help="where diagnosis.md and diagnosis.json are written",
    )
    command.add_argument("--force", action="store_true", help="replace the results in --out")
    return parser


def _say(*lines: str) -> None:
    """Print each line to stderr as one line. What a file or a flag wrote is in the messages: a
    line break in it becomes a space, and a control character is written as \\uXXXX, so that no
    word of a file can start a line of its own (in particular one that starts with `status:`,
    which is the last line of a run that wrote its files and no other) or move the cursor."""
    for line in lines:
        print(_controls(one_line(line)), file=sys.stderr)


def _listed(problems: Iterable[str]) -> list[str]:
    return [f"  - {problem}" for problem in problems]


def _proposer(args: argparse.Namespace) -> Proposer | None:
    """The proposer that a model step will ask: none with --no-model, else the replay file or the
    live model (the SDK is imported on its first call, so no key is looked for here)."""
    if args.no_model:
        return None
    if args.replay is not None:
        try:
            return ReplayProposer.from_file(args.replay)
        except (RecursionError, ValueError) as error:
            # What from_file lets through: brackets nested deeper than the parser reads, and an
            # integer of more than 4,300 digits. A hostile file is a bad replay, not a bug.
            raise ProposerError(
                f"{args.replay}: cannot be read as a replay file: {error}"
            ) from error
    return AnthropicProposer(model=args.model)


def _diagnose(args: argparse.Namespace) -> int:
    if args.no_model and args.replay is not None:
        _say("analyst-iv-diagnose: error: --no-model and --replay cannot be used together")
        return EXIT_BAD_INPUT
    out = Path(args.out)
    # What costs nothing to check comes first: a file where the folder should be, results that are
    # already there. An --out that cannot be written in any other way is found by the write, after
    # the model calls.
    try:
        if out.exists() and not out.is_dir():
            _say(f"analyst-iv-diagnose: error: {out} exists and is not a folder")
            return EXIT_BAD_INPUT
        if not args.force and any((out / name).exists() for name in OUTPUT_NAMES):
            _say(
                f"analyst-iv-diagnose: error: {out} already holds results;"
                " use --force to replace them"
            )
            return EXIT_BAD_INPUT
    except OSError as error:  # a name too long, a folder that may not be looked into
        _say(f"analyst-iv-diagnose: error: --out cannot be used: {error}")
        return EXIT_BAD_INPUT
    request = DiagnoseRequest(
        paths={
            role: getattr(args, role) for role in _ROLE_FLAGS if getattr(args, role) is not None
        },
        current=args.current,
        base=args.base,
        no_model=args.no_model,
        max_repairs=DEFAULT_MAX_REPAIRS,
    )
    try:
        result = run_diagnosis(request, _proposer(args), on_attempt=_say)
    except InputError as error:
        # The message names the first problem; a file with several has them all listed.
        several = error.problems if len(error.problems) > 1 else ()
        _say(f"analyst-iv-diagnose: error: {error}", *_listed(several))
        return EXIT_BAD_INPUT
    except ProposerError as error:  # the model or its replay failed: nothing is written
        _say(f"analyst-iv-diagnose: error: {error}")
        return EXIT_MODEL
    diagnosis = result.diagnosis
    if args.replay is not None:  # the command says so: the file holds no record of its origin
        diagnosis = replace(diagnosis, replay_origin="hand-written")
    try:
        written = write_outputs(diagnosis, out, force=args.force)
    except OSError as error:  # --out cannot be written (results that appeared meanwhile too)
        _say(f"analyst-iv-diagnose: error: {error}")
        return EXIT_BAD_INPUT
    status = (
        f"trimmed ({len(result.diagnosis.dropped)} sentence(s) not supported)"
        if result.status == "trimmed"
        else result.status
    )
    _say(f"status: {status}; wrote {', '.join(written)} to {out}")
    return OUTPUT_EXIT[result.status]


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command and return its exit code; never raises."""
    try:
        args = build_parser().parse_args(argv)
    except SystemExit as stop:  # --version, --help or a bad flag: argparse has said what it had to
        return int(stop.code or 0)
    try:
        return _diagnose(args)
    except Exception as error:  # a bug here: say so, and do not look like a bad input
        _say(f"analyst-iv-diagnose: internal error: {type(error).__name__}: {error}")
        return EXIT_INTERNAL
