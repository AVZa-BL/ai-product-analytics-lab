"""`analyst-iv readout` and `python -m analyst_iv readout`: the command line.

It does four things and nothing else: it checks what is cheap to check (the flags, then --out)
before anything is paid for, picks the model (a replay of saved answers, or the live one), runs
`readout.run_readout` and writes the two files it returns. Every status of the run is an exit
status, so that a script can tell a complete readout from a trimmed one and from a stop for
answers. Nothing is ever printed on stdout (but the version and the help, which are argparse's
own): progress, the last line and every error go to stderr.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Iterable, Sequence
from pathlib import Path

from analyst_iv import __version__
from analyst_iv.proposers import (
    DEFAULT_MODEL,
    AnthropicProposer,
    Proposer,
    ProposerError,
    ReplayProposer,
)
from analyst_iv.readout import run_readout
from analyst_iv.referee_bridge import RefereeRefusal

from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.report import OUTPUT_NAMES, write_outputs

EXIT_OK = 0
EXIT_TRIMMED = 1  # report written, at least one sentence not supported
# With 3 and 4 no report file is written, and with 2 none is either but for one case: the two
# files are renamed one after the other, so a second rename that fails may leave a new readout.md
# (see write_outputs). A report that cannot be made (3) leaves not even the folder.
EXIT_BAD_INPUT = 2  # an input or Referee's data cannot be used, bad flags, --out unusable
EXIT_INTERNAL = 3  # a bug
EXIT_MODEL = 4  # the model (or its replay) failed
EXIT_NEEDS_ANSWERS = 5  # questions listed in the report; no Referee run, no draft
_EXIT = {"ok": EXIT_OK, "trimmed": EXIT_TRIMMED, "needs_answers": EXIT_NEEDS_ANSWERS}


def build_parser() -> argparse.ArgumentParser:
    """Return the parser of `analyst-iv readout --inputs FILE [FILE ...] --out DIR [--replay FILE]
    [--model MODEL] [--force]` and of `analyst-iv --version`."""
    parser = argparse.ArgumentParser(
        prog="analyst-iv",
        description=(
            "Reads the messy inputs of an A/B test and writes a readout in which code checks the "
            "numbers, the citations and the listed words of every sentence. Advisory only."
        ),
    )
    parser.add_argument("--version", action="version", version=f"analyst-iv {__version__}")
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")
    command = commands.add_parser(
        "readout",
        help="read the inputs of a test and write readout.md and readout.json",
        description=(
            "Exit status: 0 the readout was written and every sentence passed the checks, 1 it "
            "was written and at least one sentence did not pass and is listed under Not "
            "supported, 2 an input cannot be used, Referee refuses the data or the counts or "
            "could not run on the registered values, a flag is wrong, or --out holds results or "
            "cannot be written, 3 an internal error, "
            "4 the model or its replay failed (no credentials, a replay used up, an answer that "
            "stayed unusable), 5 the inputs do not give everything a review needs (the questions "
            "are in the report). With 3 and 4 no report file is written, and with 2 none is "
            "either but for one case: the two files are written under temporary names, which "
            "needs permission to create new files in --out, and renamed one after the other, so "
            "when the second rename fails (a full disk, a directory or an immutable file where "
            "readout.json goes) a new readout.md may already be in place, without a readout.json "
            "or, with --force, beside the old readout.json; the message names the file, and a "
            "run with --force after the cause is mended replaces both. An empty --out folder may "
            "stay when it was made and a file could not be written."
        ),
    )
    command.add_argument(
        "--inputs",
        nargs="+",
        action="extend",
        required=True,
        metavar="FILE",
        help="CSV, Word, Markdown, text or image files; their facts are numbered in this order; "
        "repeatable, the files of every flag are joined in the order given",
    )
    command.add_argument(
        "--out", required=True, metavar="DIR", help="where readout.md and readout.json are written"
    )
    command.add_argument(
        "--replay",
        action="append",
        metavar="FILE",
        help="work from saved answers and call no model; repeatable, the files are merged",
    )
    command.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        metavar="MODEL",
        help="for a live run (default: %(default)s)",
    )
    command.add_argument("--force", action="store_true", help="replace the results in --out")
    return parser


def _say(*lines: str) -> None:
    for line in lines:
        print(line, file=sys.stderr)


def _listed(problems: Iterable[str]) -> list[str]:
    return [f"  - {problem}" for problem in problems]


def _readout(args: argparse.Namespace) -> int:
    out = Path(args.out)
    # What is cheap to check comes first: a run that cannot be written must not be paid for.
    try:
        if out.exists() and not out.is_dir():
            _say(f"analyst-iv: error: {out} exists and is not a folder")
            return EXIT_BAD_INPUT
        if not args.force and any((out / name).exists() for name in OUTPUT_NAMES):
            _say(f"analyst-iv: error: {out} already holds results; use --force to replace them")
            return EXIT_BAD_INPUT
    except OSError as error:  # a name too long, a folder that may not be looked into
        _say(f"analyst-iv: error: --out cannot be used: {error}")
        return EXIT_BAD_INPUT
    try:
        # The live proposer is made only here, and it imports the SDK only when it is first asked.
        proposer: Proposer = (
            ReplayProposer.from_files(args.replay)
            if args.replay
            else AnthropicProposer(model=args.model)
        )
        readout = run_readout(args.inputs, proposer, on_progress=_say)
    except InputError as error:
        # The message names the first problem; a file with several has them all listed.
        several = error.problems if len(error.problems) > 1 else ()
        _say(f"analyst-iv: error: {error}", *_listed(several))
        return EXIT_BAD_INPUT
    except RefereeRefusal as error:
        _say(
            f"analyst-iv: error: Referee refused the {error.stage}: {error.header}",
            *_listed(error.problems),
        )
        return EXIT_BAD_INPUT
    except ProposerError as error:
        _say(f"analyst-iv: error: {error}")
        return EXIT_MODEL
    try:
        written = write_outputs(readout, out, force=args.force)
    except OSError as error:  # --out cannot be written (results that appeared meanwhile too)
        _say(f"analyst-iv: error: {error}")
        return EXIT_BAD_INPUT
    status = (
        f"trimmed ({len(readout.dropped)} sentence(s) not supported)"
        if readout.status == "trimmed"
        else readout.status
    )
    _say(f"status: {status}; wrote {', '.join(written)} to {out}")
    return _EXIT[readout.status]


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command and return the exit status; never raises."""
    try:
        args = build_parser().parse_args(argv)
    except SystemExit as stop:  # --version, --help or a bad flag: argparse has said what it had to
        return int(stop.code or 0)
    try:
        return _readout(args)
    except Exception as error:  # a bug in Analyst's IV: say so, and do not look like a bad input
        _say(f"analyst-iv: internal error: {type(error).__name__}: {error}")
        return EXIT_INTERNAL
