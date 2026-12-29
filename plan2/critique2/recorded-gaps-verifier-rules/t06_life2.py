import sys, json, copy
sys.path.insert(0,'.')
from lib import *
rows = json.load(open('copy/tests/data/rules/retention_words.json'))
fx = fixture("case")
M = 'movement|metric="D1 retention of installs"|win="W1"|seg="all"|age="1"|stat="change_pp"'
DEF = rows[17]['cites'][3]
words = ["hazard", "survival", "churn faster", "lifetime", "left the game", "players left", "quit", "lost for good", "gone for good", "abandoned", "individual players", "individual users", "final", "settled", "locked"]
acc = []
for w in words:
    text = f"D1 retention of installs fell by 2.08 pp in the current week, and the {w} reading holds."
    r = copy.deepcopy(rows[17]); r['text']=text; r['cites']=[M, DEF]
    ps = run_row(fx, r)
    msgs = '; '.join(p.code+' '+p.message[:70] for p in ps)
    print(f"{'ACCEPT' if not ps else 'refuse'} {w:18} {msgs[:150]}")
    if not ps: acc.append(w)
print(len(acc), "of", len(words), "accepted in a retention-only sentence:", acc)
