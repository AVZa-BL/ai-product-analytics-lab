import sys, json, copy
sys.path.insert(0,'.')
from lib import *
rows = json.load(open('copy/tests/data/rules/retention_words.json'))
fx = fixture("case")
def probe(label, base_idx, text, cites=None, **over):
    r = copy.deepcopy(rows[base_idx]); r['text']=text; r['ok']=True
    if cites is not None: r['cites']=cites
    r.update(over)
    ps = run_row(fx, r)
    print(f"{label:46} -> {'ACCEPT' if not ps else 'refuse: '+'; '.join(p.code+' '+p.message[:70] for p in ps)}")
    print(f"      {text[:150]}")
R='D1 retention of installs'
sp = lambda seg, stat, dim='platform': f'split|metric="{R}"|win="W1"|dim="{dim}"|seg="{seg}"|age="1"|stat="{stat}"'
DEF = rows[21]['cites'][2]
# D19 install / cohort not read
probe("D19 control (with 'of installs')", 17, "D1 retention of installs of 2026-11-23 to 2026-11-29 was 35.41% against 37.50% for installs of 2026-11-16 to 2026-11-22.")
probe("D19 no install/cohort word", 17, "D1 retention of 2026-11-23 to 2026-11-29 was 35.41% against 37.50% for 2026-11-16 to 2026-11-22.")
probe("D19 'of players' instead", 17, "D1 retention of players of 2026-11-23 to 2026-11-29 was 35.41% against 37.50% for players of 2026-11-16 to 2026-11-22.")
probe("D19 'of active players'", 17, "D1 retention of active players was 35.41% against 37.50% in the earlier window, 2026-11-23 to 2026-11-29 against 2026-11-16 to 2026-11-22.")
probe("D19 iOS no install word", 21, "iOS D1 retention rose from 44.34% to 45.85%.")
# D10 within S / behaviour
probe("D10 'within iOS' no rate_term", 21, "Within iOS, D1 retention of installs rose from 44.34% to 45.85%.")
probe("D10 'behaviour within iOS' no rate_term", 21, "Player behaviour within iOS improved: D1 retention of installs rose from 44.34% to 45.85%.")
probe("D10 'behaviour' no segment", 17, "Player behaviour held: D1 retention of installs of 2026-11-23 to 2026-11-29 was 35.41% against 37.50% for installs of 2026-11-16 to 2026-11-22.")
# behaviour says the opposite of the cited rate (verb not in D6 list)
probe("D10 behaviour 'worsened' vs rate up", 21, "Player behaviour within iOS worsened: D1 retention of installs went from 44.34% to 45.85%.")
probe("D10 behaviour 'deteriorated'", 21, "Within iOS, player behaviour deteriorated; D1 retention of installs was 44.34% and then 45.85%.")
