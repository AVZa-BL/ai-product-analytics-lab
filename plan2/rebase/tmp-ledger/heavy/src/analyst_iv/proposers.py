"""One model interface: a real call and an offline replay.

The three model tasks (image read, mapping, draft) each build a `Request`, and any `Proposer`
answers it, so the checks and the repair loop never depend on which one produced the text. The
real call follows Specwright's: streaming, a JSON-schema output, no tools, credentials only from
the environment the SDK reads. A request carries its own system prompt, content and schema, so
this module names no task's prompt, and of the project it imports `fence` only.
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal, Protocol

from analyst_iv.fence import feedback_block

DEFAULT_MODEL = "claude-opus-5-5"
DEFAULT_EFFORT = "high"  # always sent, with no flag to change it: the default differs by model
MAX_OUTPUT_TOKENS = 32_000  # streaming is mandatory at this size

Task = Literal["image", "map", "draft"]
TASKS: tuple[Task, ...] = ("image", "map", "draft")

REPLAY_FORMAT = "analyst-iv-replay/1"
REPLAY_ORIGIN = "hand-written"  # the only one: nothing records a live answer

Block = dict[str, Any]  # one content block: {"type": "text", ...} or {"type": "image", ...}


@dataclass(frozen=True, kw_only=True)
class Request:
    """Everything one model call needs, except the repair feedback."""

    task: Task
    system: str
    content: tuple[Block, ...]  # user content; an image block, if any, comes before the text
    schema: dict[str, Any]  # JSON schema of the answer; each task's passes tests/schemas.py
    max_tokens: int = MAX_OUTPUT_TOKENS
    image_sha256: str | None = None  # set only for task "image"; ties a replay call to the image


@dataclass(frozen=True, kw_only=True)
class Feedback:
    """A previous answer and what was wrong with it, for a repair round."""

    previous_text: str
    problems: tuple[str, ...]  # lines as Problem.line() writes them


@dataclass(frozen=True, kw_only=True)
class ProposerResponse:
    """The raw answer text (a JSON string) plus bookkeeping."""

    text: str
    model: str | None = None
    usage: dict[str, int] | None = None  # input_tokens, output_tokens


class ProposerError(RuntimeError):
    """The model could not be consulted or gave no usable answer (exit status 4)."""


class Proposer(Protocol):
    """The one interface; feedback is None on the first attempt of a task."""

    def propose(self, request: Request, feedback: Feedback | None) -> ProposerResponse:
        """Answer the request; on a repair round, feedback says what was wrong with the last try."""


@dataclass(frozen=True, kw_only=True)
class ReplayCall:
    """One canned answer: served to the next request of the same task, in file order."""

    task: Task
    text: str
    image_sha256: str | None = None


class ReplayProposer:
    """Serve canned answers per task. No model is called; the request body is not looked at.

    For tests, demos and CI. The answers this repository commits are written by hand; nothing
    records a live answer. A call of task image carries the digest of the image it was written
    for, so that a changed image fails loudly instead of being served a stale answer.
    """

    origin = REPLAY_ORIGIN

    def __init__(self, calls: Sequence[ReplayCall]) -> None:
        self._queues: dict[str, list[ReplayCall]] = {task: [] for task in TASKS}
        for call in calls:
            self._queues[call.task].append(call)
        self._served = dict.fromkeys(TASKS, 0)

    @classmethod
    def from_files(cls, paths: Sequence[str | Path]) -> ReplayProposer:
        """Read replay files and merge their calls per task in file order."""
        return cls([call for path in paths for call in _read_replay_file(path)])

    def propose(self, request: Request, feedback: Feedback | None) -> ProposerResponse:
        """Return the next call of request.task, checking the image digest for task image."""
        queue, served = self._queues[request.task], self._served[request.task]
        if served == len(queue):
            raise ProposerError(
                f"the replay has only {len(queue)} {request.task} call(s), but another was needed"
            )
        call = queue[served]
        if call.image_sha256 != request.image_sha256:
            recorded, this = str(call.image_sha256)[:12], str(request.image_sha256)[:12]
            raise ProposerError(
                f"the replay's {request.task} call {served + 1} was recorded for another image "
                f"(sha256 {recorded}..., this is {this}...)"
            )
        self._served[request.task] = served + 1
        return ProposerResponse(text=call.text, model=f"replay ({self.origin})")


def _read_replay_file(path: str | Path) -> list[ReplayCall]:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError, RecursionError) as error:  # bad UTF-8, bad JSON, a huge number
        raise ProposerError(f"{path}: cannot be read as a replay file: {error}") from error
    if not (
        isinstance(data, dict)
        and data.get("format") == REPLAY_FORMAT
        and data.get("origin") == REPLAY_ORIGIN
        and isinstance(data.get("calls"), list)
    ):
        raise ProposerError(
            f"{path}: a replay file is a JSON object with format '{REPLAY_FORMAT}', "
            f"the origin '{REPLAY_ORIGIN}' and a list of calls"
        )
    return [_replay_call(path, number, raw) for number, raw in enumerate(data["calls"], start=1)]


def _replay_call(path: str | Path, number: int, raw: Any) -> ReplayCall:
    if isinstance(raw, dict):
        task, answer, digest = raw.get("task"), raw.get("answer"), raw.get("image_sha256")
        # An image call carries the digest of its image; every call carries an answer.
        if (
            task in TASKS
            and isinstance(answer, dict | list | str)
            and (isinstance(digest, str) or task != "image")
        ):
            text = answer if isinstance(answer, str) else json.dumps(answer, ensure_ascii=False)
            return ReplayCall(task=task, text=text, image_sha256=digest)
    raise ProposerError(f"{path}: call {number} is not a valid replay call")


def _sdk() -> Any:
    try:
        import anthropic
    except ImportError as error:
        raise ProposerError(
            "the anthropic package is not installed; from the analyst-iv/ folder run: "
            "uv pip install --python .venv/bin/python -e '.[llm]'"
        ) from error
    return anthropic


def _nothing(request: Request) -> str:
    """What a failed call did not do: an image is read, the rest is drafted."""
    return f"nothing was {'read' if request.task == 'image' else 'drafted'}"


class AnthropicProposer:
    """Calls Claude through the official SDK, streaming, with a JSON-schema output.

    Credentials come from the environment the way the SDK resolves them (ANTHROPIC_API_KEY, or a
    profile from `ant auth login`); a key is never taken as an argument or written anywhere. The
    model has no tools. Thinking is left at the model's own setting and depth is set by the effort.
    """

    def __init__(self, *, model: str = DEFAULT_MODEL, client: Any = None) -> None:
        self.model = model
        self._client = client

    def request_body(self, request: Request, feedback: Feedback | None) -> dict[str, Any]:
        """The exact keyword arguments of `client.messages.stream`. Public so tests can look."""
        content = list(request.content)
        if feedback is not None:
            block = feedback_block(feedback.previous_text, feedback.problems)
            content.append({"type": "text", "text": block})
        return {
            "model": self.model,
            "max_tokens": request.max_tokens,
            "system": request.system,
            "messages": [{"role": "user", "content": content}],
            "output_config": {
                "effort": DEFAULT_EFFORT,
                "format": {"type": "json_schema", "schema": request.schema},
            },
        }

    def propose(self, request: Request, feedback: Feedback | None) -> ProposerResponse:
        """Call the API; every failure becomes a ProposerError that says what to do."""
        anthropic = _sdk()
        import httpx2  # a dependency of the SDK, so present whenever the SDK is

        body = self.request_body(request, feedback)
        try:
            client = self._client if self._client is not None else anthropic.Anthropic()
            with client.messages.stream(**body) as stream:
                message = stream.get_final_message()
        except TypeError as error:
            # With no credentials the SDK raises a bare TypeError at request time, not an API
            # error. Only that exact case is translated; any other TypeError is a bug.
            if "Could not resolve authentication method" not in str(error):
                raise
            raise ProposerError(
                "no credentials found. Set ANTHROPIC_API_KEY, or run `ant auth login`; "
                "or use --replay to work from saved answers without a model"
            ) from error
        except anthropic.AuthenticationError as error:
            raise ProposerError(
                "the API rejected the credentials (401). Set ANTHROPIC_API_KEY, or run "
                "`ant auth login`"
            ) from error
        except anthropic.PermissionDeniedError as error:
            raise ProposerError(f"the API denied this request (403): {error}") from error
        except anthropic.NotFoundError as error:
            raise ProposerError(
                f"model {self.model!r} was not found, or is not available to this account "
                f"(404): {error}"
            ) from error
        except anthropic.BadRequestError as error:
            raise ProposerError(f"the API rejected the request (400): {error}") from error
        except anthropic.RateLimitError as error:
            raise ProposerError(
                "rate limited (429) after the SDK's automatic retries; try again later"
            ) from error
        except anthropic.APIStatusError as error:
            raise ProposerError(
                f"the API returned an error (HTTP {error.status_code}): {error}"
            ) from error
        except anthropic.APIConnectionError as error:
            raise ProposerError(f"could not reach the API: {error}") from error
        except httpx2.TransportError as error:
            raise ProposerError(
                "the connection failed while the response was arriving "
                f"({type(error).__name__}: {error}); {_nothing(request)}, try again"
            ) from error
        return self._response(message, request)

    def _response(self, message: Any, request: Request) -> ProposerResponse:
        # Always read stop_reason before content: a refusal or a truncation is not an answer.
        if message.stop_reason == "refusal":
            category = getattr(getattr(message, "stop_details", None), "category", None)
            raise ProposerError(
                "the model declined to answer"
                + (f" (category: {category})" if category else "")
                + f"; {_nothing(request)}"
            )
        if message.stop_reason == "max_tokens":
            raise ProposerError(
                f"the response hit the {request.max_tokens:,}-token output limit and is incomplete"
            )
        if message.stop_reason != "end_turn":
            raise ProposerError(
                f"the response ended with stop_reason {message.stop_reason!r}, "
                "not a finished answer"
            )
        text = "".join(block.text for block in message.content if block.type == "text")
        if not text.strip():
            raise ProposerError("the model returned no text")
        usage = {
            "input_tokens": message.usage.input_tokens,
            "output_tokens": message.usage.output_tokens,
        }
        return ProposerResponse(text=text, model=self.model, usage=usage)
