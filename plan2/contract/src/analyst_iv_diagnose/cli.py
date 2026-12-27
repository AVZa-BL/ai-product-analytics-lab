"""`analyst-iv-diagnose diagnose`: one flag per input role, the exit codes and the status line."""

from __future__ import annotations

import argparse
from collections.abc import Mapping, Sequence
from typing import Final

from analyst_iv_diagnose.report import Status

EXIT_OK: Final[int] = 0
EXIT_TRIMMED: Final[int] = 1  # written, at least one sentence not supported
EXIT_BAD_INPUT: Final[int] = 2  # an input cannot be used, bad flags, --out unusable
EXIT_INTERNAL: Final[int] = 3  # a bug
EXIT_MODEL: Final[int] = 4  # the model, or its replay, failed
EXIT_NEEDS_ANSWERS: Final[int] = 5  # questions listed in the report
OUTPUT_EXIT: Final[Mapping[Status, int]] = {
    "ok": EXIT_OK,
    "trimmed": EXIT_TRIMMED,
    "needs_answers": EXIT_NEEDS_ANSWERS,
}


def build_parser() -> argparse.ArgumentParser:
    """The parser: the subcommand `diagnose` with its flags and `--version`."""
    raise NotImplementedError


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command and return its exit code; never raises."""
    raise NotImplementedError
