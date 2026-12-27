"""verify step 5 (10 records + 3 extra): translate the contract's notation to a location string MYSELF, compare with the record's cites, resolve in case_ledger.json."""
import json
G = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground"
recs = json.load(open(G + "/oracle-reuse/data/examples.json")); by = {r["cell"]: r for r in recs if r["cell"] is not None}
led = json.load(open(G + "/oracle-reuse/data/case_ledger.json")); E = {e["location"]: e for e in led["entries"]}
M = "Daily active players"
DIM = {"iOS": ("platform", "platform=iOS"), "Android": ("platform", "platform=Android"), "US": ("country", "country=US"), "iOS;US": ("(crossed)", "platform=iOS;country=US")}
def q(s): return json.dumps(s)
def loc(fam, stat, seg=None, win="W1", name=None, dim=None, metric=M):
    if fam == "movement": return f'movement|metric={q(metric)}|win={q(win)}|seg="all"|stat={q(stat)}'
    if fam == "split":    return f'split|metric={q(metric)}|win={q(win)}|dim={q(DIM[seg][0])}|seg={q(DIM[seg][1])}|stat={q(stat)}'
    if fam == "range":    return f'range|metric={q(metric)}|win={q(win)}|seg="all"|stat={q(stat)}'
    if fam == "looks":    return f'looks|stat={q(stat)}'
    if fam == "window":   return f'window|win={q(win)}|stat={q(stat)}'
    if fam == "check":    return f'check|name={q(name)}|stat={q(stat)}'
    if fam == "parameters": return f'parameters|name={q(name)}|stat={q(stat)}'
mine = {
  1:   [loc("movement", "change_pct")],
  8:   [loc("movement", "change_pct"), loc("movement", "base"), loc("movement", "current")],
  10:  [loc("movement", "current"), loc("window", "dates")],
  20:  [loc("check", "n_not_checkable", name="(all)"), loc("check", "state", name="partial_window"), loc("check", "state", name="late_arriving_data"), loc("check", "state", name="definition_or_tracking_change")],
  22:  [loc("parameters", "list", name="share_percent")],
  24:  [loc("split", "own_change_pct", "iOS")],
  32:  [loc("split", "contribution_pp", "iOS"), loc("split", "share_of_change", "iOS"), loc("movement", "change_pct")],
  34:  [loc("split", "own_change_pct", "iOS;US")],
  36:  [loc("split", "own_change_pct", "iOS"), loc("split", "own_change_pct", "Android")],
  41:  [loc("split", "share_of_change", "iOS"), loc("split", "share_base", "iOS")],
  93:  [loc("range", "current", win="W0"), loc("range", "n", win="W0"), loc("range", "p_min", win="W0"), loc("looks", "m")],
  136: ["paragraph 2", loc("split", "rank", "iOS")],
  26:  ["paragraph 2", 'premise|stat="size_agrees"', loc("movement", "change_pct")],
}
print("cell | id | notation in the contract | my translation == record cites | all found in ledger | entries (id, text, withheld)")
for c, mi in mine.items():
    r = by[c]
    same = (mi == r["cites"])
    found = [x in E or x.startswith("paragraph") for x in mi]
    ents = []
    for x in mi:
        if x.startswith("paragraph"):
            ents.append(("paragraph", x))
        else:
            e = E.get(x); ents.append((e["id"], e["text"][:28], "WITHHELD" if e["withheld"] else "ok") if e else None)
    print(c, r["id"], "|", ", ".join(r["notation_cites"]), "|", same, "|", all(found), "|", ents)
# paragraph 2 resolves how? ledger has paragraph 1 and 2 entries
print([ (e["id"], e["location"]) for e in led["entries"] if e["location"].startswith("paragraph")])
