import sys
sys.path.insert(0, ".")
from tests import rules_harness as h
rows = h.load_rows()
bad = 0
for name, row in rows.items():
    fx = h.fixture(row["fixture"])
    report = h.typed(row)
    avail = {"report": report, "ledger": fx.ledger, "closed": fx.closed, "gates": fx.gates}
    import inspect
    problems = []
    for n, check in h.checks(("evidence", "figures", "claims")):
        wanted = inspect.signature(check).parameters
        problems += check(**{k: avail[k] for k in wanted})
    problems = tuple(p for p in problems if p.where == report.sentences[-1].id)
    why = h.refusal(row, problems)
    if why:
        bad += 1
        print("NOT MET", name, why[:200])
print(len(rows), "rows,", bad, "not met")
