"""verify step 3 (all printed full-sentence cells): parse the contract's bracket MYSELF and compare with the record's typed keys."""
import json, re, collections
G = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground"
recs = json.load(open(G + "/oracle-reuse/data/examples.json")); by = {r["cell"]: r for r in recs if r["cell"] is not None}
items = json.load(open(G + "/work-verify/items.json"))
SECT = {"premise", "what_moved", "range", "where", "coincides", "reasons", "conclusions", "recommendations"}
KINDS = {"accounts", "coincides", "hypothesis", "acts", "describes"}
ACT = {"provide_data", "rerun_when_complete", "fix_tracking", "monitor", "investigate", "run_check", "product_action"}
FIX = {"short", "tiny", "within", "partial_failed", "noretention", "tier", "daypair", "retention6w", "lean", "ratio", "weekcohorts", "installs_up", "installs_small", "rise", "campaign_logged"}
SEG = {"iOS": "platform=iOS", "Android": "platform=Android", "US": "country=US", "ROW": "country=ROW", "iOS;US": "platform=iOS;country=US", "tier=2": "tier=2"}
GROUP = {"ACQ": ["investigate", "acquisition", "read_source acquisition_calendar", "platform=iOS"], "CAMP": ["investigate", "campaign", "read_source marketing_calendar", "platform=iOS"], "REL": ["investigate", "release_content", "read_source release_notes", "platform=iOS"]}
n_full = n_bad = 0; defaults = collections.defaultdict(collections.Counter); bad = []
for n, it in enumerate(items, 1):
    m = re.match(r"^“(.*)” \((.*?)(?:; cites (.*))?\)(?: — (.*))?$", it["text"])
    if not m or n not in by: continue
    r = by[n]; head = m.group(2)
    toks = [t.strip() for t in head.split(", ")] if head else []
    exp = {"section": None, "kind": "describes", "windows": None, "segment": None, "event": None, "triple": None, "action": None, "fixture": "case", "prior": []}
    for t in toks:
        if t in SECT and exp["section"] is None: exp["section"] = t
        elif t in KINDS: exp["kind"] = t
        elif t == "W0": exp["windows"] = "W0"
        elif t in FIX: exp["fixture"] = t
        elif re.fullmatch(r"ev\d", t): exp["event"] = t
        elif "/" in t: exp["triple"] = t.split("/")
        elif t in ACT: exp["action"] = t
        elif t.startswith("after "): exp["prior"] = [GROUP[g.strip()] for g in t[6:].split(",")]
        elif t in SEG: exp["segment"] = SEG[t]
        elif t == "tier": exp["fixture"] = "tier"
        else: bad.append((n, "unparsed token", t))
    n_full += 1
    # extra "after" tokens are separate ', ' items (after ACQ, CAMP, REL): handle
    for t in toks:
        if t in GROUP: exp["prior"] = exp["prior"] + [GROUP[t]]
    problems = []
    def chk(name, e, got):
        if e is not None and e != got: problems.append((name, e, got))
    chk("section", exp["section"], r["section"]); chk("kind", exp["kind"], r["kind"]); chk("fixture", exp["fixture"], r["fixture"])
    chk("event", exp["event"] if exp["event"] else "none", r["event"])
    chk("windows", exp["windows"], r["windows"]); chk("segment", exp["segment"], r["segment"])
    if exp["triple"]:
        chk("cause_kind", exp["triple"][0], r["cause_kind"]); chk("predicts", exp["triple"][1], r["predicts"]); chk("check", "/".join(exp["triple"][2:]), r["check"])
    else:
        chk("cause_kind", "none", r["cause_kind"]); chk("predicts", "none", r["predicts"]); chk("check", "none", r["check"])
    chk("action", exp["action"] if exp["action"] else "none", r["action"])
    chk("prior", exp["prior"], r["prior"])
    if exp["windows"] is None: defaults["windows (not in bracket)"][r["windows"]] += 1
    if exp["segment"] is None: defaults["segment (not in bracket)"][r["segment"]] += 1
    if problems: n_bad += 1; bad.append((n, r["id"], problems))
print("printed cells with a full bracket parsed:", n_full, " with a difference in an explicit field:", n_bad)
for b in bad: print("  ", b)
for k, v in defaults.items(): print("defaults used by the records,", k, dict(v))

# ---- second part: defaults on full brackets only, and "(as in the Pass)" records against their base Pass
print("---- full brackets only (no 'as in the Pass')")
d2 = collections.defaultdict(collections.Counter); real = []
for n, it in enumerate(items, 1):
    m = re.match(r"^“(.*)” \((.*?)(?:; cites (.*))?\)(?: — (.*))?$", it["text"])
    if not m or n not in by or "as in the Pass" in m.group(2) or "as in Pass" in m.group(2): continue
    r = by[n]; toks = [t.strip() for t in m.group(2).split(", ")]
    has_seg = any(t in SEG for t in toks)
    if not has_seg: d2["segment"][r["segment"]] += 1
    d2["windows"][r["windows"]] += 1
print("full-bracket cells (no segment token): record segment values", dict(d2["segment"]), "| windows values", dict(d2["windows"]))
print("---- '(as in the Pass)' with no change: every typed key must equal the base Pass of the same row")
rows = collections.defaultdict(list)
for n, it in enumerate(items, 1): rows[it["line"]].append((n, it))
KEYS = ["section", "kind", "metric", "windows", "segment", "event", "age", "cause_kind", "predicts", "check", "action", "expect", "fixture", "prior", "text", "cites"]
cnt = 0
for n, it in enumerate(items, 1):
    if re.search(r"\(as in the Pass\)", it["text"]) and it["kind"] == "fail" and n in by:
        base = [k for k, i2 in rows[it["line"]] if i2["kind"] == "pass" and k in by and i2["text"].startswith("“")]
        if not base: print("  no base pass for", n); continue
        b = by[base[0]]; r = by[n]
        diff = [k for k in KEYS if r[k] != b[k]]
        cnt += 1
        print("  cell %3d (line %d) vs Pass cell %3d: keys that differ: %s" % (n, it["line"], base[0], diff or "none"))
print("compared:", cnt)
