"""python3 -I patch_block.py SECTION_MD RELPATH : replace the fenced body of the file block of RELPATH with the sandbox file."""
import re, sys
from pathlib import Path
P2 = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
section, rel = Path(sys.argv[1]), sys.argv[2]
text = section.read_text(encoding="utf-8")
new = (P2 / "sandbox2" / rel).read_text(encoding="utf-8")
assert new.endswith("\n") and not new.endswith("\n\n")
pat = re.compile(r"(<!-- file: " + re.escape(rel) + r" -->\n(`{3,})[^\n]*\n)(.*?)\n(\2\n)", re.S)
ms = list(pat.finditer(text))
assert len(ms) == 1, len(ms)
m = ms[0]
fence = m.group(2)
assert fence not in new, "fence collides"
out = text[: m.start(3)] + new[:-1] + text[m.end(3):]
section.write_text(out, encoding="utf-8")
print("patched", section.name, rel, len(m.group(3)), "->", len(new) - 1)
