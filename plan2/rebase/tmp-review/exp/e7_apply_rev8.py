import re, pathlib
P = pathlib.Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
rev = (P / "rebase/REV8.md").read_text()
src = {"design": (P / "base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-design.md").read_text().split("\n"),
       "contract": (P / "base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md").read_text().split("\n")}
items = re.split(r"\n\*\*(\d+)\. `(design|contract):(\d+)`, (replace|insert)", rev)
inserts = []
for i in range(1, len(items), 5):
    n, doc, line, verb, body = int(items[i]), items[i+1], int(items[i+2]), items[i+3], items[i+4]
    blocks = re.findall(r"~~~\n(.*?)\n~~~", body, re.S)
    if verb == "replace":
        src[doc][line-1] = src[doc][line-1].replace(blocks[0], blocks[1])
    else:
        inserts.append((doc, line, blocks[0]))
for doc, line, text in sorted(inserts, key=lambda t: -t[1]):
    src[doc].insert(line, text)
out = pathlib.Path(".")
for doc in src:
    (out / f"{doc}.rev8.md").write_text("\n".join(src[doc]))
