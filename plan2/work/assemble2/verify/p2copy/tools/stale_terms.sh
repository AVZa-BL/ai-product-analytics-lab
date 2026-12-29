#!/usr/bin/env bash
# Terms of the heavy base and of the old process that must not stand in a section. usage: stale_terms.sh SECTIONS_DIR
# Prints each hit (file:line:text) and "stale_terms: N hits". Exit 0 when there are none.
dir="${1:-sections}"
pat='copy-drift|copy drift|test_copy_drift|<!-- copy:|@@COPY|slice 2.s copies of|\*Mutation evidence\*|ProposerResponse|ReplayCall|python-docx|lxml|Feedback\(|usage_tokens|token count of the call'
n=$(grep -nE "$pat" "$dir"/T*.md | grep -v 'python-docx and lxml are not used' | tee /dev/stderr | wc -l)
echo "stale_terms: $n hits"
[ "$n" -eq 0 ]
