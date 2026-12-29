#!/usr/bin/env bash
P2=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2
R=$P2/work/fixd-F2/mut/run.sh
B=$P2/work/fixd-F2/before/analyst-iv-diagnose
OLD="tests/test_reader_table.py tests/test_breakdown.py tests/test_changelog.py tests/test_players.py tests/test_retention_reader.py"
one() {  # label rel old new
  echo "######## $1"
  $R "new: $1" "$2" "$3" "$4" tests/test_reader_cap.py
  WD=$B $R "old: $1" "$2" "$3" "$4" $OLD
}
for v in "+ 1" "- 1"; do
  one "breakdown keeps cap $v" readers/breakdown.py "if found <= _MAX_PROBLEMS:" "if found <= _MAX_PROBLEMS $v:"
  one "changelog keeps cap $v" readers/changelog.py "if found <= _MAX_PROBLEMS:" "if found <= _MAX_PROBLEMS $v:"
  one "players keeps cap $v" readers/players.py "if found <= _MAX_PROBLEMS:" "if found <= _MAX_PROBLEMS $v:"
  one "retention keeps cap $v" readers/retention.py "failures[: _MAX_PROBLEMS - len(problems)]" "failures[: _MAX_PROBLEMS $v - len(problems)]"
  one "table keeps cap $v" readers/table.py "if len(problems) < _MAX_PROBLEMS:" "if len(problems) < _MAX_PROBLEMS $v:"
done
one "breakdown keeps all" readers/breakdown.py "if found <= _MAX_PROBLEMS:" "if True:"
one "changelog keeps all" readers/changelog.py "if found <= _MAX_PROBLEMS:" "if True:"
one "players keeps all" readers/players.py "if found <= _MAX_PROBLEMS:" "if True:"
one "retention keeps all" readers/retention.py "failures[: _MAX_PROBLEMS - len(problems)]" "failures"
one "table keeps all" readers/table.py "if len(problems) < _MAX_PROBLEMS:" "if True:"
