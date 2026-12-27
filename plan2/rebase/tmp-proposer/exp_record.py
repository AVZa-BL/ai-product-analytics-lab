import json, sys, tempfile
from pathlib import Path
from analyst_iv.proposers import ReplayProposer, Request, text_block
# the shape of diagnosis.json "attempts" (test_report.py of the old sandbox, lines 455-495), reduced
attempts = [
  {"stage": "mapping", "attempts": [{"number": 1, "model": "claude-opus-5-5", "answer": '{"size_quote": "fell 8%"}', "problems": [], "feedback_sent": []}]},
  {"stage": "draft", "attempts": [
      {"number": 1, "model": "claude-opus-5-5", "answer": '{"sentences": [1]}', "problems": ["[V2] S1: x"], "feedback_sent": []},
      {"number": 2, "model": "claude-opus-5-5", "answer": '{"sentences": [2]}', "problems": [], "feedback_sent": ["[V2] S1: x"]}]},
]
replay = {}
for log in attempts:
    replay.setdefault(log["stage"], []).extend(a["answer"] for a in log["attempts"])
f = Path(tempfile.mkdtemp(dir=sys.argv[1])) / "from_live.json"; f.write_text(json.dumps(replay))
r = ReplayProposer.from_file(f)
req = lambda s: Request(stage=s, system="s", content=(text_block("x"),), schema={})
got = {"mapping": [r.propose(req("mapping")).text], "draft": [r.propose(req("draft")).text for _ in range(2)]}
print("recorded answers replay byte for byte:", got == replay)
