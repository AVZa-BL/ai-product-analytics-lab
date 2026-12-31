"""Gap tests for analyst_iv_diagnose/diagnose.py, batch t1-diagnose-4."""

from __future__ import annotations

from datetime import date, timedelta

from analyst_iv_diagnose.diagnose import prepare
from tests.case_data import edited, file_set
from tests.test_retention_pipeline import ask, scratch


def thirty_values_in_each_of_two_columns(text: str) -> str:
    """The retention file as 42 install days of the total and of two columns that hold the same 30
    names (country and platform), at age 1."""
    rows = ["cohort_start,cohort_end,age,age_unit,cohort_size,retained,country,platform"]
    for offset in range(42):
        day = (date(2026, 10, 19) + timedelta(days=offset)).isoformat()
        rows.append(f"{day},{day},1,day,6000,2100,all,all")
        for n in range(30):
            rows.append(f"{day},{day},1,day,200,70,v{n:02d},all")
            rows.append(f"{day},{day},1,day,200,70,all,v{n:02d}")
    return "\n".join(rows) + "\n"


def test_a_segment_value_of_two_columns_is_counted_once_for_each_column_in_what_the_table_holds():
    """The over-limit question counts (column, value) pairs, the rows the ledger writes."""
    files = edited(file_set("B"), "retention", thirty_values_in_each_of_two_columns, scratch())

    (question,) = prepare(ask(files)).questions

    assert question.text.endswith(": it holds 60 segment values and 1 age; list fewer")
