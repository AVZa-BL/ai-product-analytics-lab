#!/usr/bin/env bash
D=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/derived
git -C $D/clone1 worktree prune; git -C $D/clone1 worktree add --detach $D/repro/_wt2 $(git -C /home/user/ai-product-analytics-lab rev-parse HEAD) >/dev/null 2>&1
cd $D/repro/_wt2; git apply --check $D/plan_tree/_patch1_T37.diff; echo "exit=$?"; git apply --check $D/plan_tree/_patch0_T00.diff && echo "ci patch ok"
cd $D; git -C $D/clone1 worktree remove --force $D/repro/_wt2
