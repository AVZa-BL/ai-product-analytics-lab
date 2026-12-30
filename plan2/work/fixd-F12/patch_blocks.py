import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixd-F1/tools")
import secpatch as sp

T02 = sp.P2 / "sections" / "T02.md"
for rel in (
    "tests/test_ledger.py",
    "tests/test_reader_docx.py",
    "tests/test_reader_table.py",
    "src/analyst_iv_diagnose/readers/docx.py",
):
    sp.from_sandbox(T02, rel)
