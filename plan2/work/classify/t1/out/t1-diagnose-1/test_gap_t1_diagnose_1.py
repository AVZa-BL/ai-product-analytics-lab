"""What the pipeline's records and its two early exits guarantee (diagnose.py).

A ratio headline read beside a retention table keeps its own splits; a question that stops a run
keeps the brief from the model; the three records of a run are frozen and built by name.
"""

from dataclasses import FrozenInstanceError, fields, replace

import pytest

from analyst_iv_diagnose.diagnose import prepare, run_diagnosis
from tests.case_data import edited, file_set
from tests.test_diagnose import ask, lines_without
from tests.test_end_to_end import Recording, saved
from tests.test_ratio_pipeline import D1, RATIO_HEADER, M, entries_of, written


def test_a_ratio_headline_keeps_its_splits_beside_those_of_the_retention_table(tmp_path):
    """The retention table adds its own splits (age 1); it does not replace the headline's."""
    header = file_set("B")["header"].read_text()
    keys = "".join(line + "\n" for line in header.splitlines() if line.startswith("retention."))
    alone = prepare(written(tmp_path, RATIO_HEADER, D1))
    request = written(tmp_path, RATIO_HEADER + keys, D1)
    paths = {**request.paths, "retention": file_set("B")["retention"]}

    both = prepare(replace(request, paths=paths))

    def splits(prepared, metric):
        found = entries_of(prepared.ledger, "split")
        return [(keys, text, unit) for keys, text, unit in found if keys["metric"] == metric]

    assert splits(alone, M)
    assert splits(both, M) == splits(alone, M)
    assert splits(both, "D1 retention of installs")  # the retention table was read


def test_a_question_that_stops_the_run_keeps_the_brief_from_the_model(tmp_path):
    """A header that is read and a question after it: the model is not asked about the brief."""
    files = edited(file_set("A"), "header", lines_without("aggregation:"), tmp_path)
    asked = Recording({"mapping": saved("clean")["mapping"]})

    result = run_diagnosis(replace(ask(files), no_model=False), asked)

    assert (result.status, [q.path for q in result.questions]) == (
        "needs_answers",
        ["header.aggregation"],
    )
    assert (asked.requests, result.diagnosis.logs) == ([], ())


@pytest.mark.parametrize("record", ["request", "result", "prepared"])
def test_the_records_of_a_run_cannot_be_assigned_to_and_are_built_by_name(record):
    """A request, a result and a prepared run are frozen, and take no field by position."""
    request = ask(file_set("A"))
    made = {
        "request": lambda: request,
        "result": lambda: run_diagnosis(request),
        "prepared": lambda: prepare(request),
    }[record]()
    names = [field.name for field in fields(made)]

    with pytest.raises(FrozenInstanceError):
        setattr(made, names[0], getattr(made, names[0]))
    with pytest.raises(TypeError):
        type(made)(*[getattr(made, name) for name in names])
