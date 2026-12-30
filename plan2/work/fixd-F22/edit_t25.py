from pathlib import Path
ROOT = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
old = ("and D19 have no code, and they get it in T26 to T36; `diagnosis.json` lists D1 to D19 as verified from the first version of the report, which is the plan's choice "
       "and not the contract's, and owner question Q17 asks whether it should.")
new = ("and D19 have no code, and `diagnosis.json` still lists D1 to D19 as verified, from the first version of the report on: that is the plan's choice and not "
       "the contract's, and owner question Q17 asks whether it should; they get code in T26 to T36.")
for name in ("T25.md", "T25.tpl.md"):
    p = ROOT / "sections" / name
    t = p.read_text(encoding="utf-8")
    assert t.count(old) == 1, name
    p.write_text(t.replace(old, new), encoding="utf-8")
    print("edited", name)
