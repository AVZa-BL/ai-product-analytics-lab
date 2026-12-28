import sys, os, json, tempfile, io, contextlib
from pathlib import Path
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
from tests.case_data import file_set
from analyst_iv_diagnose.cli import main

files = file_set("A")
print("HEADER:\n" + Path(files["header"]).read_text())
work = Path(tempfile.mkdtemp(prefix="v04-"))
def run(header_text, replay_text, tag, extra_header=None):
    d = work / tag; d.mkdir()
    h = d / "header.md"; h.write_text(header_text)
    r = d / "replay.json"
    if replay_text is not None: r.write_text(replay_text)
    out = d / "out"
    buf = io.StringIO()
    with contextlib.redirect_stderr(buf):
        code = main(["diagnose", "--header", str(h), "--breakdown", str(files["breakdown"]), "--replay", str(r), "--out", str(out)])
    print(tag, "exit", code, "out exists", out.exists(), "|", buf.getvalue().strip().splitlines()[-1][:160])
base = Path(files["header"]).read_text()
lines = base.splitlines()
nocur = "\n".join(l for l in lines if not l.lower().startswith("current"))
print("--- incomplete header")
run(nocur, "not json", "K2_incomplete_bad_replay")
run(nocur, json.dumps({"mapping": [], "draft": []}), "K1_incomplete_ok_replay")
print("--- header with garbage value (bad input)")
bad = base + "\nbogus_key: 1\n"
run(bad, "not json", "B1_bad_header_bad_replay")
run(bad, json.dumps({"draft": []}), "B2_bad_header_ok_replay")
