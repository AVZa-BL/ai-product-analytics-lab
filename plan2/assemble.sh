#!/usr/bin/env bash
# Rebuild the plan document from the task sections and the parts in assembly/.
#
# Usage: assemble.sh [--repo]. No other argument; idempotent (the same inputs give the same bytes). The sections
# arrive byte for byte (cat): they are never retyped or edited here. A fix to a section is made in its template
# (sections/Tnn.tpl.md), the section is expanded again with tools/embed.py, and this script is run again. One part
# is written by hand and assembled as it is (assembly/parts/00-title.md); every other part is made by
# assembly/build_parts.py into assembly/generated/ first, from final.json, the writers' reports, the integrator's
# report, the sections, the sandbox tree and the templates of assembly/templates/ (hand-written text with {{name}}
# marks that the script fills from the build, so that no number of the prose is typed).
#
# The document is installed only when it passes four checks: no scratch or absolute path, every quoted file
# block equal to the file in the sandbox, the replay tool's lint (no placeholder, a commit block in every
# task) and the document lint (assembly/lint_document.py).
#
# By default it is installed under assembly/installed/ and nothing is written into the repository. With --repo it
# is installed there too (the repository path below); that is the last step of the job and a decision of the lead.
#
# Never edit the installed document by hand: change a section template, a template, a part or the data and
# run this script again.
set -euo pipefail

to_repo=0
case "$#:${1:-}" in
  0:) ;;
  1:--repo) to_repo=1 ;;
  *) echo "usage: assemble.sh [--repo]" >&2; exit 2 ;;
esac

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo=/home/user/ai-product-analytics-lab
name=2026-12-03-analyst-iv-diagnose-replayable-plan.md
out="$here/assembly/installed/$name"
repo_out="$repo/analyst-iv-diagnose/docs/plans/$name"
build="$here/assembly/plan.build.md"
# The environment of the plan tools (a forgotten export gives false problems); a value already exported wins.
: "${PLAN_SANDBOX:=$here/sandbox2}"
: "${PLAN_BASELINE:=$here/baseline3}"
: "${PLAN_CONTRACT:=$here/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md}"
: "${PLAN_WORK:=$here/work}"
export PLAN_PROJECT=analyst-iv-diagnose PLAN_SANDBOX PLAN_BASELINE PLAN_CONTRACT PLAN_WORK PLAN_P2="$here"
export PYTHONDONTWRITEBYTECODE=1

python3 "$here/assembly/build_parts.py"

mapfile -t ids < <(python3 -c "import json; print(*[t['id'] for t in json.load(open('$here/final.json'))['tasks']], sep='\n')")

parts=(
  "$here/assembly/parts/00-title.md"
  "$here/assembly/generated/10-goal.md"
  "$here/assembly/generated/12-for-the-owner.md"
  "$here/assembly/generated/14-architecture-stack.md"
  "$here/assembly/generated/20-environment.md"
  "$here/assembly/generated/22-executor.md"
  "$here/assembly/generated/24-glossary.md"
  "$here/assembly/generated/30-index.md"
  "$here/assembly/generated/40-how-to-review.md"
)
for id in "${ids[@]}"; do
  parts+=("$here/sections/$id.md")
done
parts+=(
  "$here/assembly/generated/60-evidence.md"
  "$here/assembly/generated/61-mutation-table.md"
)
# the review part exists once the plan has been reviewed (assembly/data/review.json)
if [ -f "$here/assembly/generated/62-review.md" ]; then
  parts+=("$here/assembly/generated/62-review.md")
fi
parts+=(
  "$here/assembly/generated/70-decisions.md"
  "$here/assembly/generated/72-refinements.md"
  "$here/assembly/generated/80-not-verified.md"
  "$here/assembly/generated/80-not-verified-tasks.md"
  "$here/assembly/generated/90-owner-questions.md"
)

# Every part must end with exactly one newline; one blank line is put between parts.
for f in "${parts[@]}"; do
  [ -f "$f" ] || { echo "assemble: missing part: $f" >&2; exit 1; }
  [ "$(tail -c 1 "$f" | od -An -c | tr -d ' ')" = '\n' ] || { echo "assemble: no final newline: $f" >&2; exit 1; }
done
{
  first=1
  for f in "${parts[@]}"; do
    if [ "$first" -eq 0 ]; then printf '\n'; fi
    first=0
    cat "$f"
  done
} > "$build"

# Check 1: nothing of the planning workspace or of this machine may be named in the document.
if grep -nE '/tmp/|scratchpad|/home/user|/root/|/Users/|claude-0|plan2/|sandbox/analyst-iv|sandbox[0-9]|baseline[0-9]|\bbase[0-9]/|\.ccr|\bwf[-_][a-z0-9]' "$build"; then
  echo "assemble: scratch or absolute paths in the document (lines above); fix the template of the section that holds them, expand it again and run this script again" >&2
  exit 1
fi

# Check 2: every quoted file block equals the file in the sandbox (the latest quote of a file wins).
python3 "$here/tools/check_sections.py" --latest-per-file "$build"

# Check 3: the replay tool's lint (scratch paths, placeholders, a commit block in every task).
python3 "$here/tools/replay_plan.py" --only-lint "$build"

# Check 4: the structure of the task sections, the wording of the prose and the front matter.
python3 "$here/assembly/lint_document.py" "$build"

install -D -m 0644 "$build" "$out"
echo "assemble: wrote assembly/installed/$name ($(wc -c < "$out") bytes, $(wc -l < "$out") lines, sha256 $(sha256sum "$out" | cut -c1-16))"
if [ "$to_repo" -eq 1 ]; then
  install -D -m 0644 "$build" "$repo_out"
  echo "assemble: also installed analyst-iv-diagnose/docs/plans/$name in the repository"
fi
