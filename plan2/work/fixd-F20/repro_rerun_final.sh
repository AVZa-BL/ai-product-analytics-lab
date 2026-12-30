#!/bin/bash
# Reproduces: T38's run() lets a failed run's name be reused (its NAME.stderr.txt is overwritten),
# and Step 4's fixed name list does not read a rerun under a new name. Uses a replay that has no
# draft answer, so the run fails with status 4 and writes no result folder. Read-only on the project.
C=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixd-F20
S=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose; export PATH="$S/.venv/bin:$PATH"
live=$(mktemp -d "$C/live.XXXX"); cd "$S"
python tests/case/make_files.py "$live/case" > /dev/null
cat > "$live/short.json" <<'J'
{"mapping": {"quotes": []}, "draft": []}
J
run() {
  name=$1 brief=$2; shift 2
  analyst-iv-diagnose diagnose --header "$live/case/header.md" --brief "$brief" \
    --breakdown "$live/case/breakdown.csv" --changelog "$live/case/changelog.csv" "$@" \
    --model claude-opus-5-5 --out "$live/out/$name" 2>&1 | tee "$live/$name.stderr.txt" > /dev/null
  echo "$name exit ${PIPESTATUS[0]} $(date -u +%F)" | tee -a "$live/runs.txt" > /dev/null
}
run case "$live/case/brief.md" --replay "$live/short.json"
echo "first record: $(tail -1 "$live/case.stderr.txt" | cut -c1-90)"
echo "stderr lines after run 1: $(wc -l < "$live/case.stderr.txt")"
printf 'overwritten marker\n' > "$live/case.stderr.txt"
run case "$live/case/brief.md" --replay "$live/short.json"
echo "runs.txt:"; cat "$live/runs.txt"
echo "case.stderr.txt now holds: $(head -1 "$live/case.stderr.txt" | cut -c1-90)   (the marker is gone: the second run overwrote it)"
rm -rf "$live"
