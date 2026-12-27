"""Runs Referee's results review and turns its report into ledger entries."""

from __future__ import annotations

import io
import json
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from typing import Any

from referee.cli import main as referee_main

from analyst_iv.ledger import Ledger

_EFFECT_FIELDS = (
    "n_treatment", "n_control", "mean_treatment", "mean_control", "difference",
    "ci_low", "ci_high", "relative_difference", "p_value", "adjusted_p_value",
)  # fmt: skip
_UNITS = {"relative_difference": "ratio", "n_treatment": "players", "n_control": "players"}


class RefereeRefused(RuntimeError):
    """Referee could not read the spec or the data, or failed inside."""


def run_referee(
    spec_path: str | Path, data_dir: str | Path, experiment_id: str, as_of: str | None = None
) -> dict[str, Any]:
    argv = ["review-results", str(spec_path), str(data_dir)]
    argv += ["--experiment-id", experiment_id, "--format", "json"]
    if as_of is not None:
        argv += ["--as-of", as_of]
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = referee_main(argv)
    if code not in (0, 1):  # 1 means Referee found a blocker, which is a result, not a failure
        raise RefereeRefused(err.getvalue().strip() or f"referee exited with status {code}")
    return json.loads(out.getvalue())


def ledger_from_report(report: dict[str, Any], ledger: Ledger) -> None:
    source = "referee review-results"

    def add(key: str, label: str, value: Any, unit: str = "") -> None:
        ledger.add(key=key, label=label, value=value, unit=unit, source=source, trust="computed")

    add("referee.verdict", "Referee verdict", report["verdict"])
    for severity in ("blocker", "warning", "info"):
        add(f"referee.count.{severity}", f"Referee {severity} findings",
            report["counts"][severity], "findings")  # fmt: skip
    for finding in report["findings"]:
        rule, severity = finding["rule_id"], finding["severity"]
        add(f"finding.{severity}.{rule}", f"{rule} ({severity}): {finding['title']}",
            finding["title"], "finding")  # fmt: skip
    assigned = report["population"]["assigned"]
    add("n_arms", "Number of arms", len(assigned), "arms")
    for arm, count in assigned.items():
        add(f"assigned.{arm}", f"Players assigned to {arm}", count, "players")
    for arm, count in report["population"]["analysed"].items():
        add(f"analysed.{arm}", f"Players analysed in {arm}", count, "players")
    effect = report["effect"]
    add("effect.readable", "Effect can be read", bool(effect["readable"]))
    if effect["readable"]:
        for row in effect["arms"]:
            for name in _EFFECT_FIELDS:
                if row.get(name) is not None:
                    add(f"effect.{row['arm']}.{name}",
                        f"{row['arm']} {name} on {effect['metric']}",
                        row[name], _UNITS.get(name, ""))  # fmt: skip
