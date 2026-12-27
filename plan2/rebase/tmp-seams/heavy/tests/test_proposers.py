"""Does the model layer send the request the API expects, refuse what is not a finished answer,
say what to do when a call fails, and replay a saved answer only for the request it belongs to?

The real SDK runs against a mocked HTTP transport, so its own request building, stream parser and
error classes are under test and no key or network is needed. A mocked transport cannot show what
the API itself rejects (a schema it will not compile, an image block together with a structured
output); only a live run can.
"""

import base64
import copy
import hashlib
import json
import re
import sys
from types import SimpleNamespace
from typing import Any

import anthropic
import httpx2
import pytest

from analyst_iv.fence import feedback_block
from analyst_iv.proposers import (
    REPLAY_FORMAT,
    AnthropicProposer,
    Feedback,
    ProposerError,
    ReplayCall,
    ReplayProposer,
    Request,
)
from tests.schemas import api_schema_problems, assert_api_schema

MINUS = "\N{MINUS SIGN}"
FIRST_IMAGE = hashlib.sha256(b"first image").hexdigest()
SECOND_IMAGE = hashlib.sha256(b"second image").hexdigest()
IMAGE_BLOCK = {
    "type": "image",
    "source": {
        "type": "base64",
        "media_type": "image/png",
        "data": base64.b64encode(b"not really an image").decode(),
    },
}
TEXT_BLOCK = {"type": "text", "text": "Return only the JSON object."}
# A schema inside the subset of the API (see tests/schemas.py); the schema tests start from it.
SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "figures": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "label": {"type": "string"},
                    "text": {"type": "string"},
                    "kind": {"type": "string", "enum": ["percent", "none"]},
                    "approximate": {"type": "boolean"},
                },
                "required": ["label", "text", "kind", "approximate"],
                "additionalProperties": False,
            },
        },
        "unreadable": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["figures", "unreadable"],
    "additionalProperties": False,
}


def request(task: str = "draft", **changes: Any) -> Request:
    fields: dict[str, Any] = {
        "task": task,
        "system": "Answer with one JSON object.",
        "content": (TEXT_BLOCK,),
        "schema": SCHEMA,
    }
    return Request(**{**fields, **changes})


# The SDK runs for real; only the socket is replaced, by a transport that answers from memory.


def sse(events: list[tuple[str, dict]]) -> bytes:
    return "".join(f"event: {name}\ndata: {json.dumps(data)}\n\n" for name, data in events).encode()


def message_events(
    *texts: str,
    stop_reason: str = "end_turn",
    details: dict | None = None,
    thinking: str | None = None,
) -> list[tuple[str, dict]]:
    """The events of one streamed answer: a thinking block if asked, then one text block each."""
    message = {
        "id": "msg_1",
        "type": "message",
        "role": "assistant",
        "model": "claude-opus-5-5",
        "content": [],
        "stop_reason": None,
        "stop_sequence": None,
        "usage": {"input_tokens": 1200, "output_tokens": 1},
    }
    events: list[tuple[str, dict]] = [
        ("message_start", {"type": "message_start", "message": message})
    ]
    blocks = ([("thinking", thinking)] if thinking is not None else []) + [
        ("text", t) for t in texts
    ]
    for index, (kind, value) in enumerate(blocks):
        start = {"type": "text", "text": ""}
        delta = {"type": "text_delta", "text": value}
        if kind == "thinking":
            start = {"type": "thinking", "thinking": "", "signature": ""}
            delta = {"type": "thinking_delta", "thinking": value}
        events += [
            (
                "content_block_start",
                {"type": "content_block_start", "index": index, "content_block": start},
            ),
            (
                "content_block_delta",
                {"type": "content_block_delta", "index": index, "delta": delta},
            ),
            ("content_block_stop", {"type": "content_block_stop", "index": index}),
        ]
    finish = {"stop_reason": stop_reason, "stop_sequence": None}
    if details is not None:
        finish["stop_details"] = details
    events += [
        (
            "message_delta",
            {"type": "message_delta", "delta": finish, "usage": {"output_tokens": 345}},
        ),
        ("message_stop", {"type": "message_stop"}),
    ]
    return events


def make(handler: Any, **settings: Any) -> AnthropicProposer:
    client = anthropic.Anthropic(
        api_key="test-key",
        max_retries=0,
        http_client=anthropic.DefaultHttpxClient(transport=httpx2.MockTransport(handler)),
    )
    return AnthropicProposer(client=client, **settings)


def ok(events: list[tuple[str, dict]]) -> Any:
    return lambda http_request: httpx2.Response(
        200, headers={"content-type": "text/event-stream"}, content=sse(events)
    )


def error(status: int, kind: str) -> Any:
    body = {"type": "error", "error": {"type": kind, "message": "nope"}}
    return lambda http_request: httpx2.Response(status, json=body)


