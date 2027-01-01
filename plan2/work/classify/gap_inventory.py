#!/usr/bin/env python3
"""List the verified gap mutants of all tranches, per source module, for the merge of the gap tests.

  python3 -I gap_inventory.py OUT.json TRANCHE_DIR [TRANCHE_DIR ...]

For every id whose FINAL verdict (TRANCHE_DIR/out/*/verify.json) is `gap` it records module, line, severity,
the named test (file + node), the mutant's original/mutated text (from TRANCHE_DIR/results.jsonl) and a flag
`record_flag` for the frozen / kw_only mutants (dataclass flags: evidence only, see the merge policy).
Prints a table module x severity. Reads only scratch files; writes OUT.json.
"""
import collections, glob, json, re, sys
from pathlib import Path

out, tranches = Path(sys.argv[1]), sys.argv[2:]
SRC = Path(__file__).resolve().parents[2] / "sandbox2" / "analyst-iv-diagnose" / "src"
DC = re.compile(r"@(?:dataclasses\.)?dataclass\(.*\b(frozen|kw_only|slots)\s*=")
_src = {}

def on_dataclass_line(module, line):
    """True when the mutated line of the unmutated sandbox source is a @dataclass(...frozen=/kw_only=/slots=...) line."""
    if module not in _src:
        _src[module] = (SRC / module).read_text(encoding="utf-8").splitlines()
    return bool(line) and bool(DC.search(_src[module][line - 1]))

rows = []
for t in tranches:
    t = Path(t)
    res = {}
    for line in (t / "results.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            res[r["id"]] = r
    for f in sorted(glob.glob(str(t / "out" / "*" / "verify.json"))):
        for v in json.load(open(f))["results"]:
            if v["final_verdict"] != "gap":
                continue
            r = res.get(v["id"], {})
            rows.append({
                "id": v["id"], "tranche": t.name, "batch": Path(f).parent.name,
                "module": r.get("module", v["id"].split(":")[0]), "line": r.get("line"),
                "severity": v.get("severity"), "test": v.get("test", ""),
                "test_file_dir": str(Path(f).parent),
                "original": r.get("original"), "mutated": r.get("mutated"),
                "record_flag": on_dataclass_line(r.get("module", v["id"].split(":")[0]), r.get("line")),
                "reason": v.get("reason", ""),
            })

tab = collections.defaultdict(collections.Counter)
for r in rows:
    m = r["module"].replace("analyst_iv_diagnose/", "")
    tab[m][r["severity"] + ("*" if r["record_flag"] else "")] += 1
    tab[m]["all"] += 1
sev = sorted({k for c in tab.values() for k in c if k != "all"})
print("%-24s" % "module", *["%9s" % s for s in sev], "%6s" % "all")
tot = collections.Counter()
for m in sorted(tab):
    print("%-24s" % m, *["%9d" % tab[m][s] for s in sev], "%6d" % tab[m]["all"])
    tot.update(tab[m])
print("%-24s" % "TOTAL", *["%9d" % tot[s] for s in sev], "%6d" % tot["all"])
print("(* = record flag: frozen / kw_only / slots)")
out.write_text(json.dumps(rows, indent=1), encoding="utf-8")
