"""Run the data recipes of contract section 1 that the built code (T17) can run, and say for each
what the ledger does against the T17 case ledger.

The T17 command has --header, --breakdown, --current, --base, --no-model, --out, --force. The
roles retention, changelog and players are read by the door (DiagnoseRequest.paths takes them)
but nothing computes them yet, so those recipes cannot take effect.

Writes work-fixtures/recipes_run.json (summary) and prints it.  Scratch files go to
work-fixtures/recipes/.  Run with the ref venv python.
"""

import csv
import io
import json
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
sys.dont_write_bytecode = True
G = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground")
FILES = G / "work-fixtures" / "casefiles"
OUT = G / "work-fixtures" / "recipes"
OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(G / "ref" / "analyst-iv-diagnose" / "src"))

from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare  # noqa: E402
from analyst_iv_diagnose.errors import InputError  # noqa: E402
from analyst_iv_diagnose.locations import family_of, parse  # noqa: E402
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS  # noqa: E402

PY = str(G / "ref" / ".venv" / "bin" / "python")
BASE = {"header": FILES / "header.md", "brief": FILES / "brief.md", "breakdown": FILES / "breakdown.csv"}


def run(paths, current=None, base=None):
    request = DiagnoseRequest(paths=paths, current=current, base=base, no_model=True, max_repairs=DEFAULT_MAX_REPAIRS)
    return prepare(request)


def table(prepared):
    out = {}
    for e in prepared.ledger:
        out[e.location] = e
    return out


def summarise(prepared):
    fams = Counter(family_of(e.location) or "parsed" for e in prepared.ledger)
    states = {}
    for e in prepared.ledger:
        if family_of(e.location) == "check":
            k = parse(e.location).keys
            states[k["name"] + "." + k["stat"]] = e.text.split(";")[0]
    return {
        "entries": len(prepared.ledger),
        "families": dict(fams),
        "checks": states,
        "withheld": sorted(
            {(family_of(e.location), parse(e.location).keys.get("win")) for e in prepared.ledger if e.withheld and family_of(e.location)},
            key=str,
        ),
        "questions": [q.text for q in prepared.questions],
        "premise_state": prepared.gates.premise_state if prepared.gates else None,
        "actions": list(prepared.gates.actions) if prepared.gates else None,
    }


def kind_stat(k):
    if family_of(k) is None:
        return ("parsed", k)
    return (parse(k).kind, parse(k).keys.get("stat"))


def diff(base, other):
    a, b = table(base), table(other)
    added = [k for k in b if k not in a]
    removed = [k for k in a if k not in b]
    changed = [
        (k, a[k].text, b[k].text, a[k].withheld, b[k].withheld)
        for k in a
        if k in b and (a[k].text != b[k].text or a[k].withheld != b[k].withheld)
    ]
    return added, removed, changed


def edit_header(fn, name):
    path = OUT / name / "header.md"
    path.parent.mkdir(exist_ok=True)
    path.write_text(fn((FILES / "header.md").read_text()))
    return path


def cli(paths, extra, name):
    out = OUT / (name + "-out")
    cmd = [PY, "-B", "-m", "analyst_iv_diagnose", "diagnose", "--no-model", "--force", "--out", str(out)]
    for role, p in paths.items():
        if role in ("header", "breakdown"):
            cmd += [f"--{role}", str(p)]
    cmd += extra
    run_ = subprocess.run(cmd, capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    return {"exit": run_.returncode, "stderr": run_.stderr.strip().splitlines()[-3:], "files": sorted(p.name for p in out.glob("*")) if out.exists() else []}


results = {}
baseline = run(BASE)
results["baseline (the T17 case: header, brief, breakdown)"] = summarise(baseline)

# 1. partial_failed
h = edit_header(lambda t: t.rstrip("\n") + "\ndata_through: 2026-11-29 14:00\n", "partial_failed")
p = run({**BASE, "header": h})
add, rem, chg = diff(baseline, p)
results["partial_failed"] = {
    **summarise(p),
    "added": [kind_stat(k) for k in add],
    "removed": len(rem),
    "changed": len(chg),
    "withheld_in_detail": Counter(
        f"{family_of(e.location)}|{parse(e.location).keys.get('win')}" for e in p.ledger if e.withheld and family_of(e.location)
    ),
    "withheld_gained_vs_baseline": Counter(
        f"{family_of(e.location)}|{parse(e.location).keys.get('win')}"
        for e in p.ledger
        if e.withheld and family_of(e.location) and not table(baseline)[e.location].withheld
    ),
    "cli": cli({**BASE, "header": h}, [], "partial_failed"),
}

# 2. noretention (no --retention, no --players: what T17 does with these inputs)
results["noretention"] = {**summarise(baseline), "cli": cli(BASE, [], "noretention"), "same_as_baseline": True}

# 3. tier, read literally: a third dimension whose one value is the digit-only name 2
def with_tier(text):
    rows = list(csv.DictReader(io.StringIO(text)))
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["period", "platform", "country", "tier", "value"])
    for x in rows:
        total = x["platform"] == "(total)"
        w.writerow([x["period"], x["platform"], x["country"], "(total)" if total else "2", x["value"]])
    return out.getvalue()


