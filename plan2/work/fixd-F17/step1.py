import re, sys
from pathlib import Path
P2 = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
sec, dest = sys.argv[1], Path(sys.argv[2])
text = (P2 / "sections" / f"{sec}.md").read_text(encoding="utf-8")
cut = text.index("### Step 2")
BLOCK = re.compile(r"<!-- file: (?P<path>[^ ]+?) -->\n(?P<fence>`{3,})[^\n]*\n(?:(?P=fence)\n|(?P<body>.*?)\n(?P=fence)\n)", re.S)
for m in BLOCK.finditer(text[:cut]):
    p = m["path"]
    if "/src/" in p: continue
    out = dest / p
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text((m["body"] or "") + "\n", encoding="utf-8")
    print("wrote", p)
