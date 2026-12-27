#!/usr/bin/env python3
"""Mechanical consistency check of the agreed task list (final.json) before any task is built.

    python3 check_final.py FINAL.json [--contract]

Errors (exit status 1) are things a build cannot survive: a task that needs a file a later task creates,
two tasks of one layer that touch the same file, a file created twice, a cut line that cuts through a
layer, steps 5 to 8 that overlap. Warnings are sizes outside the design's own range. With --contract the
stub package named by contract_dir must hold a module for every source file under src/.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent
BASE = P2 / "base2"  # the repository the plan starts from: main plus the design and contract (git repo)
PROJECT = "analyst-iv-diagnose/"
SRC = PROJECT + "src/analyst_iv_diagnose/"

errors: list[str] = []
warnings: list[str] = []


def err(message: str) -> None:
    errors.append(message)


def warn(message: str) -> None:
    warnings.append(message)


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    with_contract = "--contract" in sys.argv
    if len(args) != 1:
        print(__doc__)
        return 2
    data = json.loads(Path(args[0]).read_text(encoding="utf-8"))
    tasks = data["tasks"]
    ids = [t["id"] for t in tasks]
    by_id = {t["id"]: t for t in tasks}

    # 1. ids and the scaffold
    if len(set(ids)) != len(ids):
        err(f"duplicate task ids: {sorted({i for i in ids if ids.count(i) > 1})}")
    for t in tasks:
        if not re.fullmatch(r"T\d\d", t["id"]):
            err(f"{t['id']}: the id must look like T07")
        if not t["contract_refs"]:
            err(f"{t['id']}: no contract_refs")
        for path in t["source_files"] + t["test_files"]:
            if not path.startswith(PROJECT):
                err(f"{t['id']}: {path} is outside {PROJECT}")
    if "T00" not in by_id:
        err("no T00")
    else:
        t0 = by_id["T00"]
        if t0["layer"] != 0 or t0["step"] != 1 or t0["depends_on"]:
            err("T00 must be layer 0, step 1, with no dependencies")
    layer0 = [t["id"] for t in tasks if t["layer"] == 0]
    if layer0 != ["T00"]:
        err(f"layer 0 must be T00 alone, found {layer0}")
    layers = sorted({t["layer"] for t in tasks})
    if layers != list(range(len(layers))):
        err(f"layers must be 0, 1, 2, ... without gaps, found {layers}")

    # 2. dependencies point strictly down; the closure is needed below
    for t in tasks:
        for d in t["depends_on"]:
            if d not in by_id:
                err(f"{t['id']}: depends on unknown task {d}")
            elif by_id[d]["layer"] >= t["layer"]:
                err(f"{t['id']} (layer {t['layer']}) depends on {d} (layer {by_id[d]['layer']}): a dependency must be in a lower layer")

    closure: dict[str, set[str]] = {}

    def reach(tid: str, seen: tuple[str, ...] = ()) -> set[str]:
        if tid in closure:
            return closure[tid]
        if tid in seen:
            err(f"dependency cycle through {tid}")
            return set()
        out: set[str] = set()
        for d in by_id[tid]["depends_on"]:
            if d in by_id:
                out.add(d)
                out |= reach(d, seen + (tid,))
        closure[tid] = out
        return out

    for tid in by_id:
        reach(tid)

    # 3. who creates what
    creator: dict[str, str] = {}
    for t in tasks:
        created = set(t["source_files"]) | set(t["test_files"]) | {c["dest"] for c in t["copies"]}
        if t["copies"]:
            err(f"{t['id']}: copies must be empty after the re-base (RULES c): every derived file is a whole file block")
        for path in created:
            if path in creator:
                err(f"{path} is created by both {creator[path]} and {t['id']}")
            creator[path] = t["id"]
        for c in t["copies"]:
            if not c["src"].startswith("analyst-iv/"):
                err(f"{t['id']}: copy source {c['src']} is not under analyst-iv/")
            elif not (P2 / "sandbox" / c["src"]).exists():
                err(f"{t['id']}: copy source {c['src']} does not exist in slice 1")
            if not c["dest"].startswith(PROJECT):
                err(f"{t['id']}: copy destination {c['dest']} is not under {PROJECT}")
            if c["dest"] not in t["source_files"] + t["test_files"]:
                warn(f"{t['id']}: copy destination {c['dest']} is not in source_files or test_files (the commit's git add must list it)")

    # 4. edits of existing files
    outside_editors: dict[str, list[str]] = {}
    for t in tasks:
        for path in t["modifies_existing"]:
            if path.startswith(PROJECT) and path in creator:
                maker = creator[path]
                if maker == t["id"]:
                    err(f"{t['id']}: {path} is listed as created and as modified by the same task")
                elif by_id[maker]["layer"] >= t["layer"]:
                    err(f"{t['id']} edits {path} that {maker} creates in layer {by_id[maker]['layer']} (not lower than {t['layer']})")
                elif maker not in closure[t["id"]]:
                    err(f"{t['id']} edits {path} created by {maker}, which is not among its dependencies (add it to depends_on)")
            elif path.startswith(PROJECT):
                # the project's docs/ exist in the base repository already
                if not (BASE / ".git").exists() or not _in_base(path):
                    err(f"{t['id']} edits {path}, which no task creates and the base repository does not hold")
            else:
                if not _in_base(path):
                    err(f"{t['id']} edits {path}, which the base repository does not hold")
                outside_editors.setdefault(path, []).append(t["id"])
    for path, editors in outside_editors.items():
        if len(editors) > 1:
            err(f"{path} (outside the project) is patched by several tasks {editors}; one path is patched by one task only")

    # 5. tasks of one layer touch disjoint files
    for layer in layers:
        group = [t for t in tasks if t["layer"] == layer]
        touched: dict[str, str] = {}
        for t in group:
            files = set(t["source_files"]) | set(t["test_files"]) | {c["dest"] for c in t["copies"]} | set(t["modifies_existing"])
            for path in files:
                if path in touched and touched[path] != t["id"]:
                    err(f"layer {layer}: {path} is touched by both {touched[path]} and {t['id']}")
                touched[path] = t["id"]

    # 6. the cut line and the one-after-another steps
    for t in tasks:
        if (t["step"] <= 4) != (t["cut"] == "before"):
            err(f"{t['id']}: step {t['step']} but cut {t['cut']!r} (steps 1 to 4 are before the cut line, 5 to 8 after)")
        if not 1 <= t["step"] <= 8:
            err(f"{t['id']}: step {t['step']} is outside 1 to 8")
    before = [t["layer"] for t in tasks if t["cut"] == "before"]
    after = [t["layer"] for t in tasks if t["cut"] == "after"]
    if before and after and min(after) <= max(before):
        err(f"the cut line cuts through a layer: tasks after the cut start in layer {min(after)}, tasks before it reach layer {max(before)}")
    late = sorted({t["step"] for t in tasks if t["step"] >= 5})
    for a, b in zip(late, late[1:]):
        la = max(t["layer"] for t in tasks if t["step"] == a)
        lb = min(t["layer"] for t in tasks if t["step"] == b)
        if la >= lb:
            err(f"step {a} reaches layer {la} but step {b} starts in layer {lb}: steps 5 to 8 are built one after another")

    # 7. contract package
    if with_contract:
        cdir = Path(data.get("contract_dir", ""))
        pkg = cdir / "src" / "analyst_iv_diagnose"
        if not pkg.is_dir():
            err(f"contract_dir {cdir} holds no src/analyst_iv_diagnose")
        else:
            for t in tasks:
                for path in t["source_files"]:
                    if path.startswith(SRC) and path.endswith(".py"):
                        rel = path[len(SRC):]
                        if not (pkg / rel).exists():
                            err(f"{t['id']}: {path} has no stub module in the contract package")

    # 8. sizes (warnings: the design's own ranges)
    total_src = sum(t["est_source_lines"] for t in tasks)
    total_test = sum(t["est_test_lines"] for t in tasks)
    if not 10700 <= total_src <= 11800:
        (err if not 9900 <= total_src <= 12600 else warn)(f"estimated source lines {total_src:,} (design section 13: 10,700 to 11,800)")
    if not 28 <= len(tasks) <= 40:
        warn(f"{len(tasks)} tasks (design: 30 to 34, planners aim for 28 to 40)")
    per_step: dict[int, list[int]] = {}
    for t in tasks:
        per_step.setdefault(t["step"], []).append(t["est_source_lines"])
    design = {1: 2500, 2: 450, 3: 300, 4: 5000, 5: 1100, 6: 420, 7: 1000}
    for step, lines in sorted(per_step.items()):
        want = design.get(step)
        note = f" (design {want:,})" if want else ""
        if want and not 0.6 * want <= sum(lines) <= 1.4 * want:
            warn(f"step {step}: {len(lines)} tasks, {sum(lines):,} source lines{note} is more than 40% from the design")
    cut_lines = sum(t["est_source_lines"] for t in tasks if t["cut"] == "before")

    print(f"{len(tasks)} tasks in {len(layers)} layers; estimated {total_src:,} source lines ({cut_lines:,} before the cut line, {cut_lines / max(total_src, 1):.0%}) and {total_test:,} test lines")
    print("tasks per step: " + ", ".join(f"{s}:{len(v)}" for s, v in sorted(per_step.items())))
    for w in warnings:
        print("WARNING: " + w)
    for e in errors:
        print("ERROR: " + e)
    print(f"{len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


_BASE_FILES: set[str] | None = None


def _in_base(path: str) -> bool:
    global _BASE_FILES
    if _BASE_FILES is None:
        import subprocess

        out = subprocess.run(["git", "-C", str(BASE), "ls-files"], capture_output=True, text=True, check=True).stdout
        _BASE_FILES = set(out.splitlines())
    return path in _BASE_FILES


if __name__ == "__main__":
    sys.exit(main())
