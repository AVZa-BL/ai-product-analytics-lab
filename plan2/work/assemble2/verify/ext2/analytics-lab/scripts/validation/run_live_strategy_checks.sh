#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname "$0")/run_scenario_checks.sh" live_strategy
# The mart is built: the committed fixture of Referee's release review (referee/tests/data/
# live_strategy_release_1000) must be what the exporter writes from it, byte for byte.
python -m pytest -q tests/analysis/test_export_release.py -k committed_fixture
