import re,sys
from pathlib import Path
P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
BLOCK = re.compile(r"<!-- file: (?P<path>[^ ]+) -->\n(?P<fence>`{3,})[^\n]*\n(?:(?P=fence)\n|(?P<body>.*?)\n(?P=fence)\n)", re.S)
for sec in sys.argv[1:]:
    for d in ("sections-old","sections"):
        txt=(P/d/f"{sec}.md").read_text()
        for m in BLOCK.finditer(txt):
            if "/tests/" not in m.group("path"): continue
            body=(m.group("body") or "").split("\n")
            for i,l in enumerate(body,1):
                if l.startswith("from analyst_iv_diagnose.") and "import" in l and (l.endswith("(") or True):
                    pass
            first=[i for i,l in enumerate(body,1) if l.startswith("from analyst_iv_diagnose.")]
            print(d, sec, m.group("path").split("/")[-1], "first diagnose import line", first[0] if first else None)
