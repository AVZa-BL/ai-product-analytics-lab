import re, sys
from pathlib import Path
P2 = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
BLOCK = re.compile(r"<!-- (?P<kind>file|patch|copy): (?P<path>[^ ]+?)(?: from (?P<src>[^ ]+?))? -->\n(?P<fence>`{3,})[^\n]*\n(?:(?P=fence)\n|(?P<body>.*?)\n(?P=fence)\n)", re.S)
rel = sys.argv[1]
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
for p in sorted((P2/"sections").glob("T[0-9][0-9].md")):
    text = p.read_text(encoding="utf-8")
    for m in BLOCK.finditer(text):
        if m.group("kind") == "file" and m.group("path") == rel:
            body = m.group("body")
            (out / f"{p.stem}.txt").write_text(("" if body is None else body + "\n"), encoding="utf-8")
            print(p.stem, m.start())
