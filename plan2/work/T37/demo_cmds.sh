case="$(mktemp -d)"
python tests/case/make_files.py "$case"
analyst-iv-diagnose diagnose --header "$case/header.md" --breakdown "$case/breakdown.csv" \
  --changelog "$case/changelog.csv" --no-model --out "$case/out"
