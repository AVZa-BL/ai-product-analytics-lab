#!/usr/bin/env python3
"""Build assembly/data/mutation_run.json: the account of the tool-made mutation run over the finished tree.

  python3 -I make_mutation_run.py OUT.json FINAL_DIR [FINAL_DIR ...]

FINAL_DIR = classify/final-a, final-b1, final-b2 (each holds designation.json, evidence_only.json and chk/).
Reads: mut/run-final/results.jsonl (latest row per id), mut_final.json (made by mut_final.py), the verdicts of
classify/t*/out/*/verify.json and classify/unc, dropped.jsonl of the run.
Checks: every recorded mutant has exactly one end state; every survivor has one verdict; every verdict "gap" is
either designated (a test that kills it) or evidence-only, never both and never neither; every designated mutant was
proved killed by the independent final proof (its chk file has a KILLS line for it and no NOKILL/IDLE line).
Prints problems and writes OUT.json only when there are none.
"""
import collections, glob, json, re, sys
from pathlib import Path

W = Path(__file__).resolve().parent
out = Path(sys.argv[1])
finals = [Path(a).resolve() for a in sys.argv[2:] if not a.startswith("--")]
MF = json.loads((W / "mut_final.json").read_text(encoding="utf-8"))
problems = []

latest = {}
for line in (W / "mut/run-final/results.jsonl").read_text(encoding="utf-8").splitlines():
    if line.strip():
        r = json.loads(line)
        latest[r["id"]] = r
dropped = sum(1 for _ in (W / "mut/run-final/dropped.jsonl").read_text(encoding="utf-8").splitlines() if _.strip())

unc = {}
for line in (W / "classify/unc/unc-run.out").read_text(encoding="utf-8").splitlines():
    m = re.match(r"^(\S+) \| rc (\d+) \|", line)
    if m:
        unc[m.group(1)] = int(m.group(2))

verdict = {}
for f in sorted(glob.glob(str(W / "classify/t*/out/*/verify.json"))):
    for r in json.load(open(f))["results"]:
        verdict[r["id"]] = r

designated, evidence = {}, {}
proved = set()
for d in finals:
    for x in json.loads((d / "designation.json").read_text(encoding="utf-8")):
        if x["id"] in designated:
            problems.append("designated twice: " + x["id"])
        designated[x["id"]] = x["file"]
    for x in json.loads((d / "evidence_only.json").read_text(encoding="utf-8")):
        if x["id"] in evidence:
            problems.append("evidence-only twice: " + x["id"])
        evidence[x["id"]] = x["reason"]
    for f in sorted((d / "chk").glob("*.txt")):
        text = f.read_text(encoding="utf-8")
        bad = [l for l in text.splitlines() if l.startswith(("NOKILL", "IDLE"))]
        last = [l for l in text.splitlines() if l.startswith("designated")]
        if bad or not last or not re.search(r"not killed 0 idle 0$", last[-1].strip()):
            problems.append(f"{f.name}: proof not clean: {bad[:2]} {last[-1:]}")
        for l in text.splitlines():
            if l.startswith("KILLS"):
                proved.add(l.split()[1])


def end_state(r):
    if r["status"] == "uncovered":
        return "killed-suite" if unc.get(r["id"]) == 1 else "survived"
    if r["status"] == "survived":
        return "killed-confirm" if r.get("confirm") == "killed" else "survived"
    if r["status"] == "killed" and (r.get("status_before_confirm") or r.get("selection") == "whole-suite"):
        return "killed-confirm"
    return r["status"]


def mod(r):
    return r["module"].replace("analyst_iv_diagnose/", "")


DC = re.compile(r"@(?:dataclasses\.)?dataclass\(.*\b(frozen|kw_only|slots)\s*=")
SRC = W.parent / "sandbox2" / "analyst-iv-diagnose" / "src"
_src = {}


def record_flag(r):
    f = SRC / r["module"]
    if f not in _src:
        _src[f] = f.read_text(encoding="utf-8").splitlines()
    return bool(DC.search(_src[f][r["line"] - 1]))


