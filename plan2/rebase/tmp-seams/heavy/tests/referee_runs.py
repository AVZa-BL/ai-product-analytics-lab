"""Real Referee runs for the tests: the export committed in the sibling project and the clean ones.

Every run is made once for the whole test session and shared: the spec's JSON, the length and
options of the export and the export time are the cache key. A test reads a run and never changes
it; to try a different value it makes a copy with dataclasses.replace.
"""

from __future__ import annotations

import functools
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from referee.loader import load_spec

from analyst_iv.referee_bridge import RefereeRun, run_referee
from tests import clean_export

REFEREE = Path(__file__).resolve().parents[2] / "referee"
FIXTURE_DIR = REFEREE / "tests" / "data" / "hybrid_offer_page_5000"
FIXTURE_EXPERIMENT_ID = "hybrid_offer_page"
FIXTURE_AS_OF = "2026-06-30T00:00:00Z"
OFFER_SPEC_PATH = REFEREE / "examples" / "offer-page-results.yaml"
# Every outcome window of every clean export is closed by then.
CLEAN_EXPORTED_AT = "2026-05-20T00:00:00Z"

_EXPORTS: dict[tuple[int, float | None, bool], TemporaryDirectory[str]] = {}  # kept so they live on


def load_spec_file(path: Path) -> dict[str, Any]:
    """A spec file as Referee reads it: the dict that its example specs are made of."""
    return load_spec(path).to_dict()


def offer_spec() -> dict[str, Any]:
    """A fresh copy of Referee's example spec for the committed export, to edit."""
    return load_spec_file(OFFER_SPEC_PATH)


def clean_spec(
    planned_duration_days: int | None = None, guardrail_tolerance: float | None = None
) -> dict[str, Any]:
    """A fresh clean spec, to edit. A plan under 14 days lowers the minimum to the plan; a tolerance
    adds a guardrail on purchases_7d that harms when it rises."""
    spec = clean_export.clean_spec()
    if planned_duration_days is not None:
        spec["design"]["planned_duration_days"] = planned_duration_days
        spec["design"]["min_duration_days"] = min(planned_duration_days, 14)
    if guardrail_tolerance is not None:
        spec["guardrails"] = [
            {
                "name": "purchases_7d",
                "kind": "continuous",
                "baseline": 0.20,
                "baseline_std": 0.4,
                "harmful_direction": "increase",
                "tolerance_relative": guardrail_tolerance,
            }
        ]
    return spec


def committed_run(spec: dict[str, Any] | None = None) -> RefereeRun:
    """Both reviews of the committed export (about 4 seconds the first time)."""
    return _committed_run(json.dumps(offer_spec() if spec is None else spec))


def clean_run(
    spec: dict[str, Any] | None = None,
    *,
    days: int = 21,
    exported_at: str | None = CLEAN_EXPORTED_AT,
    covariate_shift: float | None = None,
    week_two_drift: bool = False,
) -> RefereeRun:
    """Both reviews of the generated clean export of that many days (about 1 second); the last
    two arguments are the options of `clean_export.write_export`."""
    spec_json = json.dumps(clean_spec() if spec is None else spec)
    return _clean_run(spec_json, days, exported_at, covariate_shift, week_two_drift)


@functools.cache
def _committed_run(spec_json: str) -> RefereeRun:
    return run_referee(
        json.loads(spec_json),
        FIXTURE_DIR,
        experiment_id=FIXTURE_EXPERIMENT_ID,
        exported_at=FIXTURE_AS_OF,
    )


@functools.cache
def _clean_run(
    spec_json: str,
    days: int,
    exported_at: str | None,
    covariate_shift: float | None,
    week_two_drift: bool,
) -> RefereeRun:
    export = (days, covariate_shift, week_two_drift)
    if export not in _EXPORTS:
        _EXPORTS[export] = TemporaryDirectory()
        clean_export.write_export(
            _EXPORTS[export].name,
            days=days,
            covariate_shift=covariate_shift,
            week_two_drift=week_two_drift,
        )
    return run_referee(
        json.loads(spec_json),
        _EXPORTS[export].name,
        experiment_id=clean_export.EXPERIMENT_ID,
        exported_at=exported_at,
    )
