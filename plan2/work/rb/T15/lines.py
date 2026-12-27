import re, sys
from pathlib import Path
P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
BLOCK = re.compile(r"<!-- file: (?P<path>[^ ]+) -->\n(?P<fence>`{3,})[^\n]*\n(?:(?P=fence)\n|(?P<body>.*?)\n(?P=fence)\n)", re.S)
tid, rel, pat = sys.argv[1:4]
for d in ("sections-old", "sections"):
    t = (P / d / f"{tid}.md").read_text()
    for m in BLOCK.finditer(t):
        if m.group("path").endswith(rel):
            for i, ln in enumerate(m.group("body").split("\n"), 1):
                if ln.startswith(pat):
                    print(d, rel, i, ln)
