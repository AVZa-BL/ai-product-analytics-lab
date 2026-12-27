#!/usr/bin/env python3
"""Build the args of wf-fix.js from the result of wf-critique.js.

    python3 make_fix_args.py CRITIQUE_RESULT.json [OWNER_DECISIONS.txt] > fix-args.json

Refuses (exit status 1) when the critique's result does not settle every standing finding exactly once, because the
fix workflow's own early check would refuse it later. Prints the owner questions and a summary on stderr.
"""
from __future__ import annotations

import json
import sys


def main() -> int:
    if len(sys.argv) not in (2, 3):
        print(__doc__)
        return 2
    result = json.load(open(sys.argv[1], encoding="utf-8"))
    owner = open(sys.argv[2], encoding="utf-8").read().strip() if len(sys.argv) == 3 else ""
    triage = result["triage"]
    standing = result["standing"]
    standing_ids = [f["id"] for f in standing]
    if len(set(standing_ids)) != len(standing_ids):
        print("ERROR: standing finding ids are not unique", file=sys.stderr)
        return 1
    place: dict[str, list[str]] = {i: [] for i in standing_ids}
    unknown: list[str] = []

    def put(fid: str, where: str) -> None:
        if fid in place:
            place[fid].append(where)
        else:
            unknown.append(f"{fid} ({where})")

    for g in triage["fix_groups"]:
        for fid in g["finding_ids"]:
            put(fid, f"group {g['group']}")
    for d in triage["deferred"]:
        put(d["finding_id"], "deferred")
    for d in triage["rejected"]:
        put(d["finding_id"], "rejected")
    for q in triage["owner_questions"]:
        for fid in q["finding_ids"]:
            put(fid, f"question {q['id']}")
    left_out = [i for i, w in place.items() if not w]
    twice = [f"{i}: {', '.join(w)}" for i, w in place.items() if len(w) > 1]
    # ids of findings that skeptics refuted may appear in the triage's rejected list: they are not standing, so they are ignored
    problems = []
    if left_out:
        problems.append(f"not settled: {left_out}")
    if twice:
        problems.append(f"settled twice: {twice}")
    if problems:
        print("ERROR: " + "; ".join(problems), file=sys.stderr)
        return 1

    counts = result["counts"]
    group_ids = {fid for g in triage["fix_groups"] for fid in g["finding_ids"] if fid in place}
    deferred = [d for d in triage["deferred"] if d["finding_id"] in place]
    rejected = [d for d in triage["rejected"] if d["finding_id"] in place]
    asked = {fid for q in triage["owner_questions"] for fid in q["finding_ids"] if fid in place}
    critics = [{"lens": lens["key"], "findings": lens["findings"]} for lens in result["lenses"]]
    critique = {"critics": critics, "findings": counts["all"], "refuted": counts["refuted"], "rejected": len(rejected), "asked": len(asked)}
    total = counts["refuted"] + len(rejected) + len(group_ids) + len(deferred) + len(asked)
    if sum(c["findings"] for c in critics) != counts["all"]:
        print(f"ERROR: the critics' findings add up to {sum(c['findings'] for c in critics)}, counts.all is {counts['all']}", file=sys.stderr)
        return 1
    if total != counts["all"]:
        print(f"ERROR: {counts['all']} findings but {total} accounted for (refuted {counts['refuted']} + rejected {len(rejected)} + fixed {len(group_ids)} + deferred {len(deferred)} + asked {len(asked)})", file=sys.stderr)
        return 1
    missing = result.get("missing_lenses") or []
    if missing:
        print(f"WARNING: lenses without a result: {missing} (run them again before the fixes, or say so in the report)", file=sys.stderr)
    for q in triage["owner_questions"]:
        print(f"OWNER QUESTION {q['id']}: {q['question']} | recommended: {q['recommended']} | findings: {', '.join(q['finding_ids'])}", file=sys.stderr)
    print(f"{counts['all']} findings: {counts['refuted']} refuted, {len(rejected)} rejected, {len(group_ids)} in {len(triage['fix_groups'])} fix groups, {len(deferred)} deferred, {len(asked)} asked", file=sys.stderr)
    args = {
        "fixGroups": triage["fix_groups"],
        "deferred": deferred,
        "findings": standing,
        "critique": critique,
        "critiqueSummary": triage["summary"],
    }
    if owner:
        args["ownerDecisions"] = owner
    print(json.dumps(args, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
