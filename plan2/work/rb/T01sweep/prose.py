import re, sys
from pathlib import Path
# print prose lines (outside fences) with their numbers
for name in sys.argv[1:]:
    fence = None
    for n, line in enumerate(Path(name).read_text().split("\n"), 1):
        m = re.match(r"^(`{3,})", line)
        if fence is None:
            if m:
                fence = m.group(1)
                continue
            print(f"{Path(name).stem}:{n}: {line}")
        elif m and line.startswith(fence) and line.strip() == fence:
            fence = None
