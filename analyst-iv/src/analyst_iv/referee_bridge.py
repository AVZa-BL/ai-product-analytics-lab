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
    """Referee could not read the spec or the data (its exit status 2)."""

    def __init__(self, lines: tuple[str, ...]) -> None:
        super().__init__("; ".join(lines))
        self.lines = lines


class RefereeFailed(RuntimeError):
    """Referee failed inside (any other status). Its output is never repeated."""


def run_referee(
    spec_path: str | Path, data_dir: str | Path, experiment_id: str, as_of: str | None = None
) -> dict[str, Any]:
    # Absolute paths and `--opt=value` keep a value that starts with "-" from being an option.
    argv = ["review-results", f"--experiment-id={experiment_id}", "--format=json"]
    if as_of is not None:
        argv.append(f"--as-of={as_of}")
    argv += ["--", str(Path(spec_path).resolve()), str(Path(data_dir).resolve())]
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = referee_main(argv)
    if code == 2:
        lines = tuple(line.strip() for line in err.getvalue().splitlines() if line.strip())
        raise RefereeRefused(lines or ("referee could not read the input",))
    if code not in (0, 1):  # 1 means Referee found a blocker, which is a result, not a failure
        raise RefereeFailed("Referee failed internally")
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
    # An invalid verdict publishes no effect size, whatever rule made it invalid.
    readable = bool(effect["readable"]) and report["verdict"] != "invalid"
    add("effect.readable", "Effect can be read", readable)
    if readable:
        for row in effect["arms"]:
            for name in _EFFECT_FIELDS:
                if row.get(name) is not None:
                    add(f"effect.{row['arm']}.{name}",
                        f"{row['arm']} {name} on {effect['metric']}",
                        row[name], _UNITS.get(name, ""))  # fmt: skip
