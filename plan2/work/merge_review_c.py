#!/usr/bin/env python3
"""Merge the five lens files of the review of T33..T37 with the skeptics' verdicts from the workflow journal.

    python3 merge_review_c.py JOURNAL.jsonl OUT_DIR [GROUPS.json]

Writes OUT_DIR/all.json ({"lenses_run": [...], "results": {lens: {"findings": [...], "verdicts": [...]}}}) and, when a
groups file is given ({"G1": ["rules/R3-01", ...], ...}), OUT_DIR/groups/Gn.json (a list of merged findings, the form that
the fixers of wf-fix-b.js read). A finding with no verdict is written with verdict "unverified".
"""
from __future__ import annotations

import ast
import json
import sys
from pathlib import Path


def results_by_label(journal: Path) -> dict[str, object]:
    labels, out = {}, {}
    for line in journal.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if row["type"] == "started":
            labels[row["key"]] = row["label"]
        elif row["type"] == "result":
            res = row["result"]
            if isinstance(res, str):
                res = ast.literal_eval(res)
            out[labels[row["key"]]] = res
    return out


def main() -> int:
    journal, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    groups = json.loads(Path(sys.argv[3]).read_text(encoding="utf-8")) if len(sys.argv) > 3 else {}
    by_label = results_by_label(journal)
    lenses = [k.split(":", 1)[1] for k in by_label if k.startswith("review:")]
    results, merged = {}, {}
    for lens in lenses:
        review = by_label[f"review:{lens}"]
        verdicts = {v["id"]: v for v in (by_label.get(f"verify:{lens}") or {}).get("verdicts", [])}
        results[lens] = {"findings": review["findings"], "verdicts": list(verdicts.values())}
        for f in review["findings"]:
            v = verdicts.get(f["id"], {})
            merged[f"{lens}/{f['id']}"] = {
                "id": f"{lens}/{f['id']}",
                "lens": lens,
                "task": f.get("task"),
                "file": f.get("file"),
                "severity_reviewer": f.get("severity"),
                "severity_skeptic": v.get("severity"),
                "verdict": v.get("verdict", "unverified"),
                "claim": f.get("claim"),
                "evidence_reviewer": f.get("evidence"),
                "fix_suggested": f.get("fix"),
                "skeptic_evidence": v.get("evidence"),
                "skeptic_other": {k: x for k, x in v.items() if k not in ("id", "verdict", "severity", "evidence")},
                "probe_dirs": [str(out_dir / lens) + "/", str(out_dir / (lens + "-verify")) + "/"],
            }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "all.json").write_text(json.dumps({"lenses_run": lenses, "results": results}, indent=1, ensure_ascii=False), encoding="utf-8")
    (out_dir / "merged.json").write_text(json.dumps(list(merged.values()), indent=1, ensure_ascii=False), encoding="utf-8")
    counts: dict[str, int] = {}
    for m in merged.values():
        counts[m["verdict"]] = counts.get(m["verdict"], 0) + 1
    print(f"{len(merged)} findings from {len(lenses)} lenses; verdicts {counts}")
    if groups:
        gdir = out_dir / "groups"
        gdir.mkdir(exist_ok=True)
        seen: dict[str, str] = {}
        for g, ids in groups.items():
            rows = []
            for i in ids:
                if i not in merged:
                    print(f"ERROR: {g}: no such finding {i}", file=sys.stderr)
                    return 1
                if i in seen:
                    print(f"ERROR: {i} is in {seen[i]} and {g}", file=sys.stderr)
                    return 1
                seen[i] = g
                rows.append(merged[i])
            (gdir / f"{g}.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
            print(f"{g}: {', '.join(ids)}")
        left = [i for i, m in merged.items() if i not in seen and m["verdict"] != "refuted"]
        print(f"not in a group (not refuted): {left}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
