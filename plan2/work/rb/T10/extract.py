import re, sys
from pathlib import Path
BLOCK = re.compile(r"<!-- (?P<kind>file|patch): (?P<path>[^ ]+?) -->\n(?P<fence>`{3,})[^\n]*\n(?:(?P=fence)\n|(?P<body>.*?)\n(?P=fence)\n)", re.S)
sec = Path(sys.argv[1]); out = Path(sys.argv[2])
for m in BLOCK.finditer(sec.read_text()):
    p = out / m["path"]
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text((m["body"] or "") + "\n")
    print(m["kind"], m["path"])
