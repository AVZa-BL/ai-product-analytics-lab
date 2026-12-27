"""The model call and its offline replay. Both answer `propose(request) -> Response`."""

from __future__ import annotations
import anthropic

import base64
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal, Protocol

from analyst_iv.documents import Document

DEFAULT_MODEL = "claude-opus-5-5"
EFFORTS = ("low", "medium", "high", "xhigh", "max")
MAX_OUTPUT_TOKENS = 32_000
# On a safety decline the API re-runs the request on a fallback model it picks by category.
FALLBACK_BETA = "server-side-fallback-2026-07-01"


class ProposerError(RuntimeError):
    """The proposer could not produce a response."""


@dataclass(frozen=True, kw_only=True)
class Request:
    stage: Literal["mapping", "draft"]
    system: str
    content: tuple[dict[str, Any], ...]
    schema: dict[str, Any]


@dataclass(frozen=True, kw_only=True)
class Response:
    text: str
    model: str | None = None


class Proposer(Protocol):
    def propose(self, request: Request) -> Response: ...


def text_block(text: str) -> dict[str, Any]:
    return {"type": "text", "text": text}


def image_block(document: Document) -> dict[str, Any]:
    data = base64.standard_b64encode(document.image or b"").decode("ascii")
    return {
        "type": "image",
        "source": {"type": "base64", "media_type": document.media_type, "data": data},
    }


class ReplayProposer:
    """Canned responses, consumed in order for each stage. No model is called."""

    def __init__(self, responses: dict[str, list[Any]]) -> None:
        self._responses = {
            stage: [r if isinstance(r, str) else json.dumps(r) for r in items]
            for stage, items in responses.items()
        }
        self._next: dict[str, int] = {}

    @classmethod
    def from_file(cls, path: str | Path) -> ReplayProposer:
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
            raise ProposerError(f"{path}: cannot be read as a replay file: {error}") from error
        if not isinstance(data, dict) or not all(isinstance(v, list) for v in data.values()):
            raise ProposerError(f"{path}: a replay file is an object of lists, one per stage")
        return cls(data)

    def propose(self, request: Request) -> Response:
        position = self._next.get(request.stage, 0)
        items = self._responses.get(request.stage, [])
        if position >= len(items):
            raise ProposerError(f"the replay has no further '{request.stage}' response")
        self._next[request.stage] = position + 1
        return Response(text=items[position], model="replay")


class AnthropicProposer:
    """Calls Claude through the official SDK with a JSON-schema output and no tools.

    Credentials come only from the environment the SDK resolves."""

    def __init__(
        self, *, model: str = DEFAULT_MODEL, effort: str = "high", client: Any = None
    ) -> None:
        if effort not in EFFORTS:
            raise ProposerError(f"effort must be one of {list(EFFORTS)}, got {effort!r}")
        self.model, self.effort, self._client = model, effort, client

    def request_body(self, request: Request) -> dict[str, Any]:
        return {
            "model": self.model,
            "max_tokens": MAX_OUTPUT_TOKENS,
            "system": request.system,
            "messages": [{"role": "user", "content": list(request.content)}],
            "output_config": {
                "effort": self.effort,
                "format": {"type": "json_schema", "schema": request.schema},
            },
            "betas": [FALLBACK_BETA],
            "fallbacks": "default",
        }

    def propose(self, request: Request) -> Response:
        try:
            import anthropic
        except ImportError as error:
            raise ProposerError(
                "the anthropic package is not installed: pip install -e '.[llm]'"
            ) from error
        try:
            client = self._client or anthropic.Anthropic()
            with client.beta.messages.stream(**self.request_body(request)) as stream:
                message = stream.get_final_message()
        except TypeError as error:
            if "Could not resolve authentication method" not in str(error):
                raise
            raise ProposerError(
                "no credentials found: run `ant auth login`, set ANTHROPIC_API_KEY, or use --replay"
            ) from error
        except anthropic.AuthenticationError as error:
            raise ProposerError("the API rejected the credentials (401)") from error
        except anthropic.APIStatusError as error:
            raise ProposerError(f"the API returned HTTP {error.status_code}: {error}") from error
        except anthropic.APIConnectionError as error:
            raise ProposerError(f"could not reach the API: {error}") from error
        if message.stop_reason == "refusal":
            raise ProposerError("the model and its fallback declined the request (refusal)")
        if message.stop_reason == "max_tokens":
            raise ProposerError("the response was cut off at the output limit")
        text = "".join(b.text for b in message.content if getattr(b, "type", "") == "text")
        return Response(text=text, model=self.model)
