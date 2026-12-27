"""wf-build.js: the section heading carries the task's title exactly; the layer-0 note no longer asks for a root README patch.

Also fixes the heading of the already built T00 (template and section) so the assembler's stale check passes.
usage (from plan2/): python3 work/patches/patch_build_titles.py [--write]
"""
import shutil
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent.parent
WRITE = "--write" in sys.argv[1:]


def rep(text: str, old: str, new: str, where: str) -> str:
    n = text.count(old)
    assert n == 1, f"{where}: anchor found {n} times: {old[:80]!r}"
    return text.replace(old, new)


js_path = P2 / "wf-build.js"
js = js_path.read_text(encoding="utf-8")
js = rep(
    js,
    "Use exactly this structure:\n\n## Task ${t.id} — <title>",
    "The heading carries the title of the task list exactly as written there, character for character: ${JSON.stringify(t.title)}. The assembler stops on any other title, and your structured result's title field is the same string.\nUse exactly this structure:\n\n## Task ${t.id} — ${t.title}",
    "heading",
)
js = rep(
    js,
    'the heading is "## Manual task ${t.id} - <title>" (a hyphen)',
    'the heading is "## Manual task ${t.id} - ${t.title}" (a hyphen; the title exactly as the task list writes it)',
    "manual heading",
)
js = rep(
    js,
    "the CI patch (job analyst-iv-diagnose-quality-gate) and the root README patch exactly as the conventions note and the skeleton it tested say.",
    "and the CI patch (job analyst-iv-diagnose-quality-gate) exactly as the conventions note and the skeleton it tested say. The root README is patched by T37, not here: touch no README.",
    "layer-0 readme",
)
js = rep(
    js,
    "the project's .gitignore, the package, the guard conftest.py, and the CI patch",
    "the project's .gitignore, the package, the guard conftest.py and the CI patch",
    "layer-0 grammar",
) if "the guard conftest.py, and the CI patch" in js else js

title = "Scaffold: package, CI job, independence guard"
old_heading = "## Task T00 — Scaffold, CI job and boundary guards"
new_heading = f"## Task T00 — {title}"
files = {}
for name in ("T00.tpl.md", "T00.md"):
    p = P2 / "sections" / name
    t = p.read_text(encoding="utf-8")
    assert t.startswith(old_heading + "\n"), (name, t[:80])
    files[p] = new_heading + t[len(old_heading):]

if WRITE:
    shutil.copy(js_path, P2 / "work" / "patches" / "wf-build.js.before-titles")
    js_path.write_text(js, encoding="utf-8")
    for p, t in files.items():
        p.write_text(t, encoding="utf-8")
    print("written")
else:
    print("dry run ok")
