import json

P = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2"
KEYS = ("id", "ok", "why", "section", "kind", "text", "cites", "metric", "windows", "segment",
        "event", "age", "cause_kind", "predicts", "check", "action", "expect", "fixture",
        "others", "prior")
ex = json.load(open(f"{P}/ground/oracle-reuse/data/examples.json"))
WHY = {  # the start of "<code> <message>" that the refusing check gives
    4: "D1 conclusions cite", 10: "D2 figure", 68: "D2 figure", 72: "D14 causal",
    74: "D14 confidence", 127: "D18 agree or disagree words", 140: "D14 causal",
}
rows = []
for i in (4, 9, 10, 68, 72, 73, 74, 92, 103, 127, 140):
    r = {k: ex[i][k] for k in KEYS}
    if not r["ok"]:
        r["why"] = WHY[i]
    r["others"] = r["others"] or None
    rows.append(r)

def loc(family, **keys):
    return family + "".join(f'|{k}="{v}"' for k, v in keys.items())

M = "Daily active players"
def rel(seg, ev, stat):
    return loc("relation", metric=M, win="W1", seg=seg, ev=ev, stat=stat)

def battery(tag, why, text, segment, event, cites):
    return {
        "id": tag, "ok": False, "why": why, "section": "coincides", "kind": "describes",
        "text": text, "cites": cites, "metric": M, "windows": "W1", "segment": segment,
        "event": event, "age": "none", "cause_kind": "none", "predicts": "none",
        "check": "none", "action": "none", "expect": None, "fixture": "case", "others": None,
        "prior": [], "battery": tag,
    }

rows.append(battery(
    "F1w", "D1 cite withheld",
    "Android 3.5 is dated 2026-11-17 and its scope holds -7.5% of the net change.",
    "platform=Android", "ev4",
    [loc("event", ev="ev4", stat="description"),
     rel("platform=Android", "ev4", "in_window"),
     loc("coverage", stat="caveat"),
     rel("platform=Android", "ev4", "scope_share")]))
rows.append(battery(
    "O3", "D2 spelled quantity",
    "One other listed event lies within 14 days of the onset.",
    "platform=iOS", "ev5",
    [loc("event", ev="ev5", stat="description"),
     rel("platform=iOS", "ev5", "overlaps"),
     loc("parameters", name="L", stat="value"),
     loc("coverage", stat="caveat")]))
out = f"{P}/sandbox2/analyst-iv-diagnose/tests/data/rules/events.json"
open(out, "w").write(json.dumps(rows, indent=2, ensure_ascii=False) + "\n")
print(len(rows), [r["id"] + ("P" if r["ok"] else "F") for r in rows])
