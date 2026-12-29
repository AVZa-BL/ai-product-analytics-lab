#!/bin/bash
cd /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/tests
for f in $(cat cov/rest.txt); do case $f in test_independence|test_fence|test_tamper|test_case_files) continue;; esac; ./covrun.sh $f tests/$f.py > cov/$f.log 2>&1; done
echo done > cov/ALLDONE3
