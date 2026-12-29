import re, sys, difflib
from pathlib import Path
sec, rel = sys.argv[1], sys.argv[2]
sb = Path("sandbox2/analyst-iv-diagnose") / rel
text = Path(f"sections/{sec}.md").read_text()
m = re.search(r"<!-- file: analyst-iv-diagnose/" + re.escape(rel) + r" -->\n```[a-z]*\n(.*?)\n```\n", text, re.S)
old = m.group(1) + "\n"
new = sb.read_text()
d = list(difflib.unified_diff(old.splitlines(), new.splitlines(), "section", "sandbox", lineterm="", n=1))
print("\n".join(d) if d else "IDENTICAL")
