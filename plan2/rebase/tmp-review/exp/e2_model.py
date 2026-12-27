"""E2: the model layer: main's real ReplayProposer + the owned repair loop + premise/draft requests."""
import base64
import json
import sys

from analyst_iv.proposers import (AnthropicProposer, ProposerError, ReplayProposer, Request,
                                  Response, text_block)
from analyst_iv.documents import Document

from analyst_iv_diagnose.fence import fence
from analyst_iv_diagnose.ledger import Fact, build_ledger
from analyst_iv_diagnose.premise import PREMISE_FIELDS, run_premise, premise_request
from analyst_iv_diagnose.problems import Problem
from analyst_iv_diagnose.repair import AnswerError, run_with_repairs

class Spy:
    def __init__(self, inner):
        self.inner, self.asked = inner, []
    def propose(self, request):
        self.asked.append(request)
        return self.inner.propose(request)

brief = build_ledger(
    Fact(label="", text=t, file="brief.md", location=f"paragraph {n}", trust="parsed")
    for n, t in enumerate(["Daily active players (DAU) fell 8% week over week.",
                           "iOS looks worst. We think the new tutorial caused it."], start=1))

good = {"size_quote": "fell 8% week over week", "direction_quote": "fell 8% week over week",
        "segment_quote": "iOS looks worst", "cause_quote": "the new tutorial caused it",
        "other_metric_quote": ""}
bad = {k: v for k, v in good.items() if k != "cause_quote"}          # a structure error

# one shared replay for both stages, as the CLI would load it from ONE file
replay = ReplayProposer({"mapping": [bad, good], "draft": ["D1", "D2"]})
spy = Spy(replay)
quotes, log = run_premise(brief, spy, metric="DAU", max_repairs=2)
print("premise: calls", len(spy.asked), "log.stage", log.stage, "models", [a.response.model for a in log.attempts])
print("premise: feedback_sent attempt2:", log.attempts[1].feedback_sent)
second = spy.asked[1]
print("premise: stages", [r.stage for r in spy.asked], "blocks per request", [len(r.content) for r in spy.asked])
print("premise: second request last block starts:", second.content[-1]["text"][:60].replace("\n", " "))
print("premise: first block identical object:", second.content[0] is spy.asked[0].content[0])
print("premise: schema identical:", second.schema == spy.asked[0].schema, " system identical:", second.system == spy.asked[0].system)
print("premise: previous answer fenced inside block:", fence("previous answer", json.dumps(bad)) in second.content[-1]["text"])
# the draft stage is untouched by the premise's repair
print("draft answers still unread:", replay.propose(Request(stage="draft", system="s", content=(), schema={})).text)

# --- the draft stage with a repair round (loop is stage-agnostic; test_repair only ever uses 'mapping')
replay2 = ReplayProposer({"mapping": ["M"], "draft": ['{"sentences": []}', '{"sentences": ["ok"]}']})
spy2 = Spy(replay2)
def parse(text):
    d = json.loads(text)
    if not d["sentences"]:
        raise AnswerError(["no sentences"])
    return d
req = Request(stage="draft", system="sys", content=(text_block(fence("evidence ledger", brief.render())), text_block("ask")), schema={"type": "object"})
res = run_with_repairs(req, spy2, parse=parse, check=lambda d: ())
print("draft: calls", len(spy2.asked), "log.stage", res.log.stage, "feedback", res.log.attempts[1].feedback_sent, "parsed", res.parsed)

# --- an image block in the request content (slice 2 never builds one; main's image_block is not imported)
doc = Document.__dataclass_fields__.keys()
print("Document fields:", list(doc))
png = base64.standard_b64encode(b"\x89PNG....").decode()
image = {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": png}}
req_img = Request(stage="mapping", system="sys", content=(text_block("look"), image), schema={"type": "object"})
replay3 = ReplayProposer({"mapping": ["[]", '{"n": 1}']})
spy3 = Spy(replay3)
res3 = run_with_repairs(req_img, spy3, parse=lambda t: json.loads(t) if json.loads(t) != [] else (_ for _ in ()).throw(AnswerError(["empty"])), check=lambda d: ())
r2 = spy3.asked[1]
print("image: content types in repair request:", [b["type"] for b in r2.content], "image block same object:", r2.content[1] is image)
body = AnthropicProposer(client=object()).request_body(r2)
print("image: API body message block types:", [b["type"] for b in body["messages"][0]["content"]], "max_tokens", body["max_tokens"], "betas", body["betas"])
# note: the feedback block lands AFTER the image: the model reads the image, then the correction
# the API body for a plain premise repair request
body = AnthropicProposer(client=object()).request_body(second)
print("API body keys:", list(body), "| messages:", len(body["messages"]), "| content blocks:", len(body["messages"][0]["content"]))
print("API body is JSON-serialisable:", bool(json.dumps(body)))

# --- ReplayProposer behaviours the rules rely on
print("served model:", ReplayProposer({"draft": ["x"]}).propose(Request(stage="draft", system="", content=(), schema={})).model)
try:
    ReplayProposer({"draft": []}).propose(Request(stage="mapping", system="", content=(), schema={}))
except ProposerError as e:
    print("missing stage ->", e)
# an unknown stage name passes at runtime (no check at construction)
print("unknown stage key accepted at construction:", bool(ReplayProposer({"premise": ["x"]})))
# replay served per stage independent of content
r = ReplayProposer({"mapping": [{"a": 1}, "raw", None, 3]})
print([r.propose(Request(stage="mapping", system="", content=(), schema={})).text for _ in range(4)])
