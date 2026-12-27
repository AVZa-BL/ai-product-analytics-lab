"""verify step 5: every cite string of the records against case_ledger.json (read directly), plus my own translation of the contract notation for 10 chosen records."""
import json, re, collections
G = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground"
recs = json.load(open(G + "/oracle-reuse/data/examples.json"))
led = json.load(open(G + "/oracle-reuse/data/case_ledger.json"))
byloc = {e["location"]: e for e in led["entries"]}
fam = collections.Counter(e["family"] for e in led["entries"])
print("ledger: %d entries, %d distinct locations, families %s" % (len(led["entries"]), len(byloc), dict(fam)))
KEYS = ["metric", "win", "dim", "seg", "ev", "age", "step", "name", "stat"]
def parse(loc):
    kind, *rest = loc.split("|")
    ks = []
    for kv in rest:
        k, v = kv.split("=", 1); ks.append(k); json.loads(v)
    assert ks == sorted(ks, key=KEYS.index), loc          # keys in the order of contract 3.1
    return kind
allc = unres = 0; fam_unres = collections.Counter(); withheld_in_pass = []; mism = []
for r in recs:
    flagged = len(r.get("cites_unresolved", []))
    u = 0
    for c in r["cites"]:
        allc += 1
        if c not in byloc:
            u += 1; unres += 1; fam_unres[c.split("|")[0]] += 1
            if c.startswith("paragraph"): print("  paragraph cite not in ledger:", c)
        else:
            if "|" in c: parse(c)
            if byloc[c]["withheld"] and r["ok"]: withheld_in_pass.append((r["id"], r["cell"], c))
    if u != flagged: mism.append((r["id"], r["cell"], u, flagged))
print("cites %d, not found in case_ledger.json: %d (examples.check.py says 786 / 508)" % (allc, unres))
print("not-found by family:", dict(fam_unres))
print("records whose count of not-found cites differs from len(cites_unresolved):", mism)
print("Pass records citing a withheld entry:", withheld_in_pass)
print("withheld ledger ids:", led["withheld_ids"], [byloc_loc for byloc_loc, e in byloc.items() if e["withheld"]])
# resolved cites per family
ok_fams = collections.Counter(c.split("|")[0] for r in recs for c in r["cites"] if c in byloc)
print("found cites by family:", dict(ok_fams))
# unresolved families must be families absent from the ledger
absent = set(fam_unres) - set(fam)
print("families with not-found cites that are NOT absent from the ledger:", sorted(set(fam_unres) & set(fam)))
for f in sorted(set(fam_unres) & set(fam)):
    print("   ", f, [c for r in recs for c in r["cites"] if c.startswith(f + "|") and c not in byloc][:6])
