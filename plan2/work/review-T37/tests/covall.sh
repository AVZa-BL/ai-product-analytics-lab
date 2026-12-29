#!/bin/bash
cd /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/tests
for f in test_rules test_each_form test_verify_claims test_verify_binding test_event_frames test_harness test_report_sections; do ./covrun.sh $f tests/$f.py > cov/$f.log 2>&1; done
echo done > cov/ALLDONE
