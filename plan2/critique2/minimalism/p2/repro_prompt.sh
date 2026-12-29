#!/bin/bash
# MIN-04: eight prose fragments of the system prompt (draft.py) are changed in a copy (mprompt.json).
# 1) the two prompt tests catch it; 2) the other 65 test files pass.
H=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/minimalism/p2
rm -rf "$H/D"; mkdir "$H/D"; (cd "$H/../copy" && tar cf - --exclude=__pycache__ analyst-iv-diagnose) | (cd "$H/D" && tar xf -)
rm -f "$H/rprompt_pair.json" "$H/rprompt_rest.json"
python3 "$H/harness.py" "$H/D/analyst-iv-diagnose" "$H/mprompt.json" "$(cat $H/prompt_pair.files)" "$H/rprompt_pair.json"
python3 "$H/harness.py" "$H/D/analyst-iv-diagnose" "$H/mprompt.json" "$(cat $H/prompt_rest.files)" "$H/rprompt_rest.json"
