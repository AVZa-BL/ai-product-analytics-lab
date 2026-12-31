#!/usr/bin/env python3
"""Freeze the confirmed survivors of a live results.jsonl and cut them into batches.

  make_batches.py RESULTS OUTDIR TRANCHE [--max 16] [--skip FILE_OF_IDS] [--skip-modules a.py,b.py] [--only-modules a.py,b.py]

Writes OUTDIR/results.jsonl (the latest row of every selected id) and OUTDIR/batches.json.
A survivor is selected when its latest row says status survived and confirm survived.
"""
import json, re, sys, collections
from pathlib import Path

def main(argv):
    results, out, tranche = Path(argv[1]), Path(argv[2]), argv[3]
    mx = int(argv[argv.index("--max") + 1]) if "--max" in argv else 16
    skip = set(Path(argv[argv.index("--skip") + 1]).read_text().split()) if "--skip" in argv else set()
    skip_mod = set(argv[argv.index("--skip-modules") + 1].split(",")) if "--skip-modules" in argv else set()
    only_mod = set(argv[argv.index("--only-modules") + 1].split(",")) if "--only-modules" in argv else None
    latest = {}
    for line in results.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            latest[row["id"]] = row
    chosen = [r for r in latest.values()
              if r["status"] == "survived" and r.get("confirm") == "survived" and r["id"] not in skip
              and r["module"].split("/", 1)[1] not in skip_mod
              and (only_mod is None or r["module"].split("/", 1)[1] in only_mod)]
    by_mod = collections.defaultdict(list)
    for r in chosen:
        by_mod[r["module"]].append(r)
    batches = []
    for mod in sorted(by_mod):
        rows = sorted(by_mod[mod], key=lambda r: (r["line"], r["col"]))
        funcs = collections.OrderedDict()
        for r in rows:
            funcs.setdefault(r["function"], []).append(r)
        groups, cur = [], []
        for fn, frs in funcs.items():
            while len(frs) > mx:
                if cur:
                    groups.append(cur); cur = []
                groups.append(frs[:mx]); frs = frs[mx:]
            if len(cur) + len(frs) > mx:
                groups.append(cur); cur = []
            cur += frs
        if cur:
            groups.append(cur)
        slug = re.sub(r"[^a-z0-9]+", "-", mod.replace("analyst_iv_diagnose/", "").replace(".py", "").lower()).strip("-")
        for k, g in enumerate(groups, 1):
            batches.append({"name": f"{tranche}-{slug}-{k}", "module": mod,
                            "functions": sorted({r["function"] for r in g}), "ids": [r["id"] for r in g]})
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "results.jsonl", "w", encoding="utf-8") as f:
        for r in chosen:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    (out / "batches.json").write_text(json.dumps(batches, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{len(chosen)} survivors in {len(batches)} batches; sizes {sorted(len(b['ids']) for b in batches)}")
    print("modules:", {m: len(v) for m, v in by_mod.items()})

main(sys.argv)
