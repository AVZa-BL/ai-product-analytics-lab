import re, sys
path = sys.argv[1]
text = open(path, encoding="utf-8").read()
for heading in ("## How the tests stand in for the model", "## What the tests guard", "## Decisions"):
    start = text.index("\n" + heading + "\n") + 1
    m = re.search(r"^## ", text[start + len(heading):], re.M)
    end = start + len(heading) + m.start() if m else len(text)
    text = text[:start] + text[end:]
text = text.rstrip("\n") + "\n"
open(path, "w", encoding="utf-8").write(text)
