#!/bin/bash
cd /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/minimalism
for t in test_gate_actions test_hypotheses test_end_to_end; do
  MUTDIR=mut2 python3 mut.py $t 8 1 > out_$t.jsonl 2> err_$t.txt
done
echo done > batchB.done
