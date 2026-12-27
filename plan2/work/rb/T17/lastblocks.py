import re, sys
from pathlib import Path
BLOCK = re.compile(r"<!-- file: (?P<path>[^ ]+?) -->\n(?P<fence>`{3,})[^\n]*\n(?:(?P=fence)\n|(?P<body>.*?)\n(?P=fence)\n)", re.S)
secs, out, wanted = sys.argv[1], Path(sys.argv[2]), sys.argv[3:]
last = {}
for n in range(0, 17):
    t = (Path(secs) / f"T{n:02d}.md").read_text()
    for m in BLOCK.finditer(t):
        if m.group("path") in wanted:
            last[m.group("path")] = (n, (m.group("body") or "") + "\n")
for p, (n, body) in last.items():
    dest = out / p.split("/", 1)[1]
    dest.write_text(body)
    print(p, "from T%02d" % n)
