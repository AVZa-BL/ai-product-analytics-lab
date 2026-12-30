"""Prose-only edits of the sections (and their templates) for group F22. Every old text must stand exactly once in
each file named; the same new text goes into the section and its template."""
from pathlib import Path
ROOT = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
S = ROOT / "sections"

EDITS = [
    # CIT-04 (T15, plain Markdown)
    (["T15.md"],
     "each typed again in the words and the order of contract 9.1, 9.2 and 8.4.",
     "each typed again in the words and the order of contract 9.1 and 9.2 (the cause table with its product tests, the predictions and the "
     "phrases that name what a fit did not read), 8.4 (the twelve instrumentation words) and 8.6 (the eight pause words)."),
    # CIT-05 (T28, frozen: section and template by hand)
    (["T28.md", "T28.tpl.md"],
     "for the free-text action `product_action` only; contract 10 says a kept sentence of kind `acts`, which every recommendation is, so a run that keeps a `monitor` would otherwise stop.",
     "for the free-text action `product_action` only. Contract 10 asks for the notice beside each free-text `product_action`; the text of the contract that this task "
     "was first written from asked for it whenever a kept sentence has kind `acts`, which every recommendation has, so a run that keeps a `monitor` would otherwise stop "
     "(the amendment *The notice beside a free-text action* records the choice)."),
    # CIT-10 (b) (T23, section and template by hand)
    (["T23.md", "T23.tpl.md"],
     "stays in the report (contract 9.5) and is not read here (design 8).",
     "stays in the report (contract 9.5) and is not read here (the plan moves rule D17 out of design 8's `verify_gates`, see the refinement *Where rule D17 is checked*)."),
    # CIT-10 (a) (T33 safe, T34 unsafe: both by hand)
    (["T33.md", "T33.tpl.md"],
     "by literals from high-precision decimals and hold the case's own figures (design 11): the D1 retention of installs falls from 37.50% to 35.41%, -2.08 pp with the Newcombe interval [-3.92, -0.24], and iOS installs fall by 49.40%.",
     "by literals from high-precision decimals (design 11) and hold the case's own figures (contract 1 and 8.2): the D1 retention of installs falls from 37.50% to 35.41%, -2.08 pp with the Newcombe interval [-3.92, -0.24], and iOS installs fall by 49.40%."),
    (["T34.md", "T34.tpl.md"],
     "The tests therefore hold the case's figures as literals, counted once from the CSV outside the repository with the formulas written out (design 11: D1 retention of installs falls from 37.50% to 35.41%, -2.08 pp, with the Newcombe interval [-3.92, -0.24]; iOS installs fall by 49.40% and were below the base week on 7 of 7 days;",
     "The tests therefore hold the case's figures as literals (design 11), counted once from the CSV outside the repository with the formulas written out (contract 1 and 8.2: D1 retention of installs falls from 37.50% to 35.41%, -2.08 pp, with the Newcombe interval [-3.92, -0.24]; iOS installs fall by 49.40% (contract 1) and were below the base week on 7 of 7 days (contract 9.4);"),
    (["T34.md", "T34.tpl.md"],
     "| The figures of design 11, or an onset claimed where 42 days are not held. |",
     "| The figures of contract 4.9, or an onset claimed where 42 days are not held. |"),
    # NEW2-01 (T25, section and template by hand)
    (["T25.md", "T25.tpl.md"],
     "and D19 have no code, and `diagnosis.json` still lists D1 to D19 as verified, as the contract's section 9.3 prescribes; they get code in T26 to T36.",
     "and D19 have no code, and they get it in T26 to T36; `diagnosis.json` lists D1 to D19 as verified from the first version of the report, which is the plan's choice "
     "and not the contract's, and owner question Q17 asks whether it should."),
]

for names, old, new in EDITS:
    for name in names:
        p = S / name
        t = p.read_text(encoding="utf-8")
        assert t.count(old) == 1, (name, old[:60], t.count(old))
        p.write_text(t.replace(old, new), encoding="utf-8")
        print("edited", name)
