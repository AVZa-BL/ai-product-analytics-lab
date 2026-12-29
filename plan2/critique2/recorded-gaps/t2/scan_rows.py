import sys, json, glob
sys.path.insert(0,"copy")
from analyst_iv_diagnose.verify_reasons import _MARKERS
from analyst_iv_diagnose.verify_claims import _readings
def hits(s):
    plains=_readings(s)
    return [m for m,p in _MARKERS if any(p.search(x) for x in plains)]
n=0; bad=0
for f in glob.glob("copy/tests/data/rules/*.json"):
    for r in json.load(open(f)):
        if r.get("action")=="product_action" and r["kind"]=="acts":
            n+=1
            h=hits(r["text"])
            first=r["text"].split(";")[0]
            if h and r["ok"]: print("PASSING ROW WITH MARKER", r["id"], h)
            if r["ok"]==False and h and not hits(first): bad+=1; print("only-later-clause fail:", r["id"], h, "|", r["why"], "|", r["text"][:100])
print(n,"free-text rows")
