import sys
from pathlib import Path
P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
SECTION = P / "sections/T34.md"
SRC = P / "sandbox2/analyst-iv-diagnose/src/analyst_iv_diagnose/report.py"
BEFORE = P / "work/patches/r4cs-S3/report.py.before"
MARK = "<!-- file: analyst-iv-diagnose/src/analyst_iv_diagnose/report.py -->\n"
text = SECTION.read_text(encoding="utf-8")
assert text.count(MARK) == 1
start = text.index(MARK) + len(MARK)
assert text[start:].startswith("```python\n")
body_start = start + len("```python\n")
end = text.index("\n```\n", body_start) + 1  # the newline that ends the body
old_body = text[body_start:end]
assert old_body == BEFORE.read_text(encoding="utf-8"), "the quoted block is not the sandbox file as it was"
new_body = SRC.read_text(encoding="utf-8")
assert new_body.endswith("\n") and not new_body.endswith("\n\n")
SECTION.write_text(text[:body_start] + new_body + text[end:], encoding="utf-8")
print("patched", len(old_body), "->", len(new_body))
