import sys, re
sys.path.insert(0,'.')
from lib import *
from pathlib import Path
from tests.case_data import file_set
from analyst_iv_diagnose import report as rpt
fs = dict(file_set("A"))
def variant(old, new, tag):
    d = Path(__file__).parent/"variants"/tag; d.mkdir(parents=True, exist_ok=True)
    lines = Path(fs["breakdown"]).read_text().splitlines()
    head = lines[0].split(",")
    head[head.index(old)] = new
    (d/"breakdown.csv").write_text("\n".join([",".join(head)] + lines[1:])+"\n")
    f = dict(fs); f["breakdown"] = d/"breakdown.csv"
    return f
def locs(fx): 
    from analyst_iv_diagnose.locations import parse
    return sorted({e.location.split('|stat')[0] for e in fx.ledger if 'split' == e.location.split('|')[0] and 'Daily active' in e.location})
base = None
for new in ("(crossed)", "(total)", "country"):
    try:
        fx = fx_from_files(variant("country", new, new.strip("()")))
    except Exception as e:
        print(new, "->", type(e).__name__, str(e)[:300]); continue
    ds = sorted({re.search(r'dim="([^"]*)"', e.location).group(1) for e in fx.ledger if e.location.startswith("split|metric=\"Daily") and 'dim="' in e.location})
    print(new, "split dims in ledger:", ds)
    ex = [e for e in fx.ledger if e.location.startswith('split') and 'Daily active' in e.location and ('dim="(crossed)"' in e.location or 'dim="(total)"' in e.location)]
    print("   entries under dim (crossed)/(total):", len(ex), sorted({re.search(r'dim="([^"]*)"', e.location).group(1)+" "+re.search(r'seg="([^"]*)"', e.location).group(1) for e in ex})[:6])
print("-------- duplicates and report")
import collections
for new in ("(crossed)", "(total)"):
    fx = fx_from_files(variant("country", new, new.strip("()")))
    c = collections.Counter(e.location for e in fx.ledger)
    d = [k for k,v in c.items() if v>1]
    print(new, "ledger entries", len(fx.ledger), "duplicate locations", len(d), d[:3])
    # the report
    import inspect
    cands = [n for n in dir(rpt) if n.startswith(('render','build','write','report'))]
    print("   report fns:", cands[:8])
