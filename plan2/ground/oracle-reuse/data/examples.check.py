"""Counts and shape checks of examples.json (stdlib only). Run: python examples.check.py

Reads examples.json beside this file and ../../reconcile.md (the list of unsettled records).
Prints the counts; exits 1 on the first broken assertion.
"""
import collections
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
RECORDS = json.loads((HERE / "examples.json").read_text(encoding="utf-8"))
RECONCILE = (HERE.parents[1] / "reconcile.md").read_text(encoding="utf-8")

KEYS20 = ["id", "ok", "why", "section", "kind", "text", "cites", "metric", "windows", "segment", "event", "age",
          "cause_kind", "predicts", "check", "action", "expect", "fixture", "others", "prior"]
EXTRA = ["row", "cell", "line", "repeat_of", "battery", "notation_cites"]

# --- shape ---
for i, r in enumerate(RECORDS):
    missing = [k for k in KEYS20 + EXTRA if k not in r]
    assert not missing, (i, r.get("id"), "missing keys", missing)
    assert list(r)[:20] == KEYS20, (i, r["id"], "the first 20 keys are not the anchor keys in order")
    assert isinstance(r["ok"], bool), (i, r["id"])
    assert (r["why"] == "") == r["ok"], (i, r["id"], "why must be empty exactly when ok", r["why"])
    for c in r["cites"]:
        assert isinstance(c, str) and ("|" in c or re.fullmatch(r"paragraph \d+", c)), (i, r["id"], "cite", c)
    for c in r.get("cites_unresolved", []):
        assert isinstance(c, str), (i, r["id"], c)

# one id per row and one row per id
rows_of_id, ids_of_row = collections.defaultdict(set), collections.defaultdict(set)
for r in RECORDS:
    rows_of_id[r["id"]].add(r["row"])
    ids_of_row[r["row"]].add(r["id"])
for k, v in rows_of_id.items():
    assert len(v) == 1, ("id on several rows", k, sorted(v))
for k, v in ids_of_row.items():
    assert len(v) == 1, ("several ids on one row", k, sorted(v))

# a repeat points at a printed cell with the same text
by_cell = {r["cell"]: r for r in RECORDS if r["cell"] is not None}
assert len(by_cell) == sum(1 for r in RECORDS if r["cell"] is not None), "cell numbers repeat"
for r in RECORDS:
    if r["repeat_of"] is not None:
        assert by_cell[r["repeat_of"]]["text"] == r["text"], (r["id"], r["cell"], "repeat_of text differs")

# no unsettled record that reconcile.md does not list (a line "UNSETTLED <id>@<cell or hidden>")
listed = set(re.findall(r"^UNSETTLED (\S+)", RECONCILE, flags=re.M))
for r in RECORDS:
    if r.get("unsettled"):
        token = f"{r['id']}@{r['cell'] if r['cell'] is not None else 'hidden'}"
        assert token in listed, ("unsettled record not listed in reconcile.md", token)
assert listed == {f"{r['id']}@{r['cell'] if r['cell'] is not None else 'hidden'}" for r in RECORDS if r.get("unsettled")}, \
    "reconcile.md lists a record that is not unsettled"

# --- counts ---
printed = [r for r in RECORDS if r["cell"] is not None]
run = [r for r in RECORDS if r["repeat_of"] is None]
print(f"records                       {len(RECORDS)}")
print(f"printed cells (with a cell)   {len(printed)}   (+2 D17 report-text cells that have no record: {len(printed) + 2})")
print(f"repeat_of set (skipped)       {len(RECORDS) - len(run)}")
print(f"run sentences (repeat_of null) {len(run)}   (incl. {sum(1 for r in RECORDS if r['cell'] is None)} not printed)")
print(f"Pass                          {sum(1 for r in RECORDS if r['ok'])}")
print(f"Fail                          {sum(1 for r in RECORDS if not r['ok'])}")
print(f"unsettled                     {sum(1 for r in RECORDS if r.get('unsettled'))}")
print(f"with cites_unresolved         {sum(1 for r in RECORDS if r.get('cites_unresolved'))}")
print(f"cites / unresolved            {sum(len(r['cites']) for r in RECORDS)} / {sum(len(r.get('cites_unresolved', [])) for r in RECORDS)}")
print("per contract section (records, Pass, Fail):")
per = collections.OrderedDict()
for r in RECORDS:
    s = r["row"].split()[0]
    n, p, f = per.get(s, (0, 0, 0))
    per[s] = (n + 1, p + r["ok"], f + (not r["ok"]))
for s, (n, p, f) in sorted(per.items()):
    print(f"  {s:<4} {n:>4} {p:>4} {f:>4}")
print("OK: all assertions held")
