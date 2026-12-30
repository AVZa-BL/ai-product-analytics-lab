"""Append the F5 rows to tests/data/rules/figures.json (run once, with python3 -I)."""
import json, copy, sys
path = sys.argv[1]
raw = open(path).read()
rows = json.loads(raw)
assert json.dumps(rows, indent=2, ensure_ascii=False) + "\n" == raw
by = {}
for r in rows:
    by.setdefault((r["id"], r["ok"]), r)
ios = by[("D2-figure", True)]        # where / platform=iOS, cites own_change_pct of iOS
android = by[("D2-figure", False)]   # where / platform=Android
move = by[("D2-direction", True)]    # what_moved / all, cites change_pct, base, current
period = by[("D2-period", True)]     # what_moved / all, cites current + window dates
CHANGE = move["cites"][0]
BASE, CURRENT = move["cites"][1], move["cites"][2]
DATES = period["cites"][1]

def row(model, id_, ok, why, text, cites):
    r = copy.deepcopy(model)
    r.update(id=id_, ok=ok, why=why, text=text, cites=cites)
    return r

new = [
    row(android, "D2-direction", False, "D2 direction", "Android is 2.08% down.", android["cites"]),
    row(android, "D2-direction", False, "D2 direction", "Android, 2.08% down on the week.", android["cites"]),
    row(ios, "D2-direction", False, "D2 direction", "iOS is 12.07% up on the week.", ios["cites"]),
    row(move, "D2-direction", True, "", "Daily active players are 7.99% down on the week.", [CHANGE]),
    row(move, "D2-direction", True, "", "Daily active players fell from 5,688.7 down to 5,234.4.", [CHANGE, BASE, CURRENT]),
    row(move, "D2-period", True, "", "Daily active players fell 7.99% in the week that began on 23.11.2026.", [CHANGE, DATES]),
    row(move, "D2-period", False, "D2 period token", "Daily active players fell 7.99% in the week that began on 30.11.2026.", [CHANGE, DATES]),
]
rows += new
open(path, "w").write(json.dumps(rows, indent=2, ensure_ascii=False) + "\n")
print("rows", len(rows))
