#!/bin/bash
cd /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/minimalism
for t in test_planted_ratio test_tamper test_verify test_quotes; do
  MUTDIR=mut python3 mut.py $t 8 1 > out_$t.jsonl 2> err_$t.txt
done
echo done > batchA.done
