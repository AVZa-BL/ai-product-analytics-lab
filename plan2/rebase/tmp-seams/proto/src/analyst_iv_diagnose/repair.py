"""The repair loop that every model task goes through: the premise and the draft.

One attempt is a model call, a strict parse of the answer and the caller's checks. What the model
can fix goes back to it, with its previous answer, as lines of problems; that happens at most
`max_repairs` times, so at most `max_repairs + 1` calls. An answer whose structure is wrong goes
back the same way, and if the last one is still wrong the run ends: nothing is ever read from text
that did not parse. What is left after the last attempt is handed back as it is. The loop never
drops or edits anything itself; the caller asks a question or drops a sentence. The request is
built once by the caller, and only the feedback changes from one call to the next.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace

from analyst_iv.proposers import Proposer, ProposerError, Request, Response, text_block

from analyst_iv_diagnose.fence import feedback_block
from analyst_iv_diagnose.problems import Problem

DEFAULT_MAX_REPAIRS = 2  # pinned by a test: "at most 2 repairs" (spec) means 3 calls at most
MAX_FEEDBACK_LINES = 40


class AnswerError(ValueError):
    """A model answer has the wrong structure; `violations` lists every violation, not the first."""

    def __init__(self, violations: Sequence[str]) -> None:
        super().__init__("; ".join(violations))
        self.violations: tuple[str, ...] = tuple(violations)


@dataclass(frozen=True, kw_only=True)
class Attempt:
    """One model call: the raw answer, the problems found in it, what was sent back."""

    task: str  # the request's stage: "premise" or "draft"
    subject: str | None  # None; kept so that a task may later repeat for one subject
    number: int  # 1-based
    response: Response
    # All the problems of this answer, the unfixable too; "SCHEMA" ones when it did not parse.
    problems: tuple[Problem, ...]
    feedback_sent: tuple[str, ...]  # the lines sent with this attempt (empty for attempt 1)


@dataclass(frozen=True, kw_only=True)
class AttemptLog:
    """All attempts of one task."""

    task: str  # "premise" or "draft"
    subject: str | None  # None
    attempts: tuple[Attempt, ...]


@dataclass(frozen=True, kw_only=True)
class RepairResult[T]:
    """The final parsed answer and the problems still present in it."""

    parsed: T
    problems: tuple[Problem, ...]  # what is left after the last attempt (may be empty)
    log: AttemptLog


def run_with_repairs[T](
    request: Request,
    proposer: Proposer,
    *,
    parse: Callable[[str], T],
    check: Callable[[T], Sequence[Problem]],
    max_repairs: int = DEFAULT_MAX_REPAIRS,
    subject: str | None = None,
    on_attempt: Callable[[Attempt], None] | None = None,
) -> RepairResult[T]:
    """Ask, parse, check, and send repairable problems back, at most max_repairs times.

    `parse` returns the parsed answer or raises AnswerError; `check` returns every problem of a
    parsed answer. The loop ends at the first answer with no repairable problem, or after the last
    attempt. `on_attempt` is called as each attempt finishes, so progress shows even if a later
    round fails.

    Raises ProposerError if the proposer fails (on a repair round the message says how many
    completed attempts are discarded) and ProposerError if the final answer still has the wrong
    structure (never fall back to unverified text).
    """
    attempts: list[Attempt] = []
    lines: tuple[str, ...] = ()  # the problem lines that go with the request about to be made
    while True:
        number = len(attempts) + 1
        asked = request
        if attempts:  # the proposer takes no feedback: the repair block is one more content block
            block = text_block(feedback_block(attempts[-1].response.text, lines))
            asked = replace(request, content=(*request.content, block))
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
            task=request.stage,
            subject=subject,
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
            label = f"{request.stage} {subject}" if subject else request.stage
            raise ProposerError(
                f"the model's {label} answer still has the wrong structure after {number} "
                f"attempt(s), so none of it was used: {answer}"
            )
        log = AttemptLog(task=request.stage, subject=subject, attempts=tuple(attempts))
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
