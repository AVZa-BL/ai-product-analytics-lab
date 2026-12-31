"""Differential probe: does any code path hash a Problem, a Question or a record that holds them?"""
import sys
import pytest

from analyst_iv_diagnose import problems, repair, draft, diagnose, header, report

hits = []


def trap(cls):
    original = cls.__hash__

    def traced(self):
        hits.append(cls.__name__)
        return original(self)

    cls.__hash__ = traced


for cls in (
    problems.Problem, problems.Question, draft.Dropped, repair.Attempt, repair.AttemptLog,
    repair.RepairResult, report.Diagnosis, diagnose.DiagnoseResult, diagnose.Prepared,
    header.HeaderRead,
):
    trap(cls)

code = pytest.main(["-p", "no:cacheprovider", "-q", "-o", "addopts=", "-x", *sys.argv[1:]])
print("PYTEST_EXIT", int(code), "HASH_CALLS", len(hits), sorted(set(hits)))
