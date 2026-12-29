"""Re-point the imports of slice 1's plan-tree modules that slice 2 now owns, then sort the imports.

    python repoint.py [--siblings] FILE...     rewrites each file in place; run it inside analyst-iv-diagnose/

Without --siblings: the eight modules of RULES (a2) (errors, ledger, problems, repair, fence, vocab,
readers.text, readers.docx). With --siblings: also every other module that exists in
src/analyst_iv_diagnose/ at this moment (draft, figures, gates, parameters, verify_*, ...), in both
forms `from analyst_iv.<m> import ...` and `from analyst_iv import <m>[, <n>]` (the second form is rewritten
only when every name is such a module). `proposers` and `__version__` are never touched.
What is left for `analyst_iv` is refused by check_imports.py.
"""
import re
import subprocess
import sys
from pathlib import Path

OWNED = ["errors", "ledger", "problems", "repair", "fence", "vocab", "readers.text", "readers.docx"]
NEVER = {"proposers", "__version__"}


def siblings() -> list[str]:
    names = []
    base = Path("src/analyst_iv_diagnose")
    for path in sorted(base.rglob("*.py")):
        rel = path.relative_to(base).with_suffix("")
        parts = rel.parts
        if parts[-1] in ("__init__", "__main__"):
            continue
        names.append(".".join(parts))
    return names


def main(argv: list[str]) -> int:
    use_siblings = "--siblings" in argv
    files = [a for a in argv if a != "--siblings"]
    modules = sorted(set(OWNED) | (set(siblings()) if use_siblings else set()) - NEVER, key=len, reverse=True)
    top = {m.split(".")[0] for m in modules}
    alt = "|".join(re.escape(m) for m in modules)
    dotted = re.compile(rf"^(\s*)from analyst_iv\.({alt}) import", re.M)
    plain = re.compile(r"^(\s*)from analyst_iv import ([A-Za-z_][\w, ]*)$", re.M)

    def plain_sub(m: re.Match) -> str:
        names = [n.strip() for n in m.group(2).split(",") if n.strip()]
        if use_siblings and names and all(n in top for n in names):
            return f"{m.group(1)}from analyst_iv_diagnose import {', '.join(names)}"
        return m.group(0)

    for name in files:
        path = Path(name)
        text = dotted.sub(r"\1from analyst_iv_diagnose.\2 import", path.read_text())
        text = plain.sub(plain_sub, text)
        path.write_text(text)
        subprocess.run([sys.executable, "-m", "ruff", "check", "--select", "I", "--fix", "--quiet", name], check=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
