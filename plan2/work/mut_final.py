#!/usr/bin/env python3
"""Final account of the tool-made mutation run: every recorded mutant has exactly one end state.

  python3 -I mut_final.py OUT.json

Reads (all under work/): mut/run-final/results.jsonl (latest row per id), classify/t1..t13 and t7u verdicts
(out/*/verify.json), classify/unc/unc-run.out (whole-suite runs of the 19 uncovered mutants) and the unmutated
sandbox source (the record flag: the mutated line is a @dataclass(...frozen=/kw_only=/slots=...) line).
Prints a per-module table and checks: every confirmed survivor and every surviving uncovered mutant has exactly one
final verdict; no verdict for an id that did not survive. Writes OUT.json (the source of the plan's mutation numbers).
"""
import collections, glob, json, re, sys
from pathlib import Path

W = Path(__file__).resolve().parent
SRC = W.parent / "sandbox2" / "analyst-iv-diagnose" / "src"
out = Path(sys.argv[1])
DC = re.compile(r"@(?:dataclasses\.)?dataclass\(.*\b(frozen|kw_only|slots)\s*=")
_src = {}

latest = {}
for line in (W / "mut/run-final/results.jsonl").read_text(encoding="utf-8").splitlines():
    if line.strip():
        r = json.loads(line)
        latest[r["id"]] = r

def record_flag(r):
    f = SRC / r["module"]
    if f not in _src:
        _src[f] = f.read_text(encoding="utf-8").splitlines()
    return bool(DC.search(_src[f][r["line"] - 1]))

# whole-suite runs of the 19 uncovered mutants: "id | rc N | Ns | text"
unc = {}
for line in (W / "classify/unc/unc-run.out").read_text(encoding="utf-8").splitlines():
    m = re.match(r"^(\S+) \| rc (\d+) \|", line)
    if m:
        unc[m.group(1)] = int(m.group(2))

verdict, dup = {}, []
for t in sorted(glob.glob(str(W / "classify/t*"))):
    for f in sorted(glob.glob(t + "/out/*/verify.json")):
        for r in json.load(open(f))["results"]:
            if r["id"] in verdict:
                dup.append(r["id"])
            verdict[r["id"]] = r

def end_state(r):
    if r["status"] == "uncovered":
        return "killed-by-whole-suite" if unc.get(r["id"]) == 1 else "survived"
    if r["status"] == "survived":
        assert r.get("confirm"), "unconfirmed survivor " + r["id"]
        return "killed-by-confirm" if r["confirm"] == "killed" else "survived"
    return r["status"]

mods = collections.defaultdict(collections.Counter)
tot = collections.Counter()
problems = []
for i, r in latest.items():
    m = r["module"].replace("analyst_iv_diagnose/", "")
    st = end_state(r)
    keys = ["mutants", st]
    if st.startswith("killed-"):
        keys.append("killed")
    for k in keys:
        mods[m][k] += 1
        tot[k] += 1
    if st == "survived":
        v = verdict.get(i)
        if v is None:
            problems.append("no verdict: " + i)
            mods[m]["no-verdict"] += 1
            tot["no-verdict"] += 1
            continue
        fv = v["final_verdict"]
        key = "gap-" + v["severity"] if fv == "gap" else fv
        rf = record_flag(r)
        if fv == "gap" and rf:
            key += "+record"
        for k in (key, "judged"):
            mods[m][k] += 1
            tot[k] += 1
    elif i in verdict:
        problems.append("verdict for a mutant that did not survive: " + i)
for i in verdict:
    if i not in latest:
        problems.append("verdict for an unknown id: " + i)
problems += ["duplicate verdict: " + i for i in dup]

cols = ["mutants", "killed", "survived", "timeout", "error", "judged", "equivalent", "unreachable", "unpinned-text",
        "gap-result", "gap-format", "gap-minor", "gap-minor+record", "gap-result+record", "gap-format+record"]
print("%-22s" % "module", *["%8s" % c[:8] for c in cols])
for m in sorted(mods):
    print("%-22s" % m, *["%8d" % mods[m][c] for c in cols])
print("%-22s" % "TOTAL", *["%8d" % tot[c] for c in cols])
print("end states:", {k: v for k, v in sorted(tot.items()) if k in ("killed", "survived", "timeout", "error", "killed-by-confirm", "killed-by-whole-suite", "killed")})
gaps = sum(v for k, v in tot.items() if k.startswith("gap-"))
print("judged", tot["judged"], "= survived", tot["survived"], "| gap total", gaps, "| other verdicts",
      {k: tot[k] for k in ("equivalent", "unreachable", "unpinned-text", "unclear") if tot[k]})
print("problems:", len(problems))
for p in problems[:20]:
    print("  ", p)
out.write_text(json.dumps({"total": tot, "modules": mods, "problems": problems}, indent=1, sort_keys=True), encoding="utf-8")
