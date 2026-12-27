"""Re-point the imports of slice 1 modules that slice 2 now owns, then sort the imports.

    python repoint.py FILE...      rewrites each file in place; run it inside analyst-iv-diagnose/
"""
import re
import subprocess
import sys
from pathlib import Path

OWNED = r"errors|ledger|problems|repair|fence|vocab|readers\.text|readers\.docx"
PATTERN = re.compile(rf"^(\s*)from analyst_iv\.({OWNED}) import", re.M)

for name in sys.argv[1:]:
    path = Path(name)
    path.write_text(PATTERN.sub(r"\1from analyst_iv_diagnose.\2 import", path.read_text()))
    subprocess.run([sys.executable, "-m", "ruff", "check", "--select", "I", "--fix", "--quiet", name], check=True)
