# Origin: slice 1's errors.py as its plan tree wrote it (commit d9a6907; not on main): the block
# `analyst-iv/src/analyst_iv/errors.py`, lines 317 to 333 of
# `analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md`.
# Kept whole.
"""The one exception every reader and the inputs door share."""

from __future__ import annotations

from collections.abc import Sequence


class InputError(ValueError):
    """An input cannot be read. The message names the file and says how to fix it (exit status 2).

    `problems` holds every individual problem when a file has several (capped at 20 by the
    reader); the message alone is enough to print when there is only one.
    """

    def __init__(self, message: str, *, problems: Sequence[str] = ()) -> None:
        super().__init__(message)
        self.problems: tuple[str, ...] = tuple(problems)
