cd /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose
export PYTEST_ADDOPTS='-p no:cacheprovider'
for f in test_rules test_harness test_verify_reasons test_verify_figures test_each_form test_completeness test_parameters test_rank test_gate_seeds_retention test_gate_seeds; do
  PYTHONPATH=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/tests-verify/cov COV_OUT=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/tests-verify/cov/hit_$f.json timeout 1500 .venv/bin/python -m pytest -p myplug tests/$f.py -q 2>&1 | tail -1 | sed "s/^/$f: /"
done
echo ALLDONE
