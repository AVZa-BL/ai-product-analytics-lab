#!/usr/bin/env python3
"""Cut the verified gap mutants into merge groups for wf-merge.js.

  python3 -I make_merge_groups.py OUTDIR GAP_INVENTORY.json GROUPS_SPEC.json TRANCHE_DIR [TRANCHE_DIR ...]

GAP_INVENTORY.json comes from gap_inventory.py over the same tranches. GROUPS_SPEC.json is a list of
{"name": "g1-...", "modules": ["cohorts.py", ...], "split": [optional: index i of n parts, e.g. [0, 2]]}.
For every group it writes OUTDIR/<name>/rows.json (the inventory rows of the group, sorted by module and line, with
`tests` = the tranche test files that hold the named test) and OUTDIR/<name>/results.jsonl (the mutant rows: latest row of each id
from the tranche results files, which chk_merged.py / cls.py apply). Writes OUTDIR/groups.json (name, modules, n, n_record).
Every gap row must land in exactly one group unless its module is not named in the spec (printed as LEFT OUT).
"""
import json, sys
from pathlib import Path

out = Path(sys.argv[1])
inv = json.load(open(sys.argv[2]))
spec = json.load(open(sys.argv[3]))
tranches = [Path(t) for t in sys.argv[4:]]
res = {}
for t in tranches:
    for line in (t / "results.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            res[r["id"]] = r
out.mkdir(parents=True, exist_ok=True)
used = set()
groups = []
for g in spec:
    mods = {"analyst_iv_diagnose/" + m for m in g["modules"]}
    rows = sorted((r for r in inv if r["module"] in mods), key=lambda r: (r["module"], r["line"] or 0, r["id"]))
    if g.get("split"):
        i, n = g["split"]
        k = -(-len(rows) // n)
        rows = rows[i * k:(i + 1) * k]
    for r in rows:
        assert r["id"] not in used, r["id"]
        used.add(r["id"])
        d = Path(r["test_file_dir"])
        r["tests_dir"] = str(d.resolve())   # run from work/classify: the inventory paths are relative to it
    gd = out / g["name"]
    gd.mkdir(exist_ok=True)
    (gd / "rows.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    (gd / "results.jsonl").write_text("".join(json.dumps(res[r["id"]]) + "\n" for r in rows), encoding="utf-8")
    groups.append({"name": g["name"], "modules": g["modules"], "n": len(rows), "n_record": sum(1 for r in rows if r["record_flag"])})
    print(g["name"], len(rows), "rows,", groups[-1]["n_record"], "record flag")
left = [r["id"] for r in inv if r["id"] not in used]
print("LEFT OUT", len(left), sorted({i.split(":")[0] for i in left}))
(out / "groups.json").write_text(json.dumps(groups, indent=1), encoding="utf-8")
