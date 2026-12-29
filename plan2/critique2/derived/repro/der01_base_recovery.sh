#!/usr/bin/env bash
# Plan recovery "git merge 07c17df" on the real target branch (HEAD of main-88v6ax), in a throwaway clone.
set -u
D=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/derived
rm -rf $D/repro/_wt && git -C $D/clone1 worktree prune
git -C $D/clone1 worktree add --detach $D/repro/_wt $(git -C /home/user/ai-product-analytics-lab rev-parse HEAD) >/dev/null 2>&1
cd $D/repro/_wt
git merge-base --is-ancestor 07c17df HEAD && echo "base ok" || echo "check printed nothing, exit $? (07c17df not an ancestor)"
git merge --no-commit 07c17df 2>&1 | tail -4
git status --short | grep -E '^(AA|UU|DU|UD)'
echo "slice-1 plan still in tree after merge:"; ls -l analyst-iv/docs/plans/ 2>&1 | tail -2
git merge --abort; cd $D; git -C $D/clone1 worktree remove --force $D/repro/_wt
# README patch of T37 on the same HEAD (before any merge):