def test_a_finished_answer_is_the_text_blocks_joined_with_the_model_and_the_usage() -> None:
    events = message_events('{"figures": ', "[]}", thinking="Let me think.")

    response = make(ok(events)).propose(request(), None)

    assert response.text == '{"figures": []}'  # the thinking block is not part of the answer
    assert response.model == "claude-opus-5-5"
    assert response.usage == {"input_tokens": 1200, "output_tokens": 345}  # from the last event


@pytest.mark.parametrize(
    ("task", "content", "settings", "limit", "feedback"),
    [
        pytest.param("draft", (TEXT_BLOCK,), {}, {}, None, id="text-task-defaults"),
        pytest.param(
            "image",
            (IMAGE_BLOCK, TEXT_BLOCK),
            {"model": "claude-sonnet-5-5"},
            {"max_tokens": 4321},
            Feedback(previous_text='{"figures": []}', problems=("[IMAGE] answer: no figures",)),
            id="image-task-custom-model-and-limit-with-feedback",
        ),
    ],
)
def test_the_request_on_the_wire(task, content, settings, limit, feedback) -> None:
    seen: dict[str, Any] = {}

    def handler(http_request):
        seen["url"], seen["body"] = str(http_request.url), json.loads(http_request.content)
        return ok(message_events("{}"))(http_request)

    asked = request(task, content=content, **limit)
    proposer = make(handler, **settings)

    proposer.propose(asked, feedback)

    body = seen["body"]
    assert seen["url"].endswith("/v1/messages")
    assert body.pop("stream") is True  # 32,000 tokens may take longer than the API waits
    assert body == proposer.request_body(asked, feedback)  # what is sent is what is reported
    assert body["model"] == settings.get("model", "claude-opus-5-5")
    assert body["output_config"] == {
        "effort": "high",  # always sent: the default differs by model
        "format": {"type": "json_schema", "schema": SCHEMA},
    }
    assert (body["max_tokens"], body["system"]) == (limit.get("max_tokens", 32_000), asked.system)
    # One user message: the request's blocks in their order (an image before the text), then the
    # repair block, and nothing else.
    repair = []
    if feedback is not None:
        repair = [
            {"type": "text", "text": feedback_block(feedback.previous_text, feedback.problems)}
        ]
    assert body["messages"] == [{"role": "user", "content": [*content, *repair]}]
    # A forced tool_choice is HTTP 400 on the default models, and the SDK forwards it untouched.
    for never in ("tools", "tool_choice", "thinking", "temperature", "top_p", "top_k"):
        assert never not in body


@pytest.mark.parametrize(
    ("task", "events", "message"),
    [
        pytest.param(
            "draft",
            message_events('{"sentences": [', stop_reason="max_tokens"),
            "the response hit the 1,234-token output limit and is incomplete",
            id="cut-off",
        ),
        pytest.param(
            "draft",
            message_events("{", stop_reason="model_context_window_exceeded"),
            "the response ended with stop_reason 'model_context_window_exceeded', "
            "not a finished answer",
            id="other-stop-reason",
        ),
        pytest.param("draft", message_events("   "), "the model returned no text", id="no-text"),
        pytest.param(
            "draft",
            message_events(
                stop_reason="refusal",
                details={"type": "refusal", "category": "cyber", "explanation": "declined"},
            ),
            "the model declined to answer (category: cyber); nothing was drafted",
            id="refusal-with-a-category",
        ),
        pytest.param(
            "image",
            message_events(stop_reason="refusal"),
            "the model declined to answer; nothing was read",
            id="refusal-of-an-image-read",
        ),
    ],
)
def test_an_unfinished_or_empty_answer_is_an_error_and_never_an_answer(
    task, events, message
) -> None:
    with pytest.raises(ProposerError) as caught:
        make(ok(events)).propose(request(task, max_tokens=1234), None)

    assert str(caught.value) == message


@pytest.mark.parametrize(
    ("status", "kind", "message"),
    [
        pytest.param(
            400, "invalid_request_error", "the API rejected the request (400): ", id="400"
        ),
        pytest.param(
            401,
            "authentication_error",
            "the API rejected the credentials (401). "
            "Set ANTHROPIC_API_KEY, or run `ant auth login`",
            id="401",
        ),
        pytest.param(403, "permission_error", "the API denied this request (403): ", id="403"),
        pytest.param(
            404,
            "not_found_error",
            "model 'claude-sonnet-5-5' was not found, or is not available to this account (404): ",
            id="404",
        ),
        pytest.param(
            429,
            "rate_limit_error",
            "rate limited (429) after the SDK's automatic retries; try again later",
            id="429",
        ),
        pytest.param(500, "api_error", "the API returned an error (HTTP 500): ", id="500"),
    ],
)
def test_an_api_error_says_what_to_do(status: int, kind: str, message: str) -> None:
    with pytest.raises(ProposerError) as caught:
        make(error(status, kind), model="claude-sonnet-5-5").propose(request(), None)

    assert str(caught.value).startswith(message)


