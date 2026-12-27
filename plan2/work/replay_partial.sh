#!/usr/bin/env bash
# usage: replay_partial.sh NAME ID [ID ...]
# Replay the sections of the given tasks (in the order given) as a partial plan in a fresh copy of the base
# repository, comparing the tracked files with the sandbox. Output: work/partial-NAME/{plan.md,log.txt,report.json}.
# Run it in the background for more than a few tasks (the replay installs the environment first).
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
PLAN_PROJECT=analyst-iv-diagnose python3 "$here/tools/replay_plan.py" "$out/plan.md" \
  --repo "$here/base" --root "$out/root" --compare "$here/sandbox" --report "$out/report.json" > "$out/log.txt" 2>&1 || status=$?
echo "exit status $status; log: $out/log.txt"
tail -6 "$out/log.txt"
exit "$status"
