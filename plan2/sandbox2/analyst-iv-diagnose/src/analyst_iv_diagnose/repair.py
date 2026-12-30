# Origin: slice 1's repair.py as its plan tree wrote it (commit d9a6907; not on main): the block
# `analyst-iv/src/analyst_iv/repair.py`, lines 6651 to 6794 of
# `analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md`.
# Kept as written there: MAX_FEEDBACK_LINES, AnswerError, RepairResult, _feedback_lines.
# Adapted here: DEFAULT_MAX_REPAIRS (comment), Attempt, AttemptLog, run_with_repairs (a request has
# a stage and no feedback argument; a response has no usage). New here: _with_feedback.
"""The repair loop of the model tasks, on slice 1's proposers.

Slice 1 (`analyst_iv.proposers`) owns the call (`AnthropicProposer`), the offline answers
(`ReplayProposer`) and the types `Request` and `Response`. A `Request` has no feedback argument, so
a repair round asks with a new `Request` whose content ends with one more text block: the previous
answer and the problems found in it, each fenced. This module holds the loop that does that and
the record of what each attempt asked and got.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace

from analyst_iv.proposers import Proposer, ProposerError, Request, Response, text_block

from analyst_iv_diagnose.fence import feedback_block
from analyst_iv_diagnose.problems import Problem

DEFAULT_MAX_REPAIRS = 2  # "at most 2 repairs" means 3 calls at most
MAX_FEEDBACK_LINES = 40


class AnswerError(ValueError):
    """A model answer has the wrong structure; `violations` lists every violation, not the first."""

    def __init__(self, violations: Sequence[str]) -> None:
        super().__init__("; ".join(violations))
        self.violations: tuple[str, ...] = tuple(violations)


@dataclass(frozen=True, kw_only=True)
class Attempt:
    """One model call: the raw answer, the problems found in it, what was sent back."""

    number: int  # 1-based
    response: Response
    problems: tuple[Problem, ...]  # all of them, the unfixable too; "SCHEMA" when it did not parse
    feedback_sent: tuple[str, ...]  # the lines sent with this attempt (empty for attempt 1)


@dataclass(frozen=True, kw_only=True)
class AttemptLog:
    """All attempts of one stage: "mapping" (the premise) or "draft"."""

    stage: str
    attempts: tuple[Attempt, ...]


@dataclass(frozen=True, kw_only=True)
class RepairResult[T]:
    """The final parsed answer and the problems still present in it."""

    parsed: T
    problems: tuple[Problem, ...]  # what is left after the last attempt (may be empty)
    log: AttemptLog


def _with_feedback(request: Request, previous_text: str, lines: Sequence[str]) -> Request:
    """The request of a repair round: the same request and one more block after its content."""
    block = text_block(feedback_block(previous_text, lines))
    return replace(request, content=(*request.content, block))


def run_with_repairs[T](
    request: Request,
    proposer: Proposer,
    *,
    parse: Callable[[str], T],
    check: Callable[[T], Sequence[Problem]],
    max_repairs: int = DEFAULT_MAX_REPAIRS,
    on_attempt: Callable[[Attempt], None] | None = None,
) -> RepairResult[T]:
    """Ask, parse, check, and send repairable problems back, at most max_repairs times.

    `parse` returns the parsed answer or raises AnswerError; `check` returns every problem of a
    parsed answer. The loop ends at the first answer with no repairable problem, or after the last
    attempt. `on_attempt` is called as each attempt finishes.

    Raises ProposerError if the proposer fails (on a repair round the message says how many
    completed attempts are discarded) and ProposerError if the final answer still has the wrong
    structure (never fall back to unverified text).
    """
    attempts: list[Attempt] = []
    lines: tuple[str, ...] = ()  # the problem lines that go with the request about to be made
    while True:
        number = len(attempts) + 1
        asked = _with_feedback(request, attempts[-1].response.text, lines) if attempts else request
        try:
            response = proposer.propose(asked)
        except ProposerError as error:
            if not attempts:
                raise
            raise ProposerError(
                f"repair round {number - 1} failed after {len(attempts)} completed attempt(s), "
                f"whose results are discarded: {error}"
            ) from error
        answer: T | AnswerError
        try:
            answer = parse(response.text)
        except AnswerError as error:
            answer = error
            problems = tuple(
                Problem(code="SCHEMA", where="answer", message=violation)
                for violation in error.violations
            )
        else:
            problems = tuple(check(answer))
        attempt = Attempt(
            number=number,
            response=response,
            problems=problems,
            feedback_sent=lines,
        )
        attempts.append(attempt)
        if on_attempt is not None:
            on_attempt(attempt)
        lines = _feedback_lines(problems)
        if lines and number <= max_repairs:
            continue
        # Nothing more is asked: no repair is left, or nothing found can be fixed by the model.
        if isinstance(answer, AnswerError):
            raise ProposerError(
                f"the model's {request.stage} answer still has the wrong structure after {number} "
                f"attempt(s), so none of it was used: {answer}"
            )
        log = AttemptLog(stage=request.stage, attempts=tuple(attempts))
        return RepairResult(parsed=answer, problems=problems, log=log)


def _feedback_lines(problems: Sequence[Problem]) -> tuple[str, ...]:
    """One line for each problem the model can fix, cut to MAX_FEEDBACK_LINES and saying so."""
    lines = [problem.line() for problem in problems if problem.repairable]
    if len(lines) > MAX_FEEDBACK_LINES:
        more = len(lines) - MAX_FEEDBACK_LINES
        lines[MAX_FEEDBACK_LINES:] = [
            f"... and {more} more problems of the same kinds; fix the pattern, not just these"
        ]
    return tuple(lines)
