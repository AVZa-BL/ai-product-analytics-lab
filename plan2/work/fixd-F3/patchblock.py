"""python3 -I patchblock.py <section.md> <path relative to the repo, as in the file comment> <sandbox file>
Replace the fenced body of that file's block in the section with the exact text of the sandbox file."""
import re
import sys
from pathlib import Path

section, rel, source = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
text = section.read_text(encoding="utf-8")
pattern = re.compile(
    r"(<!-- file: " + re.escape(rel) + r" -->\n(?P<fence>`{3,})[^\n]*\n)(?P<body>.*?)\n(?P=fence)\n", re.S
)
found = list(pattern.finditer(text))
assert len(found) == 1, (rel, len(found))
new = source.read_text(encoding="utf-8")
assert new.endswith("\n") and not new.endswith("\n\n")
m = found[0]
section.write_text(text[: m.start("body")] + new[:-1] + text[m.end("body") :], encoding="utf-8")
print("patched", rel, "in", section.name)
