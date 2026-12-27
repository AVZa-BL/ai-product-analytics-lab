"""Late-import notes for the writers (slice 2 build).

CONTRACT.md 10.2 lists sixteen imports of the stubs that a creator cannot write at creation, because
the imported module is created by a later task. The task texts do not say so; this script turns each
row of the table into one sentence for the creator of the importer and one for the adder, and appends
them to the writer_notes of those tasks in final.json.

usage: python3 late_notes.py [--write]        (without --write: print only)

Idempotent: a task whose writer_notes already hold the marker is left alone.
"""

import ast
import json
import re
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent
FINAL = P2 / "final.json"
CONTRACT = P2 / "contract" / "CONTRACT.md"
MARK = "Late imports (CONTRACT.md 10.2 and 10.3):"
STUBS = P2 / "contract" / "src" / "analyst_iv_diagnose"

ROW = re.compile(
    r"^\| `([^`]+)` \((T\d+)\) \| `([^`]+)` \((T\d+)\) \| (T\d+) \| (.+?) \| (.+?) \|$"
)


def items(cell: str) -> list[str]:
    cell = cell.strip()
    if cell == "none":
        return []
    found = re.findall(r"`([^`]+)`", cell)
    assert found, f"cell without items: {cell!r}"
    return found


def rows() -> list[dict]:
    text = CONTRACT.read_text(encoding="utf-8")
    start = text.index("### 10.2 Late imports")
    end = text.index("### 10.3 What a creator writes")
    out = []
    for line in text[start:end].splitlines():
        m = ROW.match(line)
        if m:
            out.append(
                {
                    "importer": m.group(1),
                    "creator": m.group(2),
                    "imports": m.group(3),
                    "imports_task": m.group(4),
                    "adder": m.group(5),
                    "loose": items(m.group(6)),
                    "left_out": items(m.group(7)),
                }
            )
    return out


def names(xs: list[str]) -> str:
    return ", ".join(f"`{x}`" for x in xs)


def stub_import(importer: str, imported: str) -> str:
    """The exact import statement of the stub of `importer` that imports module `imported`."""
    path = STUBS / f"{importer}.py"
    source = path.read_text(encoding="utf-8")
    want = "analyst_iv_diagnose." + imported.replace("/", ".")
    found = [
        ast.get_source_segment(source, node)
        for node in ast.walk(ast.parse(source))
        if isinstance(node, ast.ImportFrom) and node.module == want
    ]
    assert len(found) == 1, f"{importer}: expected one import of {want}, found {len(found)}"
    text = found[0]
    assert text is not None
    return " ".join(text.split()).replace("( ", "(").replace(" )", ")").replace(",)", ")")


def loose_item(item: str) -> str:
    m = re.fullmatch(r"(\w+)\((\w+)\)", item)
    if m:
        return f"the parameter `{m.group(2)}` of `{m.group(1)}`"
    m = re.fullmatch(r"(\w+) \(result\)", item)
    if m:
        return f"the result type of `{m.group(1)}`"
    assert re.fullmatch(r"\w+\.\w+", item), f"unexpected item {item!r}"
    return f"the field `{item}`"


def left_item(item: str) -> str:
    m = re.fullmatch(r"(\w+)(?:\(.*\)| \(result\))", item)
    assert m, f"unexpected item {item!r}"
    return f"`{m.group(1)}`"


def loose_list(xs: list[str]) -> str:
    fields = [x for x in xs if re.fullmatch(r"\w+\.\w+", x)]
    others = [loose_item(x) for x in xs if x not in fields]
    parts = []
    if fields:
        label = "the field" if len(fields) == 1 else "the fields"
        parts.append(f"{label} {names(fields)}")
    parts.extend(others)
    return " and ".join(parts)


def left_list(xs: list[str]) -> str:
    label = "the function" if len(xs) == 1 else "the functions"
    return f"{label} {', '.join(left_item(x) for x in xs)}"


def it_them(xs: list[str]) -> str:
    return "it" if len(xs) == 1 else "them"


def its_their(xs: list[str]) -> str:
    return "its" if len(xs) == 1 else "their"


def notes(table: list[dict]) -> dict[str, list[str]]:
    per_task: dict[str, list[str]] = {}
    for r in table:
        mod = f"{r['importer']}.py"
        line = stub_import(r["importer"], r["imports"])
        creator = (
            f"`{mod}` does not yet import `{r['imports']}.py`: that module is created by "
            f"{r['imports_task']}, after this task, and {r['adder']} adds the stub's line "
            f"`{line}`."
        )
        if r["loose"]:
            creator += (
                f" Write {loose_list(r['loose'])} at the stub's position and with the "
                "stub's default, with the loosest annotation that lets the body type-check "
                "(10.3 item 3)."
            )
        if r["left_out"]:
            creator += (
                f" Leave out {left_list(r['left_out'])} until "
                f"{r['adder']}: nothing before it passes, reads or constructs {it_them(r['left_out'])}."
            )
        adder = f"In `{mod}` (created by {r['creator']}) add the stub's line `{line}`."
        if r["loose"]:
            adder += (
                f" Put the stub's type in place of the loose annotation of "
                f"{loose_list(r['loose'])}, delete the local Protocol the creator wrote "
                "for it (if any) and change nothing else about the name."
            )
        if r["left_out"]:
            adder += (
                f" Write {left_list(r['left_out'])} at {its_their(r['left_out'])} stub "
                "position, with the stub's signature and defaults."
            )
        per_task.setdefault(r["creator"], []).append(creator)
        per_task.setdefault(r["adder"], []).append(adder)
    return per_task


def main() -> None:
    write = "--write" in sys.argv[1:]
    table = rows()
    assert len(table) == 16, f"expected 16 rows in 10.2, found {len(table)}"
    per_task = notes(table)
    raw = FINAL.read_text(encoding="utf-8")
    data = json.loads(raw)
    # the file is json.dumps(indent=1, ensure_ascii=False) without a final newline: keep that form
    assert json.dumps(data, indent=1, ensure_ascii=False) == raw, "final.json is not in the expected form"
    by_id = {t["id"]: t for t in data["tasks"]}
    changed = []
    for tid in sorted(per_task):
        assert tid in by_id, f"{tid} is not a task of final.json"
        t = by_id[tid]
        block = (
            f"\n\n{MARK} read those two sections first. "
            + " ".join(f"({i}) {s}" for i, s in enumerate(per_task[tid], 1))
        )
        print(f"=== {tid} {t['title']}{block}\n")
        if write and MARK not in t["writer_notes"]:
            t["writer_notes"] = t["writer_notes"].rstrip() + block
            changed.append(tid)
    print(f"{len(table)} rows, {len(per_task)} tasks: {', '.join(sorted(per_task))}")
    if write:
        FINAL.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"written; changed {len(changed)} tasks: {', '.join(changed)}")


if __name__ == "__main__":
    main()
