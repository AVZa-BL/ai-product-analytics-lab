import sys, copy, json
sys.path.insert(0,'.')
from lib import *
rows = json.load(open('copy/tests/data/rules/retention_words.json'))
fx = fixture("retention6w")
L = [e.location for e in fx.ledger]
def loc(fam, stat, seg="all"):
    for l in L:
        if l.split('|')[0]==fam and f'stat="{stat}"' in l and ('D1 retention' in l or fam in ("looks","window")) and (f'seg="{seg}"' in l or fam in ("looks","window")) and (fam in ("looks","window") or 'win="W1"' in l): return l
    raise KeyError((fam,stat))
def go(label, text, cites, section="range"):
    r = copy.deepcopy(rows[17]); r.update(text=text, cites=[loc(*c.split('.')) for c in cites], section=section)
    ps = run_row(fx, r)
    print(f"{'accept' if not ps else 'refuse':6} {label:32} " + ("" if not ps else "| " + "; ".join(p.code+" "+p.message[:90] for p in ps[:2])))
R = ["range.current","range.n","range.median","range.p_min","looks.m","retention.definition"]
go("range sentence (honest)", "The change of -2.08 pp in D1 retention of installs is larger than all 4 earlier changes, measured from the median of the 4 and this change, 0.47 pp; the smallest p this check can give with 4 earlier changes is 0.2000.", R)
go("same, section where", "The change of -2.08 pp in D1 retention of installs is larger than all 4 earlier changes, measured from the median of the 4 and this change, 0.47 pp; the smallest p this check can give with 4 earlier changes is 0.2000.", R, section="where")
go("range sentence in pp median 0.4727", "The change of -2.08 pp in D1 retention of installs is larger than all 4 earlier changes, measured from the median of the 4 and this change, 0.4727 pp; the smallest p this check can give with 4 earlier changes is 0.2000.", R)
go("range, median with sign omitted", "The change of -2.08 pp in D1 retention of installs is larger than all 4 earlier changes, measured from the median of the 4 and this change, +0.47 pp; the smallest p this check can give with 4 earlier changes is 0.2000.", R)
go("range with unusual (n=4)", "The change of -2.08 pp in D1 retention of installs is unusual: larger than all 4 earlier changes, measured from the median of the 4 and this change, 0.47 pp; the smallest p this check can give with 4 earlier changes is 0.2000.", R)
print("--- variants of the median figure (mutant with age fixed)")
for m in ["0.004727", "0.4727", "0.47 pp", "0.47", "0.4727%", "0.0047"]:
    go(f"median written {m}", f"The change of -2.08 pp in D1 retention of installs is larger than all 4 earlier changes, measured from the median of the 4 and this change, {m}; the smallest p this check can give with 4 earlier changes is 0.2000.", R)
