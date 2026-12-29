"""Text-to-SQL evaluation support: load question cases, run SQL safely against the lab
DuckDB file, and fingerprint result sets so model-written SQL can be scored by *result*.

Guardrails (this module will later execute SQL written by a model):
  1. the connection is read-only;
  2. file access is limited to the raw-data directory the dbt views read from, then
     every other external access (other paths, httpfs, extensions) is switched off and
     the switch itself is locked;
  3. only one SELECT / WITH statement is accepted: no ';'-chained statements, no DDL or
     DML, no ATTACH / COPY / INSTALL / LOAD / PRAGMA / SET;
  4. every query runs under a wall-clock timeout and is interrupted if it overruns;
  5. results are capped at MAX_ROWS so a runaway join cannot exhaust memory.
"""

from __future__ import annotations

import hashlib
import re
import threading
from pathlib import Path

import duckdb
import yaml

MAX_ROWS = 10_000
DEFAULT_TIMEOUT_S = 20.0
REQUIRED_FIELDS = {"id", "scenario", "difficulty", "question", "approved_relations", "gold_sql"}

# Refused anywhere in the statement, word-boundary, case-insensitive. 'replace' is not
# listed: replace(col, 'a', 'b') is an ordinary function; CREATE OR REPLACE is caught by
# 'create'.
_FORBIDDEN = re.compile(
    r"\b(insert|update|delete|merge|drop|alter|create|truncate|copy|export|import|"
    r"attach|detach|install|load|pragma|call|set|reset|vacuum|checkpoint|begin|commit|"
    r"rollback)\b",
    re.IGNORECASE,
)


def load_questions(path: Path) -> list[dict[str, object]]:
    """Read docs/ai-audit/text2sql_questions.yaml and reject malformed cases early."""
    cases = yaml.safe_load(path.read_text())["questions"]
    seen: set[str] = set()
    for case in cases:
        missing = REQUIRED_FIELDS - set(case)
        if missing:
            raise ValueError(f"case {case.get('id', '<unknown>')} missing {sorted(missing)}")
        if case["id"] in seen:
            raise ValueError(f"duplicate case id {case['id']}")
        seen.add(case["id"])
    return cases


def strip_sql_comments(sql: str) -> str:
    """Drop -- and /* */ comments before inspection, so a comment can neither hide a
    forbidden keyword nor trip the check."""
    sql = re.sub(r"/\*.*?\*/", " ", sql, flags=re.DOTALL)
    sql = re.sub(r"--[^\n]*", " ", sql)
    return sql.strip()


def assert_read_only_select(sql: str) -> str:
    """Return the cleaned statement if it is one read-only SELECT/WITH, else raise
    ValueError with a reason the author can act on."""
    cleaned = strip_sql_comments(sql).rstrip(";").strip()
    if not cleaned:
        raise ValueError("empty statement")
    if ";" in cleaned:
        raise ValueError("multiple statements are not allowed (found ';')")
    head = cleaned.split(None, 1)[0].lower()
    if head not in {"select", "with"}:
        raise ValueError(f"statement must start with SELECT or WITH, got '{head}'")
    bad = _FORBIDDEN.search(cleaned)
    if bad:
        raise ValueError(f"forbidden keyword '{bad.group(0)}' in a read-only eval")
    return cleaned


def open_read_only(db_path: Path, allowed_dirs: list[Path]) -> duckdb.DuckDBPyConnection:
    """Open the lab database read-only with file access limited to `allowed_dirs`.

    The Live Strategy marts are views over parquet files under data/raw, so file access
    cannot be switched off entirely; it is allow-listed first, then everything else is
    disabled. Once enable_external_access is false DuckDB refuses to turn it back on.
    """
    conn = duckdb.connect(str(db_path), read_only=True)
    dirs = ", ".join("'" + str(p.resolve()).replace("'", "''") + "'" for p in allowed_dirs)
    conn.execute(f"SET allowed_directories = [{dirs}]")
    conn.execute("SET enable_external_access = false")
    return conn


def run_with_timeout(
    conn: duckdb.DuckDBPyConnection, sql: str, timeout_s: float = DEFAULT_TIMEOUT_S
) -> tuple[list[str], list[tuple], bool]:
    """Execute one statement; interrupt the connection if it outlives `timeout_s`.
    Returns (column names, rows capped at MAX_ROWS, truncated?)."""
    timer = threading.Timer(timeout_s, conn.interrupt)
    timer.start()
    try:
        cur = conn.execute(sql)
        cols = [d[0] for d in cur.description]
        rows = cur.fetchmany(MAX_ROWS + 1)
    finally:
        timer.cancel()
    return cols, rows[:MAX_ROWS], len(rows) > MAX_ROWS


def fingerprint(cols: list[str], rows: list[tuple]) -> str:
    """Order-independent hash of a result set. Floats are rounded to 6 decimals so
    0.30000000000000004 and 0.3 agree; column names are part of the hash."""

    def norm(value: object) -> str:
        if isinstance(value, float):
            return f"{value:.6f}"
        return "" if value is None else str(value)

    canon = sorted(",".join(norm(v) for v in row) for row in rows)
    digest = hashlib.sha256()
    digest.update("|".join(cols).encode())
    digest.update("\n".join(canon).encode())
    return digest.hexdigest()[:16]


def check_expectations(expect: dict[str, object], cols: list[str], nrows: int) -> list[str]:
    """Compare a result's shape with the case's `expect` block; return the mismatches."""
    problems: list[str] = []
    if "columns" in expect:
        want = [str(c).lower() for c in expect["columns"]]
        if [c.lower() for c in cols] != want:
            problems.append(f"columns {cols} != expected {expect['columns']}")
    if "rows" in expect and nrows != int(expect["rows"]):
        problems.append(f"rows {nrows} != expected {expect['rows']}")
    if "min_rows" in expect and nrows < int(expect["min_rows"]):
        problems.append(f"rows {nrows} < min_rows {expect['min_rows']}")
    if "max_rows" in expect and nrows > int(expect["max_rows"]):
        problems.append(f"rows {nrows} > max_rows {expect['max_rows']}")
    return problems
