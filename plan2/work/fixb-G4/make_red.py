"""A private copy of the project as it stood before T30's sources, with the tests and data as they are now.

The sources that T30 quotes (and the two this fix moves into T30) are the last block that an earlier
section quotes of each; files that a later task creates are left out."""
import re
import shutil
import sys
from pathlib import Path

P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
SB = P / "sandbox2/analyst-iv-diagnose"
dest = P / "work/fixb-G4/red"
BLOCK = re.compile(r"<!-- (?P<kind>file|patch|copy): (?P<path>[^ ]+?)(?: from (?P<src>[^ ]+?))? -->\n(?P<fence>`{3,})[^\n]*\n(?:(?P=fence)\n|(?P<body>.*?)\n(?P=fence)\n)", re.S)
LAST = int(sys.argv[1]) if len(sys.argv) > 1 else 29   # the last section whose quote counts


def last_quote(path: str) -> str:
    found = None
    for number in range(0, LAST + 1):
        section = P / "sections" / f"T{number:02d}.md"
        if not section.exists():
            continue
        for match in BLOCK.finditer(section.read_text()):
            if match["kind"] == "file" and match["path"] == path:
                found = (match["body"] or "") + "\n"
    assert found is not None, path
    return found


if dest.exists():
    shutil.rmtree(dest)
dest.mkdir()
for part in ("src", "tests"):
    shutil.copytree(SB / part, dest / part, ignore=shutil.ignore_patterns("__pycache__", "*.egg-info"))
shutil.copy(SB / "pyproject.toml", dest / "pyproject.toml")
S = "analyst-iv-diagnose/src/analyst_iv_diagnose/"
for name in ("verify_binding.py", "verify_claims.py", "verify_figures.py", "verify_reasons.py", "verify_gates.py"):
    (dest / "src/analyst_iv_diagnose" / name).write_text(last_quote(S + name))
# files that a task after T30 creates
for gone in ("tests/data/forms/retention_refused.json", "tests/data/rules/lifecycle.json", "tests/test_lifecycle.py",
             "tests/test_lifecycle_pipeline.py", "tests/test_players.py"):
    (dest / gone).unlink(missing_ok=True)
print("red copy built:", dest)
