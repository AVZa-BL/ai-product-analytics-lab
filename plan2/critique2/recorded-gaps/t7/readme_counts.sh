#!/bin/bash
# Compares the numbers in the built README with the tree. Usage: readme_counts.sh   (read-only)
. "$(dirname "$0")/../env.sh"
cd "$C/copy"
echo "README says:"; grep -n -o '[0-9,]* tests pass\|holds [0-9]* rows, [0-9]* that must pass and [0-9]* that must be refused' "$S/README.md"
echo "tree has:"; $PY -m pytest --collect-only -q -p no:cacheprovider 2>/dev/null | tail -1
grep -n '"pass"\|"fail"' tests/test_completeness.py | head -2
