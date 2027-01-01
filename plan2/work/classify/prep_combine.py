#!/usr/bin/env python3
"""Prepare the combination of merge groups that cover the same module (their test_pins_<module>.py must become ONE file).

  python3 -I prep_combine.py JOBDIR FILE.py DIR1:GROUP1 DIR2:GROUP2 [...]

DIRn is a merge folder (holds GROUP/rows.json, GROUP/results.jsonl, out/GROUP/verify.json, out/GROUP/<FILE>).
Writes JOBDIR/parts/<GROUP>/<FILE> (copies), JOBDIR/results.jsonl (union of the mutant rows), JOBDIR/rows.json (union),
JOBDIR/dispositions.json (the final dispositions of all parts, concatenated) and JOBDIR/designation.json
([{"id", "file": FILE}] for every disposition "test").  Refuses an id that appears in two parts.
"""
import json, shutil, sys
from pathlib import Path

job, fname, parts = Path(sys.argv[1]), sys.argv[2], sys.argv[3:]
(job / "parts").mkdir(parents=True, exist_ok=True)
rows, res, disp, seen = [], {}, [], set()
for p in parts:
    d, g = p.rsplit(":", 1)
    d = Path(d)
    (job / "parts" / g).mkdir(exist_ok=True)
    shutil.copy(d / "out" / g / fname, job / "parts" / g / fname)
    rows += json.load(open(d / g / "rows.json"))
    for line in (d / g / "results.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            res[r["id"]] = r
    for x in json.load(open(d / "out" / g / "verify.json"))["dispositions"]:
        assert x["id"] not in seen, x["id"]
        seen.add(x["id"])
        x["part"] = g
        disp.append(x)
(job / "rows.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
(job / "results.jsonl").write_text("".join(json.dumps(r) + "\n" for r in res.values()), encoding="utf-8")
(job / "dispositions.json").write_text(json.dumps(disp, indent=1), encoding="utf-8")
des = [{"id": x["id"], "file": fname} for x in disp if x["disposition"] == "test"]
(job / "designation.json").write_text(json.dumps(des, indent=1), encoding="utf-8")
print(job, "rows", len(rows), "results", len(res), "dispositions", len(disp), "designated", len(des))