def test_a_lost_connection_is_reported_before_and_during_the_response() -> None:
    def refused(http_request):
        raise httpx2.ConnectError("no route", request=http_request)

    class Dropping(httpx2.SyncByteStream):
        def __iter__(self):
            yield sse(message_events("{")[:3])
            raise httpx2.ConnectError("connection lost")

    def drops(http_request):
        return httpx2.Response(
            200, headers={"content-type": "text/event-stream"}, stream=Dropping()
        )

    with pytest.raises(ProposerError, match="^could not reach the API: "):
        make(refused).propose(request(), None)
    with pytest.raises(ProposerError) as caught:
        make(drops).propose(request("image"), None)
    assert str(caught.value) == (
        "the connection failed while the response was arriving "
        "(ConnectError: connection lost); nothing was read, try again"
    )


def test_without_credentials_or_without_the_sdk_the_error_says_what_to_do(monkeypatch) -> None:
    with pytest.raises(ProposerError) as caught:
        AnthropicProposer().propose(request(), None)
    assert str(caught.value) == (
        "no credentials found. Set ANTHROPIC_API_KEY, or run `ant auth login`; "
        "or use --replay to work from saved answers without a model"
    )

    monkeypatch.setitem(sys.modules, "anthropic", None)
    with pytest.raises(ProposerError) as caught:
        AnthropicProposer().propose(request(), None)
    assert str(caught.value) == (
        "the anthropic package is not installed; "
        "from the analyst-iv/ folder run: uv pip install --python .venv/bin/python -e '.[llm]'"
    )


def test_a_type_error_that_is_not_the_missing_credentials_is_a_bug_and_stays_one() -> None:
    def broken(**body):
        raise TypeError("unsupported operand type(s) for +: 'int' and 'str'")

    client = SimpleNamespace(messages=SimpleNamespace(stream=broken))

    with pytest.raises(TypeError, match="unsupported operand"):
        AnthropicProposer(client=client).propose(request(), None)


# The replay: saved answers, served per task, for the request they were saved for.


def write_replay(path, calls: list[dict]) -> Any:
    path.write_text(json.dumps({"format": REPLAY_FORMAT, "origin": "hand-written", "calls": calls}))
    return path


@pytest.mark.parametrize(
    ("before", "asked", "message"),
    [
        pytest.param(
            [request("map")],
            request("map"),
            "the replay has only 1 map call(s), but another was needed",
            id="used-up",
        ),
        pytest.param(
            [],
            request("image", image_sha256=SECOND_IMAGE),
            "the replay's image call 1 was recorded for another image "
            f"(sha256 {FIRST_IMAGE[:12]}..., this is {SECOND_IMAGE[:12]}...)",
            id="another-image",
        ),
        pytest.param(
            [request("image", image_sha256=FIRST_IMAGE)],
            request("image", image_sha256=FIRST_IMAGE),
            "the replay's image call 2 was recorded for another image "
            f"(sha256 {SECOND_IMAGE[:12]}..., this is {FIRST_IMAGE[:12]}...)",
            id="the-second-image-call-is-checked-too",
        ),
    ],
)
def test_a_replay_that_cannot_serve_a_request_says_why(before, asked, message) -> None:
    replay = ReplayProposer(
        [
            ReplayCall(task="map", text="map 1"),
            ReplayCall(task="image", text="image 1", image_sha256=FIRST_IMAGE),
            ReplayCall(task="image", text="image 2", image_sha256=SECOND_IMAGE),
        ]
    )
    for one in before:
        replay.propose(one, None)

    with pytest.raises(ProposerError) as caught:
        replay.propose(asked, None)

    assert str(caught.value) == message


def test_replay_files_are_merged_per_task_and_each_answer_is_kept_as_written(tmp_path) -> None:
    first = write_replay(
        tmp_path / "first.json",
        [
            {"task": "map", "answer": {"figure": f"{MINUS}3.2%"}},
            {"task": "draft", "answer": "{ not json"},
            {"task": "image", "image_sha256": FIRST_IMAGE, "answer": ["x"]},
        ],
    )
    second = write_replay(tmp_path / "second.json", [{"task": "map", "answer": "second map"}])

    merged = ReplayProposer.from_files([first, second])
    repair = Feedback(previous_text="old", problems=("[V1] S1: nothing cited",))
    # Asked in another order than the files hold them, once with feedback, which changes nothing.
    served = [
        merged.propose(request("map"), None),
        merged.propose(request("map"), repair),
        merged.propose(request("draft"), None),
        merged.propose(request("image", image_sha256=FIRST_IMAGE), None),
    ]

    # An object or a list is written out as JSON, a string is handed over as it is, malformed
    # or not, so that a bad answer can be replayed.
    assert [response.text for response in served] == [
        f'{{"figure": "{MINUS}3.2%"}}',
        "second map",
        "{ not json",
        '["x"]',
    ]
    assert {response.model for response in served} == {"replay (hand-written)"}
    assert merged.origin == "hand-written"


