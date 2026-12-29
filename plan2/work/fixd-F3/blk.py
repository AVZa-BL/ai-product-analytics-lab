import re, sys
from pathlib import Path
P2 = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
BLOCK = re.compile(r"<!-- (?P<kind>file|patch|copy): (?P<path>[^ ]+?)(?: from (?P<src>[^ ]+?))? -->\n(?P<fence>`{3,})[^\n]*\n(?:(?P=fence)\n|(?P<body>.*?)\n(?P=fence)\n)", re.S)
def blocks(sec):
    text = (P2/"sections"/f"{sec}.md").read_text(encoding="utf-8")
    for m in BLOCK.finditer(text):
        if m.group("kind") == "file":
            yield m.group("path"), ("" if m.group("body") is None else m.group("body") + "\n")
if __name__ == "__main__":
    sec, path, out = sys.argv[1:4]
    got = [b for p, b in blocks(sec) if p == path]
    assert len(got) >= 1, (sec, path)
    Path(out).write_text(got[-1], encoding="utf-8")
    print(len(got), "block(s); wrote", out)
