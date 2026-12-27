#!/usr/bin/env python3
"""A compact review of final.json for the lead (read-only; complements tools/check_final.py).

    python3 review_final.py FINAL.json

Prints: the 37-file layout against the tasks' source files, tasks and estimated lines per step and layer, the cut
line, high-risk tasks, copies, the progression of example sentences, internal labels that must not be printed, the
owner questions, and a few structural facts. Nothing here fails the build; the lead reads it.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent
SKELETON = P2 / "ground" / "contract-modules" / "exhibits" / "skeleton" / "analyst_iv_diagnose"
SRC = "analyst-iv-diagnose/src/analyst_iv_diagnose/"
INTERNAL = re.compile(r"\b(?:CX|GP|OQ|KN|RK|CR|CM|CV|OR|RES|H)\d{1,3}\b")
DECISION_LABEL = re.compile(r"\b[A-G]\d{1,2}\b")


def texts(data: dict) -> list[tuple[str, str]]:
    """(where, text) of everything that the plan prints for the owner or the reader."""
    out: list[tuple[str, str]] = []
    h = data.get("header", {})
    for k, v in h.items():
        out.append((f"header.{k}", str(v)))
    for i, d in enumerate(data.get("decisions", [])):
        for k, v in d.items():
            out.append((f"decisions[{i}].{k}", str(v)))
    for i, d in enumerate(data.get("spec_refinements", [])):
        for k, v in d.items():
            out.append((f"spec_refinements[{i}].{k}", str(v)))
    for i, q in enumerate(data.get("user_decisions", [])):
        out.append((f"user_decisions[{i}]", json.dumps(q)))
    for t in data["tasks"]:
        out.append((f"{t['id']}.title", t["title"]))
        out.append((f"{t['id']}.demo", t.get("demo", "")))
    return out


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    data = json.load(open(sys.argv[1], encoding="utf-8"))
    tasks = data["tasks"]
    ids = [t["id"] for t in tasks]
    print(f"{len(tasks)} tasks; ids sorted: {ids == sorted(ids)}; manual: {[t['id'] for t in tasks if t['title'].lower().startswith('live run')]}")

    # 1. layout
    created = {p[len(SRC):] for t in tasks for p in t["source_files"] if p.startswith(SRC)}
    if SKELETON.is_dir():
        skeleton = {str(p.relative_to(SKELETON)) for p in SKELETON.rglob("*.py")}
        print(f"layout: {len(skeleton)} files in the skeleton, {len(created)} created by tasks; "
              f"missing {sorted(skeleton - created)}; extra {sorted(created - skeleton)}")
    twice = sorted(p for p in created if sum(p in {q[len(SRC):] for q in t['source_files']} for t in tasks) > 1)
    if twice:
        print(f"source files listed by more than one task: {twice}")

    # 2. steps and layers
    print("\nstep  tasks  src-lines  test-lines  cut")
    for step in sorted({t["step"] for t in tasks}):
        g = [t for t in tasks if t["step"] == step]
        print(f"{step:>4}  {len(g):>5}  {sum(t['est_source_lines'] for t in g):>9}  {sum(t['est_test_lines'] for t in g):>10}  {g[0]['cut']}")
    total = sum(t["est_source_lines"] for t in tasks)
    before = sum(t["est_source_lines"] for t in tasks if t["cut"] == "before")
    print(f"source lines {total:,}; before the cut {before:,} ({before / max(total, 1):.0%}); tests {sum(t['est_test_lines'] for t in tasks):,}")
    print("\nlayer  tasks")
    for layer in sorted({t["layer"] for t in tasks}):
        g = [t["id"] for t in tasks if t["layer"] == layer]
        print(f"{layer:>5}  {len(g):>2}  {' '.join(g)}")

    # 3. risk, copies
    high = [t["id"] for t in tasks if t["risk"] == "high"]
    print(f"\nhigh risk: {high}; medium: {[t['id'] for t in tasks if t['risk'] == 'medium']}")
    print("copies:")
    for t in tasks:
        for c in t["copies"]:
            ok = (P2 / "sandbox" / c["src"]).exists()
            print(f"  {t['id']} {c['form']:<4} {c['src']} -> {c['dest']} (source exists: {ok}; kept: {str(c['kept'])[:70]})")

    # 4. example sentences
    print("\nexample sentences named in assertions:")
    for t in tasks:
        for a in t["assertions"]:
            if re.search(r"\b\d+ (?:of the )?(?:contract'?s? )?(?:165 )?example|\bexample sentences?", a):
                print(f"  {t['id']}: {a[:170]}")

    # 5. labels that must not be printed
    print("\ninternal labels in printed text (must be none):")
    hits = 0
    for where, text in texts(data):
        for m in INTERNAL.finditer(text):
            hits += 1
            print(f"  {where}: {m.group(0)}: ...{text[max(0, m.start() - 40): m.end() + 40]!r}")
    print(f"  {hits} hits")
    print("labels of the shape A1..G9 in printed text (contract ids D1..D19, A1, C14, F1..F6 are allowed; read the rest):")
    seen: dict[str, int] = {}
    for where, text in texts(data):
        for m in DECISION_LABEL.finditer(text):
            seen.setdefault(m.group(0), 0)
            seen[m.group(0)] += 1
    print("  " + ", ".join(f"{k}x{v}" for k, v in sorted(seen.items())))

    # 6. questions and records
    print(f"\ndecisions {len(data.get('decisions', []))}; spec_refinements {len(data.get('spec_refinements', []))} "
          f"({sum(1 for r in data.get('spec_refinements', []) if r.get('needs_user_decision'))} need the owner); user_decisions {len(data.get('user_decisions', []))}")
    for q in data.get("user_decisions", []):
        print(f"  {q['id']}: {q['question']}  [assumed: {q['recommended']}; tasks {q.get('tasks_affected')}]")
    print(f"contract_dir: {data.get('contract_dir')!r}; contract_checks: {'present' if data.get('contract_checks') else 'MISSING'}; coverage_table: {data.get('coverage_table')!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
