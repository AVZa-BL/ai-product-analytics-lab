import json, os, socket, sys, tempfile
from pathlib import Path
from analyst_iv.proposers import (AnthropicProposer, ProposerError, ReplayProposer, Request, text_block)
from analyst_iv_diagnose.repair import AnswerError, run_with_repairs

def req(stage): return Request(stage=stage, system="s", content=(text_block("x"),), schema={"type": "object"})

print("E1a any stage string is served at runtime:", ReplayProposer({"premise": ["a"], "weird": [{"k": 1}]}).propose(req("premise")).text)
# E1b the live adapter never reads the stage
body_a = AnthropicProposer().request_body(req("mapping")); body_b = AnthropicProposer().request_body(req("premise"))
print("E1b request_body identical for 'mapping' and 'premise':", body_a == body_b)
# E1c effort and model defaults
a = AnthropicProposer(); print("E1c default model/effort:", a.model, a.effort)
# E6 body of a repair request
rb = AnthropicProposer().request_body(_with_feedback(req("draft"), '{"a": 1}', ["[V2] S1: bad"]))
blocks = rb["messages"][0]["content"]
print("E6 blocks:", [b["type"] for b in blocks], "| last block starts:", blocks[-1]["text"][:60].replace("\n", " "), "| schema same:", rb["output_config"]["format"]["schema"] == {"type": "object"})

# E7 replay file: object of lists keyed by stage; items are objects or strings
d = Path(tempfile.mkdtemp(dir=sys.argv[1]))
f = d / "clean.json"
f.write_text(json.dumps({"mapping": [{"size_quote": "fell 8%"}], "draft": ["not json", {"sentences": []}]}))
replay = ReplayProposer.from_file(f)
print("E7 mapping:", replay.propose(req("mapping")).text, "| model:", replay.propose(req("draft")).model)
print("E7 draft 2nd:", replay.propose(req("draft")).text)
# E7b a heavy-format file (format/origin/calls) is refused by main's reader
g = d / "heavy.json"; g.write_text(json.dumps({"format": "analyst-iv-replay/1", "origin": "hand-written", "calls": [{"task": "map", "answer": {}}]}))
try: ReplayProposer.from_file(g)
except ProposerError as e: print("E7b heavy format refused:", str(e)[-70:])
# E7c an origin label inside a main-format file is refused too
h = d / "label.json"; h.write_text(json.dumps({"origin": "hand-written", "draft": []}))
try: ReplayProposer.from_file(h)
except ProposerError as e: print("E7c a string label refused:", str(e)[-70:])
# E7d a typo stage is silent unless asked; an asked stage with nothing is loud
i = d / "typo.json"; i.write_text(json.dumps({"premise": [{}], "draft": [{}]}))
r = ReplayProposer.from_file(i)
try: r.propose(req("mapping"))
except ProposerError as e: print("E7d missing stage is loud:", e)
