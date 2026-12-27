"""Write every <!-- file: P --> block of a section under DEST (relative to the project folder)."""
import re, sys
from pathlib import Path
BLOCK = re.compile(r"<!-- (?P<kind>file|patch|copy): (?P<path>[^ ]+?)(?: from (?P<src>[^ ]+?))? -->\n(?P<fence>`{3,})[^\n]*\n(?:(?P=fence)\n|(?P<body>.*?)\n(?P=fence)\n)", re.S)
sec, dest = Path(sys.argv[1]), Path(sys.argv[2])
for m in BLOCK.finditer(sec.read_text()):
    assert m["kind"] == "file", m["kind"]
    rel = m["path"].removeprefix("analyst-iv-diagnose/")
    out = dest / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text((m["body"] or "") + "\n")
    print("wrote", rel)
