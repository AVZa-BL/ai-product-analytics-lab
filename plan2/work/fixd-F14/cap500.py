import sys, json, glob
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixd-F14/s")
from probe import *
rows = [r for f in glob.glob('tests/data/rules/events.json') for r in json.load(open(f))]
base = next(r for r in rows if r['id']=='D6-time')
print(base.keys())
def attempt(text, **over):
    r = dict(base); r['text']=text; r.update(over)
    from tests.rules_harness import run
    return [f"{p.code} {p.message}"[:150] for p in run(r)]
f1 = "is dated 2026-11-19"
for n in (1,2,3,4,5,6,8,10,12,14):
    text = "iOS 3.4 " + " and ".join([f1]*n) + " and precedes the onset of iOS by 4 days."
    print(n, len(text), attempt(text))
print("-- over 400")
for n in (16, 18, 20, 21):
    text = "iOS 3.4 " + " and ".join([f1]*n) + " and precedes the onset of iOS by 4 days."
    print(n, len(text), attempt(text))
# the same as a describes sentence (cap 400)
text = "iOS 3.4 " + " and ".join([f1]*18) + " and precedes the onset of iOS by 4 days."
print("describes", len(text), attempt(text, kind="describes"))