WRONG_FORMAT = (  # it names the one origin that is accepted, so that no other is a riddle
    f"a replay file is a JSON object with format '{REPLAY_FORMAT}', the origin 'hand-written' "
    "and a list of calls"
)


def replay_text(**changes: Any) -> str:
    whole = {
        "format": REPLAY_FORMAT,
        "origin": "hand-written",
        "calls": [{"task": "map", "answer": {}}],
    }
    return json.dumps({**whole, **changes})


@pytest.mark.parametrize(
    ("content", "message"),
    [
        pytest.param(None, "cannot be read as a replay file: ", id="no-such-file"),
        pytest.param("{ not json", "cannot be read as a replay file: ", id="not-json"),
        pytest.param(
            '{"calls": ' + "9" * 5000 + "}", "cannot be read as a replay file: ", id="a-long-number"
        ),
        pytest.param("[" * 100_000, "cannot be read as a replay file: ", id="nested-too-deep"),
        pytest.param("[]", WRONG_FORMAT, id="a-list"),
        pytest.param(replay_text(format="analyst-iv-replay/2"), WRONG_FORMAT, id="another-format"),
        pytest.param(replay_text(origin="recorded"), WRONG_FORMAT, id="an-origin-nothing-makes"),
        pytest.param(replay_text(calls={"task": "map"}), WRONG_FORMAT, id="calls-is-not-a-list"),
        pytest.param(
            replay_text(calls=[{"task": "chat", "answer": {}}]),
            "call 1 is not a valid replay call",
            id="an-unknown-task",
        ),
        pytest.param(
            replay_text(calls=[{"task": "map", "answer": {}}, {"task": "draft"}]),
            "call 2 is not a valid replay call",
            id="no-answer",
        ),
        pytest.param(
            replay_text(calls=[{"task": "map", "answer": 7}]),
            "call 1 is not a valid replay call",
            id="an-answer-that-is-a-number",
        ),
        pytest.param(
            replay_text(calls=[{"task": "image", "answer": {}}]),
            "call 1 is not a valid replay call",
            id="an-image-call-without-the-digest",
        ),
    ],
)
def test_a_bad_replay_file_is_refused_and_named(tmp_path, content, message) -> None:
    good = tmp_path / "good.json"
    good.write_text(replay_text())
    bad = tmp_path / "bad.json"
    if content is not None:
        bad.write_text(content)

    with pytest.raises(ProposerError) as caught:
        ReplayProposer.from_files([good, bad])

    assert str(caught.value).startswith(f"{bad}: ") and message in str(caught.value)


# The schema checker that the tasks share is itself a test helper, so it is tested once here.


def test_a_schema_inside_the_subset_passes() -> None:
    assert api_schema_problems(SCHEMA) == []
    assert_api_schema(SCHEMA)


def figure(schema: dict) -> dict:
    """The object that describes one figure of the image answer."""
    return schema["properties"]["figures"]["items"]


def text_of(schema: dict) -> dict:
    return figure(schema)["properties"]["text"]


def add_property(schema: dict, name: str) -> None:
    figure(schema)["properties"][name] = {"type": "string"}
    figure(schema)["required"].append(name)


@pytest.mark.parametrize(
    ("change", "message"),
    [
        pytest.param(
            lambda s: figure(s).update(additionalProperties=True),
            "additionalProperties",
            id="an-open-object",
        ),
        pytest.param(
            lambda s: figure(s)["required"].remove("approximate"),
            "every property must be required",
            id="an-optional-property",
        ),
        pytest.param(
            lambda s: text_of(s).update(type=["string", "null"]),
            "no union and no null",
            id="a-union-of-types",
        ),
        pytest.param(
            lambda s: figure(s)["properties"]["kind"]["enum"].append(None),
            "an enum lists strings",
            id="a-null-enum-member",
        ),
        pytest.param(lambda s: text_of(s).update(pattern="^[0-9]+$"), "'pattern'", id="pattern"),
        pytest.param(
            lambda s: add_property(s, "reasoning"),
            "must not be named 'reasoning'",
            id="a-property-named-reasoning",
        ),
    ],
)
def test_a_schema_outside_the_subset_is_refused_with_the_reason(change, message) -> None:
    schema = copy.deepcopy(SCHEMA)
    change(schema)

    problems = api_schema_problems(schema)

    assert len(problems) == 1 and message in problems[0]
    with pytest.raises(AssertionError, match=re.escape(problems[0])):
        assert_api_schema(schema)
