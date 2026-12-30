"""Replace the fenced body of the quoted block of each file in a section by the sandbox file's exact text.
usage: python3 -I patch_blocks.py SECTION.md REL [REL ...]   (REL under analyst-iv-diagnose/)"""
import re
import sys
from pathlib import Path

SB = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
section = Path(sys.argv[1])
text = section.read_text(encoding="utf-8")
for rel in sys.argv[2:]:
    head = f"<!-- file: analyst-iv-diagnose/{rel} -->\n"
    assert text.count(head) == 1, (rel, text.count(head))
    start = text.index(head) + len(head)
    m = re.match(r"(`{3,})([^`\n]*)\n", text[start:])
    assert m, rel
    ticks, lang = m.group(1), m.group(2)
    body_start = start + m.end()
    close = "\n" + ticks + "\n"
    end = text.index(close, body_start)
    new = (SB / rel).read_text(encoding="utf-8")
    assert new.endswith("\n") and not new.endswith("\n\n"), rel
    longest = max([len(x) for x in re.findall(r"`+", new)] + [2])
    assert longest + 1 == len(ticks), (rel, "fence length would change", longest + 1, len(ticks))
    text = text[:body_start] + new.rstrip("\n") + text[end:]
    print("patched", section.name, rel)
section.write_text(text, encoding="utf-8")
