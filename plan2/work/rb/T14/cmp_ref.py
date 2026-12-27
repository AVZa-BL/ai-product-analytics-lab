import re, subprocess, sys
from pathlib import Path
P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
BLOCK = re.compile(r"<!-- file: (?P<path>[^ ]+) -->\n(?P<fence>`{3,})[^\n]*\n(?:(?P=fence)\n|(?P<body>.*?)\n(?P=fence)\n)", re.S)
tid = sys.argv[1]
t = (P / f"sections/{tid}.md").read_text()
for m in BLOCK.finditer(t):
    rel = m.group("path").removeprefix("analyst-iv-diagnose/")
    body = (m.group("body") + "\n") if m.group("body") is not None else ""
    ref = (P / "rebase/reference/tree" / rel).read_text()
    Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/rb/T14/_b.txt").write_text(body)
    d = subprocess.run(["diff", "-u", "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/rb/T14/_b.txt", str(P / "rebase/reference/tree" / rel)], capture_output=True, text=True).stdout
    print(rel, "IDENTICAL" if not d else f"diff lines: {len(d.splitlines())}")
    if d and "--full" in sys.argv: print(d)
