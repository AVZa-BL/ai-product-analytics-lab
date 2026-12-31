#!/usr/bin/env bash
# Back up the scratch workspace (plan2/) to the orphan branch slice2-build-backup-2 of the public repository.
# Usage: bash backup.sh "<label>"        (label: what was just finished, e.g. "layer 17 T21 T22")
# Never copied: virtual environments, caches, replay trees, any file over 2 MB, the session transcript,
# the mutation tool's private worker copies of the sandbox (workers, copies, stcopy, _runs), its pip target pylib and .uvcache.
# The sandbox's own .git is copied as sandbox/analyst-iv-diagnose/_git (git cannot hold a nested .git).
# The restore steps are in RESTORE.md (written into the backup by this script).
set -euo pipefail
LABEL="${1:-backup}"
P2="/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2"
BR="slice2-build-backup-2"
REPO_URL="https://github.com/AVZa-BL/ai-product-analytics-lab"
B="$P2/../backup-repo"          # a separate small repository; it holds only the orphan branch
if [ ! -d "$B/.git" ]; then
  mkdir -p "$B"; git -C "$B" init -q -b "$BR"
  git -C "$B" remote add origin "$REPO_URL"
  git -C "$B" config user.name "Claude"; git -C "$B" config user.email "noreply@anthropic.com"
  if git ls-remote --exit-code --heads "$REPO_URL" "$BR" >/dev/null 2>&1; then
    git -C "$B" fetch -q origin "$BR" && git -C "$B" reset -q --hard FETCH_HEAD
  fi
fi
cd "$B"
rm -rf "$B/plan2"; mkdir -p "$B/plan2"
# the live mutation results and the frozen rows of each classification tranche, compressed (plain .jsonl is never copied)
mkdir -p "$P2/work/mut/live-gz"
gzip -9 -c "$P2/work/mut/run-final/results.jsonl" > "$P2/work/mut/live-gz/results-live.jsonl.gz"
for f in "$P2"/work/classify/t*/results.jsonl; do
  [ -f "$f" ] && gzip -9 -c "$f" > "$(dirname "$f")/results.jsonl.gz"
done
( cd "$P2" && find . \( -name .venv -o -name 'venv*' -o -name __pycache__ -o -name .pytest_cache -o -name .ruff_cache \
    -o -name .mypy_cache -o -name '*.egg-info' -o -name .git -o -name 'partial-*' -o -name 'replay-*' \
    -o -name 'revise-*' -o -name venvtest -o -name mut-logs -o -name 'probe*' -o -name backup-repo \
    -o -name workers -o -name copies -o -name stcopy -o -name pylib -o -name .uvcache -o -name _runs \
    -o -path './work/classify/*/w' -o -path './work/classify/chk' -o -path './work/classify/unc/chk' \
    -o \( -name out ! -path './work/classify/*' \) \) -prune -o \
    -type f -size -2049k ! -name '*.pyc' ! -name '*.jsonl' -print0 ) | tar -C "$P2" --null -T - -cf - | tar -C "$B/plan2" -xf -
# the sandbox history, kept as plain files
if [ -d "$P2/sandbox/.git" ]; then
  rm -rf "$B/plan2/sandbox/_git"; cp -a "$P2/sandbox/.git" "$B/plan2/sandbox/_git"
  rm -rf "$B/plan2/sandbox/_git/hooks"
fi
cat > "$B/RESTORE.md" <<'EOF'
# slice2-build-backup-2: not for merge
Backup of the scratch workspace `plan2/` of the slice 2 replayable plan. Orphan branch, one commit per backup.
Restore: `git fetch origin slice2-build-backup-2 && git checkout FETCH_HEAD -- plan2`, copy `plan2/` to
`/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2`
(the scripts hardcode this path; otherwise rewrite the prefix with sed), then
`mv plan2/sandbox/_git plan2/sandbox/.git` (when present) and rebuild the venvs (`uv venv --python 3.12`).
Left out on purpose: venvs, caches, replay trees, files over 2 MB, the session transcript.
EOF
git add -A
if git diff --cached --quiet; then echo "backup: nothing changed"; exit 0; fi
FILES=$(git ls-files | wc -l)
git commit -q -m "backup: $LABEL ($(date -u +%Y-%m-%d\ %H:%M) UTC, $FILES files), not for merge

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01QgXebhj1oCZTL4QWZTMXfa"
for i in 1 2 3 4; do
  if git push -q origin "HEAD:refs/heads/$BR"; then break; fi
  echo "push failed, retry $i"; sleep $((i*5))
done
git ls-remote origin "refs/heads/$BR"
git rev-parse HEAD
