import re, sys
from pathlib import Path
sec = Path(sys.argv[1]).read_text().split("\n")
ref = Path(sys.argv[2])
i = 0
while i < len(sec):
    m = re.match(r"^<!-- file: analyst-iv-diagnose/(.+?) -->$", sec[i])
    if m:
        path = m.group(1)
        fence = sec[i+1]
        f = re.match(r"^(`+)", fence).group(1)
        j = i + 2
        body = []
        while sec[j] != f:
            body.append(sec[j]); j += 1
        text = "\n".join(body) + "\n"
        rp = ref / path
        status = "MISSING-in-ref"
        if rp.exists():
            status = "same" if rp.read_text() == text else "DIFF"
        print(path, status, "fence=%d" % len(f))
        i = j
    i += 1
