"""extract.py <section.md> <path suffix> <out>: write the file block of a section."""
import re, sys
from pathlib import Path
sec, suffix, out = sys.argv[1:4]
lines = Path(sec).read_text().splitlines()
for i, line in enumerate(lines):
    m = re.match(r"<!-- file: (.*) -->", line)
    if m and m.group(1).endswith(suffix):
        j = i + 1
        while not lines[j].startswith("```"):
            j += 1
        k = j + 1
        body = []
        while not lines[k] == "```":
            body.append(lines[k]); k += 1
        Path(out).write_text("\n".join(body) + "\n")
        print("wrote", out, len(body), "lines from line", i + 1)
        break
else:
    sys.exit("not found")
