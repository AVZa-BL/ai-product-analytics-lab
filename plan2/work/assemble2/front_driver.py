"""Test driver of the front parts: builds each part with a fake owner_questions.json, checks it, assembles a throwaway
document (title + front parts + task sections) in work/assemble2/front_doc.md and lists the unresolved links.
usage: python3 front_driver.py [--questions open|none]"""
import json, os, re, sys
from pathlib import Path

P2 = Path(os.environ["P2"])
os.environ.update(PLAN_P2=str(P2), PLAN_PROJECT="analyst-iv-diagnose", PLAN_SANDBOX=str(P2 / "sandbox2"),
                  PLAN_BASELINE=str(P2 / "baseline3"), PYTHONDONTWRITEBYTECODE="1",
                  PLAN_CONTRACT=str(P2 / "base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md"),
                  PLAN_WORK=str(P2 / "work"))
sys.dont_write_bytecode = True
sys.path.insert(0, str(P2 / "assembly"))
import common
import parts_front

mode = sys.argv[2] if len(sys.argv) > 2 and sys.argv[1] == "--questions" else "open"
W = P2 / "work/assemble2"
ids = [t["id"] for t in json.loads(common.FINAL_JSON.read_text())["tasks"]]
fake = []
if mode == "open":
    fake = [
        {"id": "Q1", "heading": "Q1. Which count of example sentences is the contract's own?", "summary": "164 or 165",
         "status": "open", "answer": None, "recommended": "164, from the tables",
         "options": [{"label": "164", "effect": "the tables"}, {"label": "165", "effect": "the text"}],
         "affects": ["T36"], "source": "fake"},
        {"id": "Q2", "heading": "Q2. Does the design stay?", "summary": "design and contract stay until the live run",
         "status": "default", "answer": "yes", "recommended": "", "options": [], "affects": [], "source": "fake"},
        {"id": "Q3", "heading": "Q3. The twelve decisions", "summary": "twelve", "status": "answered",
         "answer": "as in design 2", "recommended": "", "options": [], "affects": [], "source": "fake"},
    ]
else:
    fake = [{"id": "Q1", "heading": "Q1. Done?", "summary": "s", "status": "answered", "answer": "yes",
             "recommended": "", "options": [], "affects": [], "source": "fake"}]
(W / "fake_questions.json").write_text(json.dumps(fake, indent=2))
common.OWNER_QUESTIONS = W / "fake_questions.json"

ctx = common.make_ctx()
out = {}
problems = []
for stem, fn in parts_front.PARTS.items():
    ctx.current = stem
    try:
        text = fn(ctx)
    except Exception as exc:  # noqa
        import traceback
        problems.append(f"{stem}: {type(exc).__name__}: {exc}")
        traceback.print_exc()
        continue
    out[stem] = text
    for p in common.part_problems(stem, text):
        problems.append(f"{stem}: {p}")
used = set(ctx.templates_used)
tpls = {p.stem for p in common.TEMPLATES.glob("front-*.md")}
print("front templates unused:", sorted(tpls - used))

title = (P2 / "assembly/parts/00-title.md").read_text()
order = ["10-goal", "12-for-the-owner", "14-architecture-stack", "20-environment", "22-executor", "24-glossary", "30-index", "40-how-to-review"]
doc = [title.rstrip("\n")] + [out[s].rstrip("\n") for s in order if s in out]
for t in ids:
    f = P2 / "sections" / f"{t}.md"
    if f.exists():
        doc.append(f.read_text().rstrip("\n"))
text = "\n\n".join(doc) + "\n"
(W / "front_doc.md").write_text(text)
for stem, t in out.items():
    (W / f"front_{stem}.md").write_text(t)

# the closing headings are not here: links to them are expected to be unresolved
closing = {common.slug(h) for h in (parts_front.EVIDENCE, parts_front.DECISIONS, parts_front.REFINEMENTS,
                                    parts_front.NOT_VERIFIED, parts_front.OWNER_QUESTIONS)}
anchors = {a for _, _, a in common.heading_anchors(text)}
unresolved = {}
for stem, t in out.items():
    for n, line in common._outside_fences(t):
        for m in re.finditer(r"\]\(#([^)\s]+)\)", line):
            if m.group(1) not in anchors:
                unresolved.setdefault(m.group(1), []).append(stem)
ok = {k: v for k, v in unresolved.items() if k in closing or k.startswith("q")}
bad = {k: v for k, v in unresolved.items() if k not in closing and not k.startswith("q")}
print("unresolved links to the closing headings (expected):", sorted(ok))
print("unresolved links (NOT expected):", bad)
box = re.search(r"^## For the owner\n(.*?)(?=^## )", out["12-for-the-owner"] + "\n## x", re.S | re.M)
words = len(re.findall(r"\S+", box.group(1))) if box else 0
print("owner box words:", words)
print("part lines:", {s: t.count("\n") for s, t in out.items()})
print("PROBLEMS:" if problems else "no problems")
for p in problems:
    print("  ", p)
(P2 / "work/assemble2/front_numbers.json").write_text(json.dumps(ctx.registry.entries, indent=1, default=str))
