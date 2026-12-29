#!/bin/bash
cd /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/recorded-gaps
while pgrep -f "t9/auto.py" > /dev/null; do sleep 5; done
for spec in "test_report src/analyst_iv_diagnose/report.py" "test_report_sections src/analyst_iv_diagnose/report.py" "test_cohorts src/analyst_iv_diagnose/cohorts.py" "test_retention_pipeline src/analyst_iv_diagnose/cohorts.py" "test_gate_states src/analyst_iv_diagnose/gates.py" "test_draft src/analyst_iv_diagnose/draft.py"; do
  set -- $spec
  /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/.venv/bin/python t9/auto.py $1 $2 10 5 2 > t9/log_$1.txt 2>&1
done
