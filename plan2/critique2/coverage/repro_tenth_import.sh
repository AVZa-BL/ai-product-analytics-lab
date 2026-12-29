#!/usr/bin/env bash
# Reproduces COV-01: a tenth name imported from slice 1 is accepted by the delivered suite.
set -eu
B=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/coverage
PY=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/.venv/bin/python
D=$B/m_repro_tenth
rm -rf "$D"; mkdir -p "$D"; cp -r "$B/copy/src" "$D/src"; cp -r "$B/copy/tests" "$D/tests"; cp "$B/copy/pyproject.toml" "$D/"
echo 'from analyst_iv.ledger import Ledger as _Tenth  # noqa: F401' >> "$D/src/analyst_iv_diagnose/errors.py"
cd "$D"
PYTHONPATH="$D/src" PYTHONDONTWRITEBYTECODE=1 "$PY" -c "import analyst_iv_diagnose.errors; print('imports fine')"
PYTHONPATH="$D/src" PYTHONDONTWRITEBYTECODE=1 "$PY" -m pytest -q -p no:cacheprovider tests/test_independence.py 2>&1 | tail -2
