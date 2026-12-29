"""Pre-T36 versions of the files T36 changes: the last whole-file quote in the sections T00..T35."""
import re, sys, difflib
from pathlib import Path
P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
PROJ = P / "sandbox2" / "analyst-iv-diagnose"
OUT = P / "work" / "T36" / "pre"
FILES = [
    "src/analyst_iv_diagnose/verify_binding.py", "src/analyst_iv_diagnose/verify_claims.py",
    "src/analyst_iv_diagnose/draft.py", "tests/rules_harness.py", "tests/data/rules/contrast.json",
    "tests/test_event_frames.py", "tests/test_verify_claims.py", "tests/test_harness.py",
    "tests/test_table_72.py", "tests/test_verify_binding.py", "tests/case/case_numbers.py", "tests/recipes.py", "tests/test_log_pipeline.py",
]
secs = sorted(p for p in (P / "sections").glob("T[0-9][0-9].md"))
for rel in FILES:
    mark = f"<!-- file: analyst-iv-diagnose/{rel} -->"
    found = None
    for s in secs:
        text = s.read_text()
        for m in re.finditer(re.escape(mark) + r"\n(`{3,})[a-z]*\n(.*?)\n\1\n", text, re.S):
            found = (s.name, m.group(2) + "\n")
    if not found:
        print("NOT QUOTED", rel); continue
    dest = OUT / rel; dest.parent.mkdir(parents=True, exist_ok=True); dest.write_text(found[1])
    cur = PROJ / rel
    if cur.exists():
        d = list(difflib.unified_diff(found[1].splitlines(), cur.read_text().splitlines(), lineterm="", n=0))
        print(rel, "last quoted in", found[0], "lines", len(found[1].splitlines()), "diff lines vs now", len(d))
    else:
        print(rel, "last quoted in", found[0], "(absent now)")
