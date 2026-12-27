import re, pathlib
P = pathlib.Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
rev = (P / "rebase/REV8.md").read_text()
D = (P / "base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-design.md").read_text().split("\n")
C = (P / "base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md").read_text().split("\n")
items = re.split(r"\n\*\*(\d+)\. `(design|contract):(\d+)`, (replace|insert)", rev)
# items: [pre, n, doc, line, verb, body, n, ...]
bad = 0; n_items = 0
for i in range(1, len(items), 5):
    n, doc, line, verb, body = int(items[i]), items[i+1], int(items[i+2]), items[i+3], items[i+4]
    blocks = re.findall(r"~~~\n(.*?)\n~~~", body, re.S)
    n_items += 1
    lines = D if doc == "design" else C
    if verb == "replace":
        now, must = blocks[0], blocks[1]
        text = lines[line - 1]
        c = text.count(now)
        if c != 1:
            bad += 1
            print(f"item {n} {doc}:{line}: Now occurs {c} times on the line; line starts: {text[:80]!r}")
            # find where it is
            where = [k+1 for k, l in enumerate(lines) if now in l]
            print("   found on lines:", where)
print("items", n_items, "problems", bad)