tdir = OUT / "tier"
tdir.mkdir(exist_ok=True)
(tdir / "breakdown.csv").write_text(with_tier((FILES / "breakdown.csv").read_text()))
try:
    p = run({**BASE, "breakdown": tdir / "breakdown.csv"})
    add, rem, chg = diff(baseline, p)
    tier_rows = {
        parse(e.location).keys["stat"]: e.text
        for e in p.ledger
        if family_of(e.location) == "split" and parse(e.location).keys.get("dim") == "tier" and parse(e.location).keys["seg"] == "tier=2"
    }
    results["tier (one value, `2`)"] = {
        **summarise(p),
        "added_entries": len(add),
        "tier_equal_2_split_entries": tier_rows,
        "cli": cli({**BASE, "breakdown": tdir / "breakdown.csv"}, [], "tier"),
    }
except InputError as error:
    results["tier (one value, `2`)"] = {"refused": str(error)}

# 4. daypair: header without windows, basis day_vs_week_earlier; windows from the flags; no players flag at T17
dh = OUT / "daypair" / "header.md"
dh.parent.mkdir(exist_ok=True)
text = (FILES / "header.md").read_text()
dh.write_text(
    "\n".join(l for l in text.splitlines() if not l.startswith(("current:", "base:"))).replace("basis: week_over_week", "basis: day_vs_week_earlier") + "\n"
)
p = run({**BASE, "header": dh}, current="2026-11-29", base="2026-11-22")
add, rem, chg = diff(baseline, p)
results["daypair (without --players)"] = {
    **summarise(p),
    "families_gone_vs_baseline": sorted({family_of(k) for k in rem if family_of(k)}),
    "window_dates": [e.text for e in p.ledger if e.location.startswith("window|win=\"W1\"|stat=\"dates\"")],
    "range_W1": [(parse(e.location).keys["stat"], e.text) for e in p.ledger if family_of(e.location) == "range" and parse(e.location).keys["win"] == "W1"],
    "cli": cli({**BASE, "header": dh}, ["--current", "2026-11-29", "--base", "2026-11-22"], "daypair"),
}

# 5. retention6w and campaign_logged: no flag, nothing computes them: pass the file to the door only
pause = "2026-11-23,,campaign,platform=iOS,,iOS paid acquisition pause: iOS paid user acquisition paused"
cl = OUT / "campaign_logged" / "changelog.csv"
cl.parent.mkdir(exist_ok=True)
cl.write_text((FILES / "changelog.csv").read_text().rstrip("\n") + "\n" + pause + "\n")
for name, roles in (
    ("retention6w", {"retention": FILES / "retention6w.csv"}),
    ("campaign_logged", {"changelog": cl, "retention": FILES / "retention.csv"}),
):
    p = run({**BASE, **roles})
    add, rem, chg = diff(baseline, p)
    results[name + " (file given to the door only)"] = {
        "records": [(r.file, r.kind, r.bytes) for r in p.inputs.records],
        "entries": len(p.ledger),
        "ledger_differs_from_baseline": bool(add or rem or chg),
        "cli_flag_exists": subprocess.run([PY, "-B", "-m", "analyst_iv_diagnose", "diagnose", "--help"], capture_output=True, text=True).stdout.count(f"--{'changelog' if name == 'campaign_logged' else 'retention'} "),
    }

json.dump(results, open(G / "work-fixtures" / "recipes_run.json", "w"), indent=1, default=str)
print(json.dumps(results, indent=1, default=str))
