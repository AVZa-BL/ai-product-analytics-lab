#!/usr/bin/env bash
P2=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2
R=$P2/work/fixd-F2/mut/run.sh
B=$P2/work/fixd-F2/before/analyst-iv-diagnose
SEEDS_NEW="tests/test_gate_seeds.py"
SEEDS_OLD="tests/test_gate_seeds.py tests/test_gate_seeds_retention.py"
both() { # label rel old new newtests oldtests
  echo "######## $1"
  $R "new: $1" "$2" "$3" "$4" $5
  WD=$B $R "old: $1" "$2" "$3" "$4" $6
}
V=verify_reasons.py
both "order: never refuses" $V "if not discharged:" "if False:" "$SEEDS_NEW" "$SEEDS_OLD"
both "order: any cause kind discharges" $V "            and other.cause_kind == rival.cause_kind
" "" "$SEEDS_NEW" "$SEEDS_OLD"
both "order: another segment's investigation discharges" $V "            and other.segment == gate.scope
" "" "$SEEDS_NEW" "$SEEDS_OLD"
both "order: only a rival that fits must be investigated" $V 'if rival.fit.state == "does_not_fit":
            continue' 'if rival.fit.state != "fits":
            continue' "$SEEDS_NEW" "$SEEDS_OLD"
both "order: a rival that fits is skipped" $V 'if rival.fit.state == "does_not_fit":
            continue' 'if rival.fit.state in ("does_not_fit", "fits"):
            continue' "$SEEDS_NEW" "$SEEDS_OLD"
both "order: a source that the rival does not list discharges" $V 'and other.check in reads' 'and other.check.startswith("read_source")' "$SEEDS_NEW" "$SEEDS_OLD"
M="holds any of these words: {', '.join(ACT_MARKERS)}"
both "prompt leaves out the markers" draft.py "$M" "holds any of these words: {', '.join(())}" "tests/test_reasons_step5.py -k prompt" "tests/test_reasons_step5.py -k prompt"
both "prompt leaves out the last marker" draft.py "$M" "holds any of these words: {', '.join(ACT_MARKERS[:-1])}" "tests/test_reasons_step5.py -k prompt" "tests/test_reasons_step5.py -k prompt"
both "prompt leaves out the first marker" draft.py "$M" "holds any of these words: {', '.join(ACT_MARKERS[1:])}" "tests/test_reasons_step5.py -k prompt" "tests/test_reasons_step5.py -k prompt"
FG=figures.py
CH="tests/test_figures.py -k character_reference"
both "figures: the decimal fallback is left out" $FG "        return html.unescape(_DECIMAL_REFERENCE.sub(_within_the_limit, text))" "        return text" "$CH" "$CH"
both "figures: a long decimal reference is not folded to U+FFFD but kept" $FG 'return "\ufffd" if len(digits) > 7 else' 'return found[0] if len(digits) > 7 else' "$CH" "$CH"
