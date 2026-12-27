"""Add the history phrases of the Step 5 evidence text to the PROCESS rule of tools/check_sections.py (backup first, idempotent).

Run after work/step5 has rewritten the evidence texts: it prints the hits of the new rule over the sections given on the command line
(default: sections/T00.md .. T13.md) before it writes, so that a phrase that hits something else than a story of the list can be seen.
usage: patch_check_sections_history.py [--apply] [SECTION.md ...]
"""
import re
import shutil
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent
TARGET = P2 / "tools" / "check_sections.py"
BACKUP = P2 / "work" / "patches" / "check_sections.py.before-step5-phrases"
OLD_TAIL = '''    r"|\\bthe files as they (?:stood|were) before\\b|\\bhad been named\\b|\\bput back as they had been\\b",
    re.I,
)'''
NEW_TAIL = '''    r"|\\bthe files as they (?:stood|were) before\\b|\\bhad been named\\b|\\bput back as they had been\\b"
    r"|\\bthe first run of the list\\b|\\bon the first run\\b|\\b(?:changes?|list) of the first run\\b|\\bat first\\b"
    r"|\\bafter the list (?:was|above)\\b|\\bonce the list was\\b|\\bthe list was whole\\b|\\bthe list showed\\b"
    r"|\\b(?:before|after) the cuts\\b|\\b(?:was|were) tuned\\b|\\btuned until\\b|\\bwere counted again\\b|\\bin two passes\\b"
    r"|\\b(?:more|further|other) changes were (?:made|added)\\b|\\b(?:\\w+ )?changes were added\\b|\\b(?:was|were) then (?:cut|added|undone|tried|run)\\b"
    r"|\\bwas run again\\b|\\bwere run again\\b|\\bhad been tried\\b|\\bwere made after\\b|\\bfirst version of the tests\\b|\\bthe first \\d+ changes\\b"
    r"|\\bthe machine that built\\b|\\bbuilt the plan\\b",
    re.I,
)'''


def main() -> int:
    args = sys.argv[1:]
    apply = "--apply" in args
    names = [a for a in args if not a.startswith("--")] or [str(P2 / "sections" / f"T{n:02d}.md") for n in range(14)]
    source = TARGET.read_text(encoding="utf-8")
    if "the first run of the list" in source:
        print("already patched")
        return 0
    if source.count(OLD_TAIL) != 1:
        print("the tail of the PROCESS rule is not as expected; nothing done")
        return 2
    new_source = source.replace(OLD_TAIL, NEW_TAIL)
    namespace: dict = {}
    # compile the new rule alone to count hits over the sections (prose lines only, as check_sections does)
    m = re.search(r"PROCESS = re\.compile\((.*?)\n\)\n", new_source, re.S)
    rule = eval("re.compile(" + m.group(1) + "\n)", {"re": re})
    hits = 0
    for name in names:
        fence = None
        for n, line in enumerate(Path(name).read_text(encoding="utf-8").split("\n"), 1):
            f = re.match(r"^(`{3,})", line)
            if fence is None:
                if f:
                    fence = f.group(1)
                    continue
            elif line.strip() == fence:
                fence = None
                continue
            else:
                continue
            for hit in rule.finditer(line):
                hits += 1
                print(f"  {Path(name).name}:{n}: {hit.group(0)!r}")
    print(f"hits of the whole new rule over {len(names)} sections: {hits}")
    if not apply:
        print("dry run (use --apply)")
        return 0
    BACKUP.parent.mkdir(parents=True, exist_ok=True)
    if not BACKUP.exists():
        shutil.copyfile(TARGET, BACKUP)
    TARGET.write_text(new_source, encoding="utf-8")
    print("patched; backup", BACKUP)
    return 0


if __name__ == "__main__":
    sys.exit(main())
