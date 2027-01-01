#!/usr/bin/env python3
"""Repair the soft differences of replay j in sections/.

    python3 -I work/apply_rewrite_j.py P2            (dry run: prints what would change)
    python3 -I work/apply_rewrite_j.py P2 --apply    (writes; before-copies go to work/patches/L48/)

1. The 20 count blocks: the text of each changed section is taken from work/partial-j/rewritten.md (the plan with the
   recorded output of those blocks replaced by the replayed output). Every changed line is checked to be a pytest
   progress line or a summary line; anything else stops the script.
2. The 5 failing runs of Step 2 (the replay does not rewrite them): five exact one-line replacements in the section
   and, where it exists, in the saved failing run sections/Tnn.red.txt.
"""
import re
import shutil
import sys
from pathlib import Path

P2 = Path(sys.argv[1])
APPLY = "--apply" in sys.argv[2:]
PJ = P2 / "work" / "partial-j"
BEFORE = P2 / "work" / "patches" / "L48"
OUT_RE = re.compile(r"^(?:[.FEsx]+\s*(?:\[\s*\d+%\])?|\d+ passed(?:, \d+ deselected)? in 0\.XXs)$")

# (file, old line, new line): the normalised line in the section, the raw line (with the run time) in the saved run
RED = [
    ("T12.md", "src/analyst_iv_diagnose/computed_table.py:181: ValueError",
     "src/analyst_iv_diagnose/computed_table.py:179: ValueError"),
    ("T21.md", "5 failed, 2 passed, 41 deselected in 0.XXs", "5 failed, 2 passed, 48 deselected in 0.XXs"),
    ("T21.red-rules.txt", "5 failed, 2 passed, 41 deselected in 21.03s", "5 failed, 2 passed, 48 deselected in 21.03s"),
    ("T29.md", "51 failed, 7 passed, 495 deselected, 1 error in 0.XXs", "51 failed, 7 passed, 502 deselected, 1 error in 0.XXs"),
    ("T29.red.txt", "51 failed, 7 passed, 495 deselected, 1 error in 45.66s", "51 failed, 7 passed, 502 deselected, 1 error in 45.66s"),
    ("T34.md", "62 failed, 8 passed, 130 deselected in 0.XXs", "62 failed, 8 passed, 137 deselected in 0.XXs"),
    ("T34.red.txt", "62 failed, 8 passed, 130 deselected in 53.01s", "62 failed, 8 passed, 137 deselected in 53.01s"),
    ("T35.md", "57 failed, 38 passed, 129 deselected in 0.XXs", "57 failed, 38 passed, 136 deselected in 0.XXs"),
    ("T35.red.txt", "57 failed, 38 passed, 129 deselected in 66.26s", "57 failed, 38 passed, 136 deselected in 66.26s"),
]


def split(text):
    parts = re.split(r"(?m)^(?=## Task \S+)", text)
    assert parts[0] == "", "text before the first task"
    return {re.match(r"## Task (\S+)", p).group(1): p for p in parts if p.startswith("## Task")}


def changed_lines(a, b):
    import difflib
    al, bl = a.split("\n"), b.split("\n")
    out = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, al, bl, autojunk=False).get_opcodes():
        if tag != "equal":
            out.append((al[i1:i2], bl[j1:j2]))
    return out


def main():
    old = (PJ / "plan.md").read_text(encoding="utf-8")
    new = (PJ / "rewritten.md").read_text(encoding="utf-8")
    so, sn = split(old), split(new)
    assert list(so) == list(sn)
    plan = []  # (path, new text)
    for t in so:
        if so[t] == sn[t]:
            continue
        path = P2 / "sections" / f"{t}.md"
        cur = path.read_text(encoding="utf-8")
        assert so[t] == cur + "\n", f"{t}: plan.md slice is not the section file plus one newline"
        assert sn[t].endswith("\n")
        text = sn[t][:-1]
        n_changes = 0
        for olds, news in changed_lines(cur, text):
            for line in olds + news:
                assert OUT_RE.match(line), f"{t}: a changed line is not pytest output: {line!r}"
            n_changes += 1
            print(f"{t}: - {olds[-1]!r:80.80} -> + {news[-1]!r}")
        plan.append((path, cur, text))
    print(f"count blocks: {len(plan)} sections change")
    final = {p: [cur, text] for p, cur, text in plan}
    for name, old_l, new_l in RED:
        path = P2 / "sections" / name
        if path not in final:
            cur = path.read_text(encoding="utf-8")
            final[path] = [cur, cur]
        assert final[path][1].count(old_l) == 1, (name, final[path][1].count(old_l))
        final[path][1] = final[path][1].replace(old_l, new_l)
        print(f"{name}: {old_l[:66]!r} -> {new_l[-40:]!r}")
    print(f"files to write: {len(final)}: " + " ".join(sorted(p.name for p in final)))
    if not APPLY:
        print("dry run: nothing written")
        return
    BEFORE.mkdir(parents=True, exist_ok=True)
    for p, (cur, text) in final.items():
        assert cur != text
        shutil.copy(p, BEFORE / (p.name + ".before"))
        p.write_text(text, encoding="utf-8")
    print("written; before-copies in", BEFORE)


main()
