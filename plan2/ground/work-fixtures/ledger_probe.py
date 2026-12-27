"""Real runs for the ledger recipes that a data edit can mimic: short (42 days), tiny (28 days), lean (no (total) row)."""
import csv, io, json, sys
from pathlib import Path
G = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground")
sys.path.insert(0, str(G / "ref" / "analyst-iv-diagnose" / "src"))
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare
from analyst_iv_diagnose.locations import family_of, parse
F = G / "work-fixtures"
OUT = F / "recipes"
rows = list(csv.DictReader(open(F / "casefiles" / "breakdown.csv", newline="")))
days = sorted({r["period"] for r in rows})
def write(name, keep):
    d = OUT / name; d.mkdir(exist_ok=True)
    with open(d / "breakdown.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(["period", "platform", "country", "value"])
        for r in rows:
            if keep(r): w.writerow([r["period"], r["platform"], r["country"], r["value"]])
    return d / "breakdown.csv"
def go(name, keep):
    p = prepare(DiagnoseRequest(paths={"header": F / "casefiles" / "header.md", "breakdown": write(name, keep)}, current=None, base=None, no_model=True, max_repairs=2))
    res = {"questions": [q.text for q in p.questions]}
    if p.questions: return res
    res["range"] = {(parse(e.location).keys["win"], parse(e.location).keys["stat"]): e.text for e in p.ledger if family_of(e.location) == "range"}
    res["range"] = {f"{k[0]}.{k[1]}": v for k, v in res["range"].items()}
    res["checks"] = {parse(e.location).keys["name"] + "." + parse(e.location).keys["stat"]: e.text for e in p.ledger if family_of(e.location) == "check"}
    res["looks"] = {parse(e.location).keys["stat"]: e.text for e in p.ledger if family_of(e.location) == "looks"}
    res["actions"] = list(p.gates.actions)
    res["range_view"] = [str(p.gates.range)]
    return res
out = {
    "case (98 days) range": go("full", lambda r: True),
    "short = last 42 days (n 4)": go("short", lambda r: r["period"] >= days[-42]),
    "tiny = last 28 days (n 2)": go("tiny", lambda r: r["period"] >= days[-28]),
    "lean = no (total) rows": go("lean", lambda r: r["platform"] != "(total)"),
}
json.dump(out, open(F / "ledger_probe.json", "w"), indent=1)
print(json.dumps(out, indent=1))
