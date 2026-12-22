import json

import pytest

from analyst_iv.documents import Document
from analyst_iv.proposers import (
    AnthropicProposer,
    ProposerError,
    ReplayProposer,
    Request,
    image_block,
    text_block,
)

REQUEST = Request(stage="draft", system="s", content=(text_block("hi"),), schema={"type": "object"})


def test_replay_returns_responses_in_order_per_stage_then_runs_out():
    replay = ReplayProposer({"draft": [{"a": 1}, "second"], "mapping": [{"m": 1}]})
    assert json.loads(replay.propose(REQUEST).text) == {"a": 1}
    assert replay.propose(REQUEST).text == "second"
    with pytest.raises(ProposerError, match="draft"):
        replay.propose(REQUEST)


def test_replay_file_must_be_an_object(tmp_path):
    path = tmp_path / "r.json"
    path.write_text("[1]", encoding="utf-8")
    with pytest.raises(ProposerError, match="replay"):
        ReplayProposer.from_file(path)


def test_a_deeply_nested_replay_file_is_a_proposer_error(tmp_path):
    path = tmp_path / "deep.json"
    path.write_text("[" * 200_000, encoding="utf-8")
    with pytest.raises(ProposerError, match="replay"):
        ReplayProposer.from_file(path)


def test_request_body_has_the_schema_and_image_blocks():
    proposer = AnthropicProposer()
    doc = Document(name="c.png", text="", image=b"abc", media_type="image/png")
    body = proposer.request_body(
        Request(stage="draft", system="sys", content=(image_block(doc),), schema={"type": "object"})
    )
    assert body["model"] == "claude-opus-5-5" and body["system"] == "sys"
    block = body["messages"][0]["content"][0]
    assert block["type"] == "image" and block["source"]["media_type"] == "image/png"
    assert body["output_config"]["format"]["schema"] == {"type": "object"}


def test_a_missing_sdk_or_credential_is_a_proposer_error():
    class NoCredentials:
        class messages:  # noqa: N801
            @staticmethod
            def stream(**_):
                raise TypeError("Could not resolve authentication method")

    with pytest.raises(ProposerError, match="credentials"):
        AnthropicProposer(client=NoCredentials()).propose(REQUEST)
