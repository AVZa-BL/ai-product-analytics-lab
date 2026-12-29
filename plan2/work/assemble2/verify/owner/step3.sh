live="$1"
files_b=(--players "$live/case/players.csv" --retention "$live/case/retention.csv")

run() {  # run NAME BRIEF [flags of the other inputs]
  name=$1 brief=$2
  shift 2
  analyst-iv-diagnose diagnose --header "$live/case/header.md" --brief "$brief" \
    --breakdown "$live/case/breakdown.csv" --changelog "$live/case/changelog.csv" "$@" \
    --model claude-opus-5-5 --out "$live/out/$name" 2>&1 | tee "$live/$name.stderr.txt"
  echo "$name exit ${PIPESTATUS[0]} $(date -u +%F)" | tee -a "$live/runs.txt"
}

run case "$live/case/brief.md" "${files_b[@]}"
run six-weeks "$live/case/brief.md" --retention "$live/case/retention6w.csv"
