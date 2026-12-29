cd /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose
export PYTEST_ADDOPTS='-p no:cacheprovider'
for f in test_hypotheses test_quality test_end_to_end test_gate_states_retention test_retention_words test_retention_replay test_report_sections test_computed_table test_premise test_gates test_gate_states test_gate_actions test_report test_tables test_cohorts test_retention_reader test_draft test_event_frames test_verify_claims test_verify_binding test_claims_b test_verify_gates test_lifecycle_pipeline test_log_pipeline test_ratio_pipeline test_planted_ratio test_reasons_step5 test_verify; do
  PYTHONPATH=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/tests-verify/cov COV_OUT=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/tests-verify/cov/hit_$f.json timeout 900 .venv/bin/python -m pytest -p myplug tests/$f.py -q 2>&1 | tail -1 | sed "s/^/$f: /"
done
echo ALLDONE
