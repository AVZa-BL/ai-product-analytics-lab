#!/bin/bash
# DEF-02: onset `none` prints "the onset is not located" in the gate lines (seed-44 case, offline). Read-only on the sandbox.
D=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/defaults
V=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose
OUT=$(mktemp -d)
PYTHONDONTWRITEBYTECODE=1 $V/.venv/bin/python -m analyst_iv_diagnose diagnose --header $D/case44/header.md --breakdown $D/case44/breakdown.csv --retention $D/case44/retention.csv --players $D/case44/players.csv --changelog $D/case44/changelog.csv --brief $D/case44/brief.md --no-model --out $OUT/o >/dev/null 2>&1; echo exit=$?
grep -n 'onset is not located\|onset_not_located' $OUT/o/diagnosis.md | cut -c1-200
grep -n '| ev[14] ' $OUT/o/diagnosis.md | cut -c1-260 | head -4
