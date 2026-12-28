"""Build a private copy of the project as it stood before T29's sources, with T29's tests."""
import re
import shutil
from pathlib import Path

P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
SB = P / "sandbox2/analyst-iv-diagnose"
dest = P / "work/fixb-G3/red"
if dest.exists():
    shutil.rmtree(dest)
dest.mkdir()
for part in ("src", "tests"):
    shutil.copytree(SB / part, dest / part, ignore=shutil.ignore_patterns("__pycache__"))
shutil.copy(SB / "pyproject.toml", dest / "pyproject.toml")
S = dest / "src/analyst_iv_diagnose"

# draft.py: no ACT_MARKERS, no prompt bullet
t = (S / "draft.py").read_text()
a = t.index("ACT_MARKERS: Final")
b = t.index("_CAPS")
t = t[:a] + t[b:]
a = t.index('    "- Reasons and actions:')
b = t.index('    "- The statement after the ledger')
t = t[:a] + t[b:]
(S / "draft.py").write_text(t)

# tables.py: no data_needs_line
t = (S / "tables.py").read_text()
a = t.index("def data_needs_line")
b = t.index("def not_supported")
(S / "tables.py").write_text(t[:a] + t[b:])
# report.py: its imports of data_needs_line stay out of the way
t = (S / "report.py").read_text()
t = t.replace("    data_needs_line,\n", "", 1)
a = t.index("                if held.open and sentence.action")
b = t.index('                lines += ["", *gate_line(')
t = t[:a] + t[b:]
a = t.index("def _fell")
b = t.index("def _sentence(")
t = t[:a] + t[b:]
(S / "report.py").write_text(t)

# verify_gates.py: no event frame
t = (S / "verify_gates.py").read_text()
t = t.replace('    if label is None and sentence.event and _ONSET_FRAMES.search(sentence.text):\n        label = "event frame"\n', "", 1)
(S / "verify_gates.py").write_text(t)

# verify_reasons.py: no product-action rules; the stub of the kept-set conditions is back
t = (S / "verify_reasons.py").read_text()
a = t.index("def _cited(")
b = t.index("def check_reasons(")
t = t[:a] + t[b:]
t = t.replace("from analyst_iv_diagnose.draft import ACT_MARKERS, ClosedSets, DraftReport, Expect, Sentence", "from analyst_iv_diagnose.draft import ClosedSets, DraftReport, Sentence", 1)
a = t.index("_PRODUCT_ACTIONS: Final")
b = t.index("_FRAME: Final")
t = t[:a] + t[b:]
t = t.replace("            *_relation(sentence, _cited(sentence, ledger), related),\n", "", 1)
a = t.index("            *(\n                _product(")
b = t.index("        ]\n        problems += [")
t = t[:a] + t[b:]
t += '''

def conditions_on_kept_set(kept: DraftReport, gates: Gates) -> tuple[Problem, ...]:
    """The conditions that read the kept set (5 and 7); none are asked for yet."""
    return ()
'''
(S / "verify_reasons.py").write_text(t)

# verify.py: the stub is composed again
t = (S / "verify.py").read_text()
t = t.replace("from analyst_iv_diagnose.verify_reasons import check_reasons\n", "from analyst_iv_diagnose.verify_reasons import check_reasons, conditions_on_kept_set\n", 1)
t = t.replace("    while left := verify(kept, ledger, gates, closed):", "    while left := (*verify(kept, ledger, gates, closed), *conditions_on_kept_set(kept, gates)):", 1)
(S / "verify.py").write_text(t)
print("red copy built")
