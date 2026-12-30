import re, sys
from pathlib import Path
ROOT = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
SANDBOX = ROOT / "sandbox2" / "analyst-iv-diagnose"
sec = ROOT / "sections" / "T03.md"
text = sec.read_text(encoding="utf-8")
rel = "analyst-iv-diagnose/src/analyst_iv_diagnose/parameters.py"
lines = text.split("\n")
heads = [i for i, l in enumerate(lines) if l.strip() == f"<!-- file: {rel} -->"]
assert len(heads) == 1, heads
i = heads[0] + 1
m = re.match(r"^(`{3,})", lines[i])
assert m, lines[i]
fence = m.group(1)
j = i + 1
while not (lines[j].startswith(fence) and set(lines[j].strip()) == {"`"}):
    j += 1
new = (SANDBOX / "src/analyst_iv_diagnose/parameters.py").read_text(encoding="utf-8")
assert new.endswith("\n") and not new.endswith("\n\n")
body = new[:-1].split("\n")
lines[i + 1:j] = body
text = "\n".join(lines)
old = "(contract 5, 7.2 and 7.4, design 4)."
assert text.count(old) == 1
text = text.replace(old, "(contract 5, 7.2 and 7.4).")
sec.write_text(text, encoding="utf-8")
print("T03 patched")
