#!/usr/bin/env python3
"""Check the verified merge groups: every gap id has exactly one disposition, and list what is evidence-only.

  python3 -I check_groups.py MERGE_DIR GROUP [GROUP ...]

For each group reads MERGE_DIR/<group>/rows.json and MERGE_DIR/out/<group>/verify.json (final) and prints:
counts (test / evidence-only), ids missing or extra or duplicated, every evidence-only row that is NOT a record-flag row
(with severity and reason) so that a person can judge it, the merged files with their line counts, and whether each
node id named for a "test" row exists in its file. Reads only scratch files.
"""
import collections, json, re, sys
from pathlib import Path

d = Path(sys.argv[1])
for g in sys.argv[2:]:
    rows = json.load(open(d / g / "rows.json"))
    byid = {r["id"]: r for r in rows}
    v = json.load(open(d / "out" / g / "verify.json"))
    disp = v["dispositions"]
    ids = [x["id"] for x in disp]
    cnt = collections.Counter(ids)
    print("==", g, "rows", len(rows), "dispositions", len(disp),
          "missing", [i for i in byid if i not in cnt], "extra", [i for i in cnt if i not in byid],
          "dup", [i for i, c in cnt.items() if c > 1])
    kinds = collections.Counter((x["disposition"], byid[x["id"]]["severity"], bool(byid[x["id"]].get("record_flag")))
                                for x in disp if x["id"] in byid)
    for k, n in sorted(kinds.items()):
        print("   ", k, n)
    for x in disp:
        r = byid.get(x["id"])
        if r and x["disposition"] == "evidence-only" and not r.get("record_flag"):
            print("    EVIDENCE-ONLY %s sev=%s :: %s" % (x["id"].split("/")[-1], r["severity"], x["reason"][:240]))
    bad = []
    for f in v["files"]:
        p = d / "out" / g / f
        txt = p.read_text(encoding="utf-8")
        print("    file", f, len(txt.splitlines()), "lines,", len(re.findall(r"^def test_", txt, re.M)), "test functions")
    for x in disp:
        if x["disposition"] == "test":
            for node in x.get("tests", []):
                fn = node.split("::")[1].split("[")[0]
                fl = d / "out" / g / node.split("::")[0].split("/")[-1]
                if not fl.exists() or ("def " + fn) not in fl.read_text(encoding="utf-8"):
                    bad.append((x["id"].split("/")[-1], node))
    print("    test node ids not found in the merged files:", bad)
    print("    chk:", v.get("chk"), "| issues_left:", v.get("issues_left"))
