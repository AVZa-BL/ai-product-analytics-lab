"""Shim for the experiment only: the old names, served by slice 2's own model module."""
from analyst_iv_diagnose.repair import (  # noqa: F401
    DEFAULT_MAX_REPAIRS, AnswerError, Attempt, AttemptLog, RepairResult, run_with_repairs,
)
