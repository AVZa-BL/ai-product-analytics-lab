#!/bin/bash
cd /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/tests
for f in test_diagnose test_quality test_tables test_cli test_computed_table test_report test_hypotheses test_gates test_gate_states test_premise test_end_to_end test_ratio_pipeline test_verify_gates test_decompose_ratio test_lifecycle_pipeline test_log_pipeline test_planted_ratio; do ./covrun.sh $f tests/$f.py > cov/$f.log 2>&1; done
echo done > cov/ALLDONE2
