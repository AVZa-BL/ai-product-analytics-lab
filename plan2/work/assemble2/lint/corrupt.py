"""Write the corrupted variants of doc-fixed.md: corrupt.py OUTDIR"""
import re
import sys
from pathlib import Path

src = Path("doc-fixed.md").read_text()
out = Path(sys.argv[1]); out.mkdir(exist_ok=True)


def put(name, text):
    assert text != src, name
    (out / f"{name}.md").write_text(text)


# 1 a missing heading: the closing heading "What is not verified"
i = src.rindex("\n## What is not verified\n")
put("c1-missing-heading", src[:i] + "\nWhat is not verified\n" + src[i + len("\n## What is not verified\n"):])
# 1b a missing task heading (T20)
put("c1b-missing-task", re.sub(r"^## Task T20 — .*\n", "", src, count=1, flags=re.M))
# 2 a duplicated task: the whole section of T12 stands twice, in place
m = re.search(r"^## Task T12 — .*?(?=^## )", src, re.M | re.S)
put("c2-duplicated-task", src.replace(m.group(0), m.group(0) + "\n" + m.group(0), 1))
# 3 a broken anchor: the index link of T15 loses a letter
put("c3-broken-anchor", re.sub(r"\(#task-t15--", "(#task-t15-", src, count=1))
# 4 a broken relative link
put("c4-broken-relative-link", src.replace("../design/2026-12-02-analyst-iv-diagnose-design.md",
                                           "../design/2026-12-02-analyst-iv-diagnose-desgin.md", 1))
# 5 a TODO in the prose of a front part
put("c5-todo", src.replace("Stub architecture.", "x").replace("## Architecture\n\nStub.", "## Architecture\n\nTODO: describe the layers.", 1))
# more: an anchor into a slug that two headings share, a leftover template mark, a first person sentence,
# a stray H2 inside a task section, a step heading out of order, an embed marker left over
put("d1-ambiguous-anchor", src.replace("[glossary](#glossary-and-labels)", "[a step](#step-5-evidence-a-record-not-a-step)", 1))
put("d2-template-mark", src.replace("Stub glossary.", "Stub glossary of {{term_count}} terms.", 1))
put("d3-first-person", src.replace("Stub.", "I think this is fine.", 1))
put("d4-stray-h2", re.sub(r"(^## Task T05 — .*\n)", r"\1\n## A stray heading\n", src, count=1, flags=re.M))
put("d5-step-order", src.replace("### Step 2 — ", "### Step 9 — ", 1))
put("d6-embed-marker", src.replace("Stub evidence.", "@@INCLUDE /x/y.txt@@", 1))
put("d7-stale-term", src.replace("Stub owner decisions.", "Stub owner decisions about usage_tokens.", 1))
put("d8-section-prose-machine", re.sub(r"(^## Task T05 — .*\n)", r"\1\nThe sandbox holds a copy and I ran it twice.\n", src, count=1, flags=re.M))
put("d9-file-link-with-bad-fragment", src.replace("2026-12-03-analyst-iv-diagnose-plan.md#goal", "2026-12-03-analyst-iv-diagnose-plan.md#no-such-heading", 1))
put("d10-link-leaves-repo", src.replace("../design/2026-12-02-analyst-iv-diagnose-design.md", "../../../../etc/passwd", 1))
