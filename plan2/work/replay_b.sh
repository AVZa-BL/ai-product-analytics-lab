#!/usr/bin/env bash
# usage: replay_b.sh NAME ID [ID ...]
# Replay the given sections (in order) as a partial plan on main's base (base2) in a fresh directory, compare the
# tracked files with sandbox2, and write the plan with re-recorded outputs. Output: work/partial-NAME/{plan.md,log.txt,report.json,rewritten.md}.
# Needs the baseline venv python (the replay installs the project's own environment first). Run it in the background.
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
name="$1"; shift
out="$here/work/partial-$name"
mkdir -p "$out"
: > "$out/plan.md"
for id in "$@"; do
  test -s "$here/sections/$id.md" || { echo "no section for $id" >&2; exit 2; }
  cat "$here/sections/$id.md" >> "$out/plan.md"
  printf '\n' >> "$out/plan.md"
done
rm -rf "$out/root"
status=0
PLAN_PROJECT=analyst-iv-diagnose "$here/baseline2/venv/bin/python" "$here/tools/replay_plan.py" "$out/plan.md" \
  --repo "$here/base2" --root "$out/root" --compare "$here/sandbox2" --report "$out/report.json" \
  --rewrite "$out/rewritten.md" --dump-bash "$out/bash" > "$out/log.txt" 2>&1 || status=$?
echo "exit status $status; log: $out/log.txt"
tail -8 "$out/log.txt"
exit "$status"
