#!/bin/bash
cd /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose
export PYTEST_ADDOPTS='-p no:cacheprovider'
export PYTHONPATH=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T25/tests/cov
export LINECOV_ROOT=$PWD/src/analyst_iv_diagnose
export LINECOV_OUT=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T25/tests/cov/all_cov.json
rm -f $LINECOV_OUT
for f in test_harness test_rules test_figures test_verify_figures test_each_form test_verify_claims test_claims_b test_table_72 test_verify_binding test_verify_gates test_verify_reasons test_report_sections test_verify test_tamper test_end_to_end test_cli test_report test_draft test_diagnose test_repair test_verify_evidence; do
  echo "== $f"
  .venv/bin/python -m pytest tests/$f.py -q -p linecov 2>&1 | tail -2
done
echo DONE
