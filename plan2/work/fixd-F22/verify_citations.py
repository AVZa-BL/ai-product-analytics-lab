"""F22: the old wrong citations are gone from the installed plan and each corrected citation names a committed section that holds what is cited."""
import re, sys
from pathlib import Path
ROOT = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
PLAN = (ROOT / "assembly/installed/2026-12-03-analyst-iv-diagnose-replayable-plan.md").read_text(encoding="utf-8")
BEFORE = ROOT / "work/patches/fixd-F22/before"
DESIGN = ROOT / "base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-design.md"
CONTRACT = ROOT / "base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md"

def holders(path, needle):
    h, out = None, set()
    for l in path.read_text(encoding="utf-8").split("\n"):
        m = re.match(r"#{2,3} ([\d.]+)", l)
        if m: h = m.group(1).strip(".")
        if needle in l: out.add(h)
    return out

bad = 0
def check(label, ok):
    global bad
    print(("ok   " if ok else "FAIL ") + label)
    bad += (not ok)

# old claims present before, gone now
OLD = [
    ("T15", "contract 9.1, 9.2 and 8.4."), ("T28", "contract 10 says a kept sentence of kind `acts`"),
    ("T23", "not read here (design 8)."), ("T33", "case's own figures (design 11)"), ("T34", "(design 11: D1 retention"),
    ("T34", "The figures of design 11,"), ("T25", "as the contract's section 9.3 prescribes"), ("T03", "7.4, design 4)"),
    ("T03", "retention.ages and the interval levels are not entries."),
]
for t, old in OLD:
    was = any(old in f.read_text(encoding="utf-8") for f in BEFORE.glob(f"{t}*.md") or BEFORE.glob(f"{t}*.py"))
    if t == "T03":
        was = old in (BEFORE / "T03.md").read_text(encoding="utf-8")
    check(f"{t}: old text {old[:50]!r} was there before and is gone from the plan", was and old not in PLAN)
check("Refinements: 'does not say which rows of section 5 become entries' gone", "does not say which rows of section 5" not in PLAN)
check("Amendment 2: '8 modules are slice 2's own, derived' gone", "modules are slice 2's own, derived" not in PLAN)

# what each corrected citation names holds it
C, D = CONTRACT, DESIGN
for label, doc, needle, want in [
    ("pause word halted in 8.6", C, "halted", "8.6"), ("pause word suspended in 8.6", C, "suspended", "8.6"),
    ("instrumentation word SDK in 8.4", C, "SDK", "8.4"), ("product test holdout in 9.1", C, "rollback, holdout, ramp, experiment", "9.1"),
    ("unread phrase in 9.2", C, "same sign, size not read", "9.2"),
    ("D1 retention 37.50 in contract 1", C, "37.50", "1"), ("35.41 in contract 1", C, "35.41", "1"),
    ("interval -3.92 in 8.2", C, "-3.92", "8.2"), ("-2.08 in 8.2", C, "-2.08", "8.2"),
    ("iOS installs fell 49.40% in 4.9", C, "iOS installs fell 49.40%", "4.9"), ("31.48 in 4.9", C, "31.48", "4.9"), ("2.60 in 4.9", C, "2.60", "4.9"),
    ("7 of 7 days in 4.9", C, "7 of the 7 current days", "4.9"),
    ("Wilson and Newcombe literals in design 11", D, "Wilson and Newcombe literals", "11"),
    ("D17 in design 8's verify_gates", D, "D7, D8, D17, D18", "8"),
    ("notice beside each free-text product_action in contract 10", C, "beside each free-text `product_action` its **notice**", "10"),
    ("Every parameter is printed in the parameters entries in contract 5", C, "Every parameter is printed in the `parameters` entries", "5"),
    ("(4.3, 4.9) in 9.5", C, "(4.3, 4.9)", "9.5"),
    ("eight modules, seven derive, in design 3", D, "Seven of the eight derive from files of slice 1's plan tree", "3"),
]:
    check(f"{label}: sections {sorted(holders(doc, needle))}", want in holders(doc, needle))
check("design 3 does not hold design 4's Inputs (T03 no longer cites design 4 for caps)", "design 4" not in (ROOT / "sections/T03.md").read_text(encoding="utf-8").split("**Files.**")[0])
sys.exit(1 if bad else 0)
