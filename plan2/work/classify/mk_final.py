#!/usr/bin/env python3
"""Collect verified merged test files and their designations for the independent final proof.

  python3 -I mk_final.py OUT SRCDIR [SRCDIR ...]

SRCDIR holds verify.json (dispositions) and the test_pins_*.py files of one merge group or combine job.
Writes OUT/tests/<file>, OUT/designation.json ([{"id","file"}] for every disposition "test"), OUT/evidence_only.json
(every disposition "evidence-only" with its reason) and OUT/files.json ({file: n designated}).
Refuses a duplicate file name or a duplicate mutant id.
"""
import json, shutil, sys
from pathlib import Path

out = Path(sys.argv[1])
(out / "tests").mkdir(parents=True, exist_ok=True)
des, ev, files, seen = [], [], {}, set()
for s in sys.argv[2:]:
    s = Path(s)
    v = json.loads((s / "verify.json").read_text(encoding="utf-8"))
    pys = sorted(p for p in s.glob("test_pins_*.py"))
    assert pys, f"no test_pins file in {s}"
    for p in pys:
        assert p.name not in files, f"duplicate file {p.name}"
        shutil.copy(p, out / "tests" / p.name)
        files[p.name] = 0
    for d in v["dispositions"]:
        assert d["id"] not in seen, f"duplicate id {d['id']}"
        seen.add(d["id"])
        if d["disposition"] == "test":
            f = d.get("file") or v.get("file") or (pys[0].name if len(pys) == 1 else None)
            f = Path(f).name if f else f
            assert f in files, (d["id"], f)
            des.append({"id": d["id"], "file": f})
            files[f] += 1
        else:
            ev.append({"id": d["id"], "reason": d.get("reason", ""), "group": str(s)})
(out / "designation.json").write_text(json.dumps(des, indent=1), encoding="utf-8")
(out / "evidence_only.json").write_text(json.dumps(ev, indent=1), encoding="utf-8")
(out / "files.json").write_text(json.dumps(files, indent=1), encoding="utf-8")
print(out, "files", len(files), "designated", len(des), "evidence-only", len(ev))
for f, n in sorted(files.items()):
    print(f"  {f}: {n}")
