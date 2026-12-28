import json, sys
P = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2"
KEYS = ("id","ok","why","section","kind","text","cites","metric","windows","segment","event","age",
        "cause_kind","predicts","check","action","expect","fixture","others","prior")
ex = json.load(open(P + "/ground/oracle-reuse/data/examples.json"))
by_cell = {r["cell"]: r for r in ex}
WHY = {56: "D13 frame", 64: "D13 frame day"}
order = [53, 56, 57, 60, 62, 61, 63, 64, 71, 72, 112]
rows = []
for cell in order:
    r = dict(by_cell[cell])
    if cell in WHY:
        r["why"] = WHY[cell]
    rows.append({k: r[k] for k in KEYS})
IOS = 'platform=iOS'
M = "Daily active players"
def ev(e, stat): return f'event|ev="{e}"|stat="{stat}"'
LAG = [ev("ev5", "description"),
       'relation|metric="Daily active players"|win="W1"|seg="platform=iOS"|ev="ev5"|stat="in_window"',
       'coverage|stat="caveat"',
       'relation|metric="Daily active players"|win="W1"|seg="platform=iOS"|ev="ev5"|stat="lag_start"']
battery = [
    ("T1", "iOS 3.4 shipped as the iOS fall began.", "coincides", LAG),
    ("T3", "The iOS fall began on the heels of iOS 3.4.", "coincides", LAG),
    ("X1", "The tutorial is dated 2026-11-19.", "describes", [ev("ev5", "description"), ev("ev5", "start")]),
]
for name, text, kind, cites in battery:
    rows.append({
        "id": name, "ok": False, "why": "D13 frame", "section": "coincides", "kind": kind,
        "text": text, "cites": cites, "metric": M, "windows": "W1", "segment": IOS, "event": "ev5",
        "age": "none", "cause_kind": "none", "predicts": "none", "check": "none", "action": "none",
        "expect": None, "fixture": "case", "others": None, "prior": [], "battery": name,
    })
sys.stdout.write(json.dumps(rows, indent=2, ensure_ascii=False) + "\n")
