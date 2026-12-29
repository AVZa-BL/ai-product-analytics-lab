import sys, json, copy
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline")
from p14_replay import run, REPLAY
base = copy.deepcopy(REPLAY["draft"][1]["sentences"])
def tryit(label, mut, times=1):
    s = copy.deepcopy(base); mut(s)
    code, err, out, md = run("C", s, times=times)
    kept = [l for l in md.splitlines() if l.startswith("- S")]
    print("==", label, "exit", code); 
    for l in err.splitlines():
        if "problem" in l or "not supp" in l or "error" in l: print("  ", l[:300])
    for l in md.splitlines():
        if "not supported" in l.lower() or l.startswith("- S"): print("  ", l[:240])
    return md
tryit("plain", lambda s: None)
tryit("claims gate open", lambda s: s[0].__setitem__("text", s[0]["text"] + "; the gate of ev5 is open"))
tryit("claims gate state words", lambda s: s[0].__setitem__("text", s[0]["text"] + "; gate.state open; a product action only after condition 7 is met"))
tryit("claims retention shifted", lambda s: s[0].__setitem__("text", "iOS 3.4 has iOS installs retaining 45.57% at D1 from 2026-11-19 against 42.65% in the 7 days before, a fall in retention."))
tryit("sevens", lambda s: s[0].__setitem__("text", "iOS 3.4 has iOS installs retaining 45.57% at D1 from 2026-11-19 against 42.65% in the 7 days before, nothing is not shown."))
