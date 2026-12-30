from pathlib import Path
ROOT = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
S = ROOT / "sections"
EDITS = [
    (["T33.md", "T33.tpl.md"],
     "(design 11) and hold the case's own figures (contract 1 and 8.2):",
     "(design 11) and hold the case's own figures (contract 1, 4.9 and 8.2):"),
    (["T34.md", "T34.tpl.md"],
     "(contract 1 and 8.2: D1 retention of installs falls from 37.50% to 35.41%, -2.08 pp, with the Newcombe interval [-3.92, -0.24]; iOS installs fall by 49.40% (contract 1) and were below the base week on 7 of 7 days (contract 9.4);",
     "(contract 1, 4.9 and 8.2: D1 retention of installs falls from 37.50% to 35.41%, -2.08 pp, with the Newcombe interval [-3.92, -0.24]; iOS installs fall by 49.40% and were below the base week on 7 of 7 days;"),
]
for names, old, new in EDITS:
    for name in names:
        p = S / name
        t = p.read_text(encoding="utf-8")
        assert t.count(old) == 1, (name, t.count(old))
        p.write_text(t.replace(old, new), encoding="utf-8")
        print("edited", name)