mods = collections.defaultdict(collections.Counter)
tot = collections.Counter()
left = []  # every mutant that no test kills after the pins
for i, r in sorted(latest.items()):
    m = mod(r)
    st = end_state(r)
    tot["mutants"] += 1
    mods[m]["mutants"] += 1
    if st in ("killed", "killed-confirm", "killed-suite"):
        key = {"killed": "killed_first", "killed-confirm": "killed_confirm", "killed-suite": "killed_suite"}[st]
        mods[m][key] += 1
        tot[key] += 1
        continue
    if st in ("timeout", "error"):
        mods[m][st] += 1
        tot[st] += 1
        continue
    if st != "survived":
        problems.append(f"{i}: unexpected end state {st}")
        continue
    v = verdict.get(i)
    if v is None:
        problems.append("no verdict: " + i)
        continue
    fv = v["final_verdict"]
    tot["survived"] += 1
    mods[m]["survived"] += 1
    if fv == "gap":
        tot["gap_" + v["severity"]] += 1
    if record_flag(r):
        tot["record_" + fv.replace("-", "_")] += 1
        tot["record_all"] += 1
    if fv == "gap":
        if i in designated and i in evidence:
            problems.append("both designated and evidence-only: " + i)
        if i in designated:
            if i not in proved:
                problems.append("designated but no KILLS line in the final proof: " + i)
            mods[m]["pinned"] += 1
            tot["pinned"] += 1
            mods[m]["sev_" + v["severity"]] += 1
            tot["sev_" + v["severity"]] += 1
            continue
        if i not in evidence:
            problems.append("gap neither designated nor evidence-only: " + i)
            continue
        kind = "evidence-only (record flag)" if record_flag(r) else "evidence-only"
        kind_key = "evidence_record" if record_flag(r) else "evidence_other"
    else:
        if i in designated or i in evidence:
            problems.append(f"{fv} verdict but listed for a test or as evidence-only: {i}")
        kind = {"equivalent": "equivalent", "unreachable": "unreachable", "unpinned-text": "unpinned text"}[fv]
        kind_key = {"equivalent": "equivalent", "unreachable": "unreachable", "unpinned-text": "unpinned_text"}[fv]
    mods[m][kind_key] += 1
    tot[kind_key] += 1
    left.append({"module": m, "line": r["line"], "col": r["col"], "operator": r["operator"], "variant": r["variant"],
                 "original": r["original"], "mutated": r["mutated"], "kind": kind_key})
for i in designated:
    if i not in latest:
        problems.append("designated id unknown: " + i)
for i in evidence:
    if i not in latest:
        problems.append("evidence-only id unknown: " + i)
if tot["survived"] != tot["pinned"] + len(left):
    problems.append("survived != pinned + left")
if tot["pinned"] != len(designated):
    problems.append(f"pinned {tot['pinned']} != designated {len(designated)}")
if tot["evidence_record"] + tot["evidence_other"] != len(evidence):
    problems.append("evidence-only count differs from the lists")
for k in ("killed_first", "killed_confirm", "killed_suite", "survived", "timeout", "error"):
    want = {"killed_first": MF["total"]["killed"] - tot["killed_confirm"] - MF["total"].get("killed-by-whole-suite", 0),
            "killed_confirm": tot["killed_confirm"], "killed_suite": MF["total"].get("killed-by-whole-suite", 0),
            "survived": MF["total"]["survived"], "timeout": MF["total"]["timeout"], "error": MF["total"]["error"]}[k]
    if tot[k] != want:
        problems.append(f"{k}: {tot[k]} here, {want} in mut_final.json")

left.sort(key=lambda x: (x["kind"], x["module"], x["line"], x["col"], x["operator"], x["variant"]))
data = {
    "generated": tot["mutants"] + dropped,
    "dropped_by_line_cap": dropped,
    "recorded": tot["mutants"],
    "first_pass_killed": tot["killed_first"],
    "confirm_killed": tot["killed_confirm"],
    "suite_killed": tot["killed_suite"],
    "timeout": tot["timeout"],
    "error": tot["error"],
    "survivors": tot["survived"],
    "pinned": tot["pinned"],
    "pinned_by_severity": {s: tot["sev_" + s] for s in ("result", "format", "minor")},
    "equivalent": tot["equivalent"],
    "unreachable": tot["unreachable"],
    "unpinned_text": tot["unpinned_text"],
    "evidence_record": tot["evidence_record"],
    "evidence_other": tot["evidence_other"],
    "gap_by_severity": {s: tot["gap_" + s] for s in ("result", "format", "minor")},
    "record_flags": {"all": tot["record_all"], "equivalent": tot["record_equivalent"], "unreachable": tot["record_unreachable"],
                     "gap": tot["record_gap"], "unpinned_text": tot["record_unpinned_text"]},
    "modules": {m: dict(sorted(c.items())) for m, c in sorted(mods.items())},
    "left": left,
}
print("recorded", data["recorded"], "generated", data["generated"], "| killed first", data["first_pass_killed"], "confirm",
      data["confirm_killed"], "suite", data["suite_killed"], "timeout", data["timeout"], "error", data["error"])
print("survivors judged", data["survivors"], "= pinned", data["pinned"], data["pinned_by_severity"], "+ left", len(left),
      "(equivalent", data["equivalent"], "unreachable", data["unreachable"], "unpinned text", data["unpinned_text"],
      "evidence-only", data["evidence_other"], "+ record flag", data["evidence_record"], ")")
print("problems:", len(problems))
for p in problems[:30]:
    print("  ", p)
if not problems or "--dry" in sys.argv[1:] or out.parent == Path("/tmp"):
    out.write_text(json.dumps(data, indent=1, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print("wrote", out)
sys.exit(1 if problems else 0)
