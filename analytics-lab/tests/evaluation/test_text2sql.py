"""Guardrail tests for analytics_lab.text2sql. The guard is the only thing between
model-written SQL and the lab database, so each property it promises gets one check."""

import duckdb
import pytest

from analytics_lab.text2sql import (
    assert_read_only_select,
    check_expectations,
    fingerprint,
    open_read_only,
    run_with_timeout,
)


@pytest.mark.parametrize(
    "sql",
    [
        "select 1",
        "with x as (select 1 as a) select a from x;",
        "select 1 /* copy t to 'x' */ union all select 2",  # keyword inside a comment
        "select replace(name, 'a', 'b') from t -- replace() is a function",
    ],
)
def test_accepts_single_read_only_statement(sql):
    assert assert_read_only_select(sql)


@pytest.mark.parametrize(
    ("sql", "reason"),
    [
        ("", "empty"),
        ("select 1; drop table t", "multiple"),
        ("copy t to '/tmp/x.csv'", "must start with SELECT"),
        ("with x as (select 1) delete from t", "forbidden keyword 'delete'"),
        ("select * from t where 1=1 pragma x", "forbidden keyword 'pragma'"),
    ],
)
def test_refuses_unsafe_statement(sql, reason):
    with pytest.raises(ValueError, match=reason):
        assert_read_only_select(sql)


def test_fingerprint_ignores_row_order_and_float_noise_but_not_column_names():
    a = fingerprint(["x", "y"], [(1, 0.1 + 0.2), (2, 1.0)])
    assert a == fingerprint(["x", "y"], [(2, 1.0), (1, 0.3)])
    assert a != fingerprint(["x", "z"], [(1, 0.3), (2, 1.0)])


def test_check_expectations_reports_shape_mismatches():
    expect = {"columns": ["dau"], "rows": 1}
    assert check_expectations(expect, ["DAU"], 1) == []
    assert check_expectations(expect, ["dau"], 2) == ["rows 2 != expected 1"]


def test_run_with_timeout_interrupts_a_runaway_query():
    conn = duckdb.connect(":memory:")
    with pytest.raises(duckdb.Error):
        run_with_timeout(conn, "select count(*) from range(200000000) a, range(100) b", 0.2)


def test_open_read_only_allows_only_the_listed_directory(tmp_path):
    allowed = tmp_path / "raw"
    allowed.mkdir()
    (allowed / "ok.csv").write_text("a\n1\n")
    (tmp_path / "secret.csv").write_text("a\n2\n")
    duckdb.connect(str(tmp_path / "t.duckdb")).close()
    conn = open_read_only(tmp_path / "t.duckdb", [allowed])
    assert conn.execute(f"select a from read_csv('{allowed / 'ok.csv'}')").fetchall() == [(1,)]
    with pytest.raises(duckdb.Error):
        conn.execute(f"select a from read_csv('{tmp_path / 'secret.csv'}')").fetchall()
    with pytest.raises(duckdb.Error):
        conn.execute("set enable_external_access = true")
