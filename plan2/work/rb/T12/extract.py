import re, sys
from pathlib import Path
sec = Path(sys.argv[1]).read_text().split("\n")
out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
i = 0
while i < len(sec):
    m = re.match(r"^<!-- file: (.+?) -->$", sec[i])
    if m:
        path = m.group(1)
        fence = sec[i+1]
        ticks = re.match(r"^(`+)", fence).group(1)
        j = i + 2
        body = []
        while sec[j] != ticks:
            body.append(sec[j]); j += 1
        dest = out / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text("\n".join(body) + "\n")
        print("extracted", path, len(body))
        i = j
    i += 1
