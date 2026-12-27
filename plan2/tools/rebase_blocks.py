"""Move the quoted files of a plan section from the old base to the re-based tree, mechanically.

    python rebase_blocks.py OLD_PROJECT NEW_PROJECT SECTION.md [--write OUT.md]

OLD_PROJECT is the old sandbox's analyst-iv-diagnose/ (the end state of T17 on the heavy base), NEW_PROJECT the
reference tree (the end state of T17 on main). For every `<!-- file: analyst-iv-diagnose/REL -->` block of the
section the diff old(REL) -> new(REL) is applied to the quoted text with `patch`. Prints one line per block:

  same     the quoted text equals old(REL) and the result equals new(REL)
  moved    the quoted text is an earlier version of REL; the diff applied (the result is NOT checked against anything)
  fallback the diff did not apply; instead the leading `#` header lines were replaced by the new file's, the imports
           re-pointed (tools/repoint.py) and sorted; the result is NOT checked against anything
  rejected nothing worked (the block is left as quoted; a writer does it by hand)
  dropped  REL does not exist in the new tree (the block is to be removed by the writer)
  unchanged old(REL) == new(REL)
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPOINT = Path(__file__).resolve().with_name("repoint.py")

BLOCK = re.compile(
    r"(?P<head><!-- file: (?P<path>[^ ]+) -->\n)(?P<fence>`{3,})(?P<lang>[^\n]*)\n(?:(?P=fence)\n|(?P<body>.*?)\n(?P=fence)\n)",
    re.S,
)


def apply(old: Path, new: Path, text: str) -> tuple[str, bool]:
    diff = subprocess.run(["diff", "-u", str(old), str(new)], capture_output=True, text=True).stdout
    if not diff:
        return text, True
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / "f"
        target.write_text(text)
        res = subprocess.run(["patch", "-s", "-F3", "--no-backup-if-mismatch", "-r", "-", str(target)],
                             input=diff, text=True, capture_output=True)
        return target.read_text(), res.returncode == 0


def fallback(new_root: Path, project_rel: str, text: str, tmp: Path) -> str:
    """Header of the new file, imports re-pointed and sorted, in a scratch copy of the new project."""
    new = (new_root / project_rel).read_text().split("\n")
    head = []
    for line in new:
        if line.startswith("#"):
            head.append(line)
        else:
            break
    lines = text.split("\n")
    while lines and lines[0].startswith("#"):
        lines.pop(0)
    if head and head[0].startswith("# Origin:") or head and head[0].startswith("# Kept"):
        lines = head + lines
    target = tmp / project_rel
    target.write_text("\n".join(lines))
    subprocess.run([sys.executable, str(REPOINT), project_rel], cwd=tmp, check=True)
    return target.read_text()


def main(argv: list[str]) -> int:
    write = None
    if "--write" in argv:
        i = argv.index("--write")
        write = Path(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    old_root, new_root, section = Path(argv[0]), Path(argv[1]), Path(argv[2])
    text = section.read_text()
    scratch = tempfile.TemporaryDirectory()
    tmp = Path(scratch.name) / "project"
    shutil.copytree(new_root, tmp, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", ".ruff_cache"))
    out = []
    pos = 0
    for m in BLOCK.finditer(text):
        out.append(text[pos:m.start()])
        pos = m.end()
        rel = m.group("path")
        project_rel = rel.removeprefix("analyst-iv-diagnose/")
        body = (m.group("body") or "") + ("\n" if m.group("body") is not None else "")
        old, new = old_root / project_rel, new_root / project_rel
        keep = text[m.start():m.end()]
        if not rel.startswith("analyst-iv-diagnose/") or not old.is_file():
            print(f"skipped   {rel} (not a file of the old project)")
        elif not new.is_file():
            print(f"dropped   {rel}")
        elif old.read_text() == new.read_text():
            print(f"unchanged {rel}")
        else:
            result, ok = apply(old, new, body)
            kind = None
            if not ok:
                try:
                    result, ok, kind = fallback(new_root, project_rel, body, tmp), True, "fallback"
                except Exception:  # noqa: BLE001
                    ok = False
            if not ok:
                print(f"rejected  {rel}")
            else:
                if kind is None:
                    kind = "same" if body == old.read_text() else "moved"
                    if kind == "same" and result != new.read_text():
                        kind = "moved"
                print(f"{kind:9} {rel}")
                fence = m.group("fence")
                keep = f"{m.group('head')}{fence}{m.group('lang')}\n" + (result if result == "" else result) + f"{fence}\n" if result else f"{m.group('head')}{fence}{m.group('lang')}\n{fence}\n"
        out.append(keep)
    out.append(text[pos:])
    if write:
        write.write_text("".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
