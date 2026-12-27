"""verify step 3 (all records): expand the cite groups of contract section 1 (EVC, F4C, PA, INST) myself and compare with the record's cites (family, stat, key set)."""
import json, re, collections
G = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground"
recs = json.load(open(G + "/oracle-reuse/data/examples.json")); by = {r["cell"]: r for r in recs if r["cell"] is not None}
items = json.load(open(G + "/work-verify/items.json"))
EV = {"ev5": "platform=iOS", "ev7": "platform=iOS", "ev4": "platform=Android", "ev2": "platform=iOS", "ev6": "all"}
def ent(r, s):
    """notation 'family.stat' -> (family, stat) with the declared event/segment of the record r"""
    return tuple(s.split(".", 1))
GROUPS = {
  "EVC": ["event.description", "relation.in_window", "coverage.caveat"],
  "F4C": ["event.description", "relation.lag_start", "relation.in_window", "coverage.events_listed", "parameters.L", "candidates.n_in_L", "candidates.n_window_scope", "candidates.n_days_at_least", "candidates.n_days_checked", "coverage.caveat"],
  "PA":  ["event.description", "gate.state", "gate.unread", "relation.overlaps", "relation.overlaps_in_scope", "parameters.L", "coverage.caveat", "parameters.share_percent", "parameters.duration_weeks"],
  "INST": ["installs.change_pct", "installs.days_below_base", "installs.first_day_below_base", "window.length_days"],
}
def fam_stat(c):
    kind, *kv = c.split("|"); d = dict(x.split("=", 1) for x in kv)
    d = {k: json.loads(v) for k, v in d.items()}
    stat = d.get("stat"); name = d.get("name")
    pass
    if kind == "parameters": stat = name if stat == "list" else ("L" if name == "L" else stat) 
    return kind + "." + str(stat), d
checked = bad = 0
for n, it in enumerate(items, 1):
    m = re.match(r"^“(.*)” \((.*?); cites (.*)\)", it["text"])
    if not m or n not in by: continue
    cites_part = m.group(3)
    groups = [g for g in ("EVC", "F4C", "PA", "INST") if re.search(r"\b%s\b" % g, cites_part)]
    if not groups: continue
    r = by[n]
    got = []
    for c in r["cites"]:
        k, d = fam_stat(c)
        if c.startswith("parameters"): k = "parameters." + d["name"]
        got.append(k)
    expected = []
    for tok in re.split(r",\s*(?![^`]*`\s*(?:,|$))", cites_part):    # keep it simple below
        pass
    # explicit expansion in the order the cell lists them
    seq = [t.strip().strip("`") for t in re.split(r", (?=EVC|F4C|PA|INST|`)", cites_part)]
    for t in seq:
        if t in GROUPS: expected += GROUPS[t]
        else: expected += [x.strip() for x in re.split(r",\s*", t) if x.strip()]
    # drop the notation decorations (segment/event/age) for comparison
    norm = lambda s: re.sub(r"\(.*?\)|\[.*?\]", "", s)
    expected = [norm(x) for x in expected]
    checked += 1
    if expected != got and "without" not in it["text"] and "but" not in cites_part:
        bad += 1; print("DIFF cell", n, r["id"], "\n  contract:", expected, "\n  record  :", got)
print("records whose cites use a group, compared with my expansion:", checked, " with a difference:", bad)
