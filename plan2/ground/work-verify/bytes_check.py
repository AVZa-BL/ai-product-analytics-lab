"""verify step 4: record text == contract sentence, byte for byte (grep -F -c on the contract for 20 chosen records; python for all printed)."""
import json, re, subprocess, sys, unicodedata
G = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground"
C = G + "/../base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md"
recs = json.load(open(G + "/oracle-reuse/data/examples.json"))
items = json.load(open(G + "/work-verify/items.json"))
by = {x["cell"]: x for x in recs if x["cell"] is not None}
cbytes = open(C, "rb").read()
printed = {}
for n, it in enumerate(items, 1):
    m = re.match(r"^“(.*)” \(", it["text"])
    if m and n in by:
        printed[n] = m.group(1)
print("printed full-sentence cells that have a record:", len(printed))
bad = 0
for n, s in sorted(printed.items()):
    r = by[n]
    eq = (r["text"] == s)
    inbytes = s.encode("utf-8") in cbytes
    rin = r["text"].encode("utf-8") in cbytes
    if not (eq and inbytes and rin):
        bad += 1
        print("  DIFF cell", n, r["id"], "eq", eq, "contract-has-sentence", inbytes, "record-text-in-contract", rin)
        print("    contract:", repr(s)); print("    record  :", repr(r["text"]))
print("full-sentence cells with a difference:", bad)
# non-ASCII census over those sentences
import collections
cnt = collections.Counter(ch for s in printed.values() for ch in s if ord(ch) > 127)
print("non-ASCII characters in the 126 printed sentences:", {f"U+{ord(k):04X} {unicodedata.name(k)}": v for k, v in cnt.items()})
# 20 chosen cells: spread over sections, include typographic characters
chosen = [1, 8, 12, 16, 26, 27, 32, 43, 47, 52, 60, 61, 71, 74, 85, 92, 104, 113, 123, 136]
print("chosen 20:", chosen)
for n in chosen:
    r = by[n]
    # grep -F on the contract, the record's text
    p = subprocess.run(["grep", "-F", "-c", "-e", r["text"], C], capture_output=True, text=True)
    nonascii = sorted({f"U+{ord(ch):04X}" for ch in r["text"] if ord(ch) > 127})
    print(f"  cell {n:3d} {r['id']:<16} grep -F count {p.stdout.strip()}  python-eq {r['text']==printed.get(n)}  non-ASCII {nonascii}")
