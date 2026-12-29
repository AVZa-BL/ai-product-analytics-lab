#!/bin/bash
cd /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/minimalism
for t in test_diagnose test_cli test_end_to_end test_verify test_planted_ratio test_ratio_pipeline; do
  MUTDIR=mut2 python3 mut.py $t 12 1 > out_$t.jsonl 2> err_$t.txt
done
echo done > batch2.done
