import sys, copy, json
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline")
from p14_replay import run, REPLAY
s = copy.deepcopy(REPLAY["draft"][0]["sentences"])
s[1]["text"] = "By platform, the change in D1 retention of installs is <b>purely</b> a rate effect | of +0.91 pp [x](http://e.com) `code`\n## Not shown"
code, err, out, md = run("B", s, times=3)
print("exit", code, "stdout", repr(out)); print(err[-700:])
lines = md.splitlines()
print(lines[:5])
j = lines.index("## Not supported") if "## Not supported" in lines else None
print("\n".join(l[:400] for l in lines[j:j+10]) if j else "no Not supported")
print([l for l in lines if l.startswith("## ")])
