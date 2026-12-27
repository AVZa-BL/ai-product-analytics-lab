#!/usr/bin/env bash
# usage: replay_partial_private.sh NAME PRIVATE_ROOT ID[=SECTION_FILE] [ID[=SECTION_FILE] ...]
# Like replay_partial.sh, for a revision made in a private copy: the sections are taken from the live folder
# unless an id is given as ID=PATH (then that file is the section), and the replayed tree is compared with the
# PRIVATE sandbox (PRIVATE_ROOT/sandbox), never with the live one (other writers keep changing it).
# The sections are copied first, so that a section that another process rewrites while the replay runs
# cannot change the plan under the replay. Output: work/partial-NAME/{plan.md,log.txt,report.json}.
# Run it in the background (the replay installs the environment first, about 8 minutes for 14 tasks).
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
name="$1"; priv="$2"; shift 2
out="$here/work/partial-$name"
mkdir -p "$out"
: > "$out/plan.md"
for spec in "$@"; do
  id="${spec%%=*}"
  file="$here/sections/$id.md"
  if [ "$spec" != "$id" ]; then file="${spec#*=}"; fi
  test -s "$file" || { echo "no section for $id ($file)" >&2; exit 2; }
  cat "$file" >> "$out/plan.md"
  printf '\n' >> "$out/plan.md"
done
# the replay compares the files that the plan patches in the repository (.github/workflows/ci.yml) too: the private
# sandbox holds only the project and the slice 1 link, so it gets a link to the live sandbox's .github (T00's patch is never revised)
test -e "$priv/sandbox/.github" || ln -s "$here/sandbox/.github" "$priv/sandbox/.github"
rm -rf "$out/root"
status=0
PLAN_PROJECT=analyst-iv-diagnose python3 "$here/tools/replay_plan.py" "$out/plan.md" \
  --repo "$here/base" --root "$out/root" --compare "$priv/sandbox" --report "$out/report.json" > "$out/log.txt" 2>&1 || status=$?
echo "exit status $status; log: $out/log.txt"
tail -6 "$out/log.txt"
exit "$status"
