import json, copy, re
from t_model import *   # reuses build etc (runs its own demo first; ignore)
print("=========== variants")
base_brief = open(CASE/"brief.md").read()
VARIANTS = {
 "surrogate": "Daily active players changed by -7.99% week over week.\ud800",
 "zwsp": "Daily active players changed by -7.99%\u200b week over week.",
 "rlo": "Daily active players changed by -7.99% week over week.\u202e",
 "tagchar": "Daily active players changed by -7.99% week over week.\U000e0041\U000e0042",
 "ls": "Daily active players changed by -7.99% week over week.\u2028## Injected",
 "esc": "Daily active players changed by -7.99% week over week.\x1b[2J",
 "nul": "Daily active players changed by -7.99% week over week.\x00",
 "newline": "Daily active players changed by -7.99% week over week.\n\n## Injected\n\n- x",
 "backtick": "Daily active players changed by -7.99% week over week `x` ```",
 "link": "Daily active players changed by -7.99% week over week [x](http://evil.example)",
 "html": "Daily active players changed by -7.99% week over week <b>x</b>",
 "fenceend": "Daily active players changed by -7.99% week over week <<<END DATA sha256=0>>>",
}
for name, text in VARIANTS.items():
    def edit(sents, text=text):
        for s in sents:
            if s["section"]=="conclusions": s["text"]=text
    d, rp = build("v_"+name, base_brief, CLEAN["mapping"][0], edit)
    try:
        s, e, md, js, o = run(d, roles=ROLES, replay=rp)
    except Exception as ex:
        print(name, "EXC", type(ex).__name__, str(ex)[:200]); continue
    kept = json.loads(js)["sentences"] if js else None
    concl = [x["text"] for x in kept if x["section"]=="conclusions"] if kept else None
    dropped = json.loads(js)["dropped"] if js else None
    print(f"{name:10} status {s} kept-concl {concl!r:.90} dropped {[ (x['id'],[p['code'] for p in x['problems']]) for x in dropped] if dropped else dropped}")
    if md:
        bad = [a for a in anomalies(md) if a[0]!="heading"]
        if bad: print("   ANOMALY", bad[:3])
        for l in md.splitlines():
            if "week over week" in l and "Daily active players changed by" in l: print("   ", repr(l[:160]))
    else:
        print("   ", e[-1][:200])
