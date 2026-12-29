import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline")
exec(open("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline/p05_tables.py").read().split("B = files")[0])
C = files("C"); B = files("B")
rs = rows(CASE / "retention6w.csv")
head, body = rs[0], rs[1:]
for start in ("2026-11-09", "2026-11-12", "2026-11-15", "2026-11-16"):
    kept = [r for r in body if r[0] >= start]
    f = {**C, "retention": write_rows([head, *kept])}
    res = info(f"table starts {start}", run(f), ("## Retention",))
    code, err, out, md, js, o = res
    print("    windows W0 states:", [l[:100] for l in section(md,"## Retention") if "against the window before" in l])
    print("    data check rows:", [l[:200] for l in section(md,"## Data checks") if "parts" in l or "missing or" in l])
    print("    What moved:", [l[:160] for l in section(md,"## What moved") if l.startswith("| Daily")])
