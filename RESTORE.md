# slice2-build-backup-2: not for merge
Backup of the scratch workspace `plan2/` of the slice 2 replayable plan. Orphan branch, one commit per backup.
Restore: `git fetch origin slice2-build-backup-2 && git checkout FETCH_HEAD -- plan2`, copy `plan2/` to
`/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2`
(the scripts hardcode this path; otherwise rewrite the prefix with sed), then
`mv plan2/sandbox/_git plan2/sandbox/.git` (when present) and rebuild the venvs (`uv venv --python 3.12`).
Left out on purpose: venvs, caches, replay trees, files over 2 MB, the session transcript.
