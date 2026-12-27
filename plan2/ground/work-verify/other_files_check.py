"""verify (extra): battery.json against 8.7, known_passes.json against 8.8, fixtures.json against the table of section 1."""
import json, re
G = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground"
C = G + "/../base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md"
L = open(C, encoding="utf-8").read().split("\n")
cells = lambda n: [c.strip() for c in re.split(r"(?<!\\)\|", L[n - 1].strip())[1:-1]]
bat = {x["id"]: x for x in json.load(open(G + "/oracle-reuse/data/battery.json"))}
bad = 0
for n in range(476, 485):
    tag, fields, sent, cites, exp = cells(n)
    b = bat[tag]
    s = sent.strip("“”")
    ok = (b["text"] == s) and (b["fields_text"] == fields.replace("`", "")) and (b["expected_text"] == exp)
    if tag in ("FT2", "A1", "C14"):  # ACT shorthand etc.: only the text and expected
        ok = (b["text"] == s) and (b["expected_text"] == exp)
    bad += not ok
    print("battery", tag, "line", n, "text==contract", b["text"] == s, "| fields_text==contract", b["fields_text"] == fields.replace("`", ""), "| expected==contract", b["expected_text"] == exp)
    if b["text"] != s: print("   ", repr(b["text"]), "\n   ", repr(s))
print("battery rows:", len(bat), "with a difference:", bad)
kp = {x["id"]: x for x in json.load(open(G + "/oracle-reuse/data/known_passes.json"))}
bad = 0
for n in range(492, 501):
    tag, sent, why = cells(n)
    k = kp[tag]
    s = sent.strip("“”")
    s = re.split(r"” \(", sent)[0].lstrip("“") if sent.startswith("“") else sent
    t_ok = (k["text"] == s) or (tag == "C14, A1")
    w_ok = k["why"] == why
    bad += not (t_ok and w_ok)
    print("known pass", tag, "line", n, "text==contract", t_ok, "| why==contract", w_ok)
    if not t_ok: print("   ", repr(k["text"]), "\n   ", repr(s))
    if not w_ok: print("   ", repr(k["why"]), "\n   ", repr(why))
print("known passes:", len(kp), "with a difference:", bad)
# fixtures: names and recipe text of the table of section 1 (lines 15-28)
fx = {f["name"]: f for f in json.load(open(G + "/oracle-reuse/data/fixtures.json"))["fixtures"]}
names = []
for n in range(15, 29):
    c = cells(n); nm = [x.strip("`") for x in c[0].split(",")]
    for x in nm: names.append((x.strip().strip("`"), c[1], c[2], n))
print("contract fixture names:", [x[0] for x in names], len(names))
print("fixtures.json names:", sorted(fx), len(fx))
miss = [x[0] for x in names if x[0] not in fx]; extra = [k for k in fx if k not in {x[0] for x in names} and k != "case"]
print("in contract not in fixtures.json:", miss, "| in fixtures.json not in contract:", extra)
for nm, kind, recipe, n in names:
    f = fx[nm]; print("  %-16s kind contract=%-6s json=%-6s  recipe_text equal: %s  (line %d)" % (nm, kind, f["kind"], f["recipe_text"].strip() == recipe.strip(), n))
