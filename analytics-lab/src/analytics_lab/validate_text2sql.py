"""Validate every gold query in the text-to-SQL question set and record result
fingerprints for part 2 of the evaluation.

    python -m analytics_lab.validate_text2sql --db game_analytics/dev.duckdb \
        --questions docs/ai-audit/text2sql_questions.yaml \
        --output reports/text2sql/gold_results.json

Exit code 0 when every gold query runs and matches its `expect` block, 1 otherwise.
The output file is only written on a clean run. Relative paths inside the dbt views
(data/raw/...) resolve against the database's own directory, so the script changes
into it before connecting.
"""

from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

from analytics_lab.text2sql import (
    MAX_ROWS,
    assert_read_only_select,
    check_expectations,
    fingerprint,
    load_questions,
    open_read_only,
    run_with_timeout,
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--db", required=True, type=Path, help="DuckDB file (opened read-only)")
    parser.add_argument("--questions", required=True, type=Path)
    parser.add_argument("--output", type=Path, help="write fingerprints here on a clean run")
    parser.add_argument("--only", help="run a single case id")
    parser.add_argument("--timeout", type=float, default=20.0)
    parser.add_argument(
        "--allow-dir",
        action="append",
        type=Path,
        help="directory the views may read (default: ../data/raw next to the dbt project)",
    )
    args = parser.parse_args()

    db_path = args.db.resolve()
    questions_path = args.questions.resolve()
    output_path = args.output.resolve() if args.output else None
    if not db_path.exists():
        print(f"error: database not found: {db_path}")
        return 2
    cases = load_questions(questions_path)
    if args.only:
        cases = [c for c in cases if c["id"] == args.only]
        if not cases:
            print(f"error: no case with id {args.only}")
            return 2

    allowed = args.allow_dir or [db_path.parent.parent / "data" / "raw"]
    os.chdir(db_path.parent)  # dbt views reference ../data/raw relative to the project dir
    conn = open_read_only(db_path, allowed)

    results: dict[str, dict[str, object]] = {}
    failures = 0
    print(f"{'id':<8}{'diff':<8}{'status':<7}{'rows':>6}{'ms':>7}  detail")
    for case in cases:
        started = time.perf_counter()
        try:
            sql = assert_read_only_select(str(case["gold_sql"]))
            cols, rows, truncated = run_with_timeout(conn, sql, args.timeout)
            problems = check_expectations(dict(case.get("expect") or {}), cols, len(rows))
            if truncated:
                problems.append(f"more than {MAX_ROWS} rows; aggregate or add a LIMIT")
            elapsed = (time.perf_counter() - started) * 1000
            if problems:
                failures += 1
            results[str(case["id"])] = {
                "scenario": case["scenario"],
                "difficulty": case["difficulty"],
                "approved_relations": case["approved_relations"],
                "columns": cols,
                "rows": len(rows),
                "fingerprint": fingerprint(cols, rows),
                "ms": round(elapsed, 1),
            }
            status = "ok" if not problems else "FAIL"
            print(
                f"{case['id']:<8}{case['difficulty']:<8}{status:<7}{len(rows):>6}"
                f"{elapsed:>7.0f}  {'; '.join(problems)}"
            )
        except Exception as exc:  # report every failure, not only the first
            failures += 1
            elapsed = (time.perf_counter() - started) * 1000
            first_line = str(exc).strip().splitlines()[0] if str(exc).strip() else ""
            print(
                f"{case['id']:<8}{case['difficulty']:<8}{'ERROR':<7}{'-':>6}"
                f"{elapsed:>7.0f}  {type(exc).__name__}: {first_line}"
            )
    conn.close()

    print(f"\n{len(cases) - failures}/{len(cases)} gold queries pass")
    if output_path and failures == 0:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
        print(f"fingerprints written to {output_path}")
    elif output_path:
        print("fingerprints not written: fix the failures first")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
