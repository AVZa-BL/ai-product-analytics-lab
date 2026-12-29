#!/usr/bin/env bash
# Throw-away driver of the foundation test (deleted afterwards). Runs build_parts.py from a COPY of assembly/.
set -u
P2=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2
export PLAN_P2=$P2 PLAN_PROJECT=analyst-iv-diagnose PLAN_SANDBOX=$P2/sandbox2 PLAN_BASELINE=$P2/baseline3
export PLAN_CONTRACT=$P2/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md PLAN_WORK=$P2/work
export PYTEST_ADDOPTS='-p no:cacheprovider' RUFF_NO_CACHE=true PYTHONDONTWRITEBYTECODE=1
C=$P2/work/assemble2/stubtest
rm -rf "$C"; cp -r "$P2/assembly" "$C"; rm -rf "$C/generated"/* "$C/installed" "$C/data/owner_questions.json" "$C/data/review.json" "$C/__pycache__"
run() { echo; echo "### $1"; shift; python3 "$C/build_parts.py" "$@"; echo "exit $?"; }

# stub modules: every part is a heading and one sentence; the front one uses a template and a standard number
FRONT='10-goal 12-for-the-owner 14-architecture-stack 20-environment 22-executor 24-glossary 30-index 40-how-to-review'
CLOSE='60-evidence 61-mutation-table 70-decisions 72-refinements 80-not-verified 80-not-verified-tasks 90-owner-questions'
mk() { # file, stems...
  f=$1; shift
  { echo 'def _part(stem):'
    echo '    def f(ctx):'
    echo '        return f"## Stub {stem}\n\nThe stub of part {stem} says nothing.\n\n\n"'
    echo '    return f'
    echo -n 'PARTS = {'; for s in "$@"; do echo -n "'$s': _part('$s'), "; done; echo '}'; } > "$f"
}
mk "$C/parts_front.py" $FRONT
mk "$C/parts_close.py" $CLOSE

mv "$C/parts_close.py" "$C/parts_close.py.hold"
run "A. (strict, parts_close.py missing)"
run "A2. (--partial, parts_close.py missing)" --partial
ls "$C/generated"; rm -f "$C"/generated/*; mv "$C/parts_close.py.hold" "$C/parts_close.py"

# B. an extra stem, and 00-title
mk "$C/parts_front.py" $FRONT 99-extra 00-title
run "B. extra stems 99-extra and 00-title"
mk "$C/parts_front.py" $FRONT

# C. a missing stem
mk "$C/parts_close.py" 60-evidence 61-mutation-table 70-decisions 72-refinements 80-not-verified 80-not-verified-tasks
run "C. 90-owner-questions has no function"
mk "$C/parts_close.py" $CLOSE

# D. one stem in both modules
mk "$C/parts_close.py" $CLOSE 10-goal
run "D. 10-goal defined twice"
mk "$C/parts_close.py" $CLOSE

# E/F/G. a part that raises, one with a scratch path and a placeholder, one with process wording and contract 14
cat >> "$C/parts_front.py" <<'EOF'

def _boom(ctx):
    raise KeyError("a record that is not there")

def _scratch(ctx):
    return "## Goal\n\nSee /tmp/x/file.py and TODO here.\n"

def _prose(ctx):
    return "## Goal\n\nThe lead and the integrator agree; contract 14 says so.\n"

PARTS['10-goal'] = _boom
PARTS['12-for-the-owner'] = _scratch
PARTS['14-architecture-stack'] = _prose
EOF
run "E/F/G. a part that raises, one with a scratch path and TODO, one with process wording and 'contract 14'"
mk "$C/parts_front.py" $FRONT

# H. a template that no part uses
printf '## Unused\n\nA template with {{x}}.\n' > "$C/templates/unused.md"
run "H. unused template"
rm "$C/templates/unused.md"

# I. the complete set, with a template, a standard number and an own number; twice (idempotent)
printf '## Goal\n\nThe plan has {{tasks}} tasks, the cut line is after {{cut}} and {{mine}} is mine.\n' > "$C/templates/stub-goal.md"
cat >> "$C/parts_front.py" <<'EOF'

def _goal(ctx):
    return ctx.fill('stub-goal', {'tasks': ctx.n('tasks_total'), 'cut': ctx.n('cut_task'),
                                  'mine': ctx.num('my_number', 7, 'typed in the stub, for the test')})

PARTS['10-goal'] = _goal
EOF
run "I. complete set (strict)"
sha1=$(cat "$C"/generated/*.md | sha256sum | cut -c1-16)
run "I2. second run"
sha2=$(cat "$C"/generated/*.md | sha256sum | cut -c1-16)
echo "generated parts sha256 first=$sha1 second=$sha2"
echo "--- 10-goal.md"; cat "$C/generated/10-goal.md"
echo "--- final bytes of every part (must all be one newline: 0a, and not 0a0a):"
for f in "$C"/generated/*.md; do printf '%s ' "$(basename "$f")"; tail -c 2 "$f" | od -An -tx1; done
echo "--- numbers.json"; cat "$C/generated/numbers.json"

# J. a stale part is removed; review.json makes 62-review expected
echo stale > "$C/generated/zz-old.md"
run "N. stale generated/zz-old.md is removed"; ls "$C/generated" | tr '\n' ' '; echo
echo '{}' > "$C/data/review.json"
run "J1. review.json exists, 62-review has no function"
cat >> "$C/parts_close.py" <<'EOF'

PARTS['62-review'] = lambda ctx: "## Review\n\nA stub.\n"
EOF
run "J2. review.json exists, 62-review has a function"; ls "$C/generated" | tr '\n' ' '; echo
rm "$C/data/review.json"
run "J3. review.json removed again: 62-review is skipped and its old file removed"; ls "$C/generated" | tr '\n' ' '; echo

# K. owner questions: a heading that 90-owner-questions does not hold
cat > "$C/data/owner_questions.json" <<'EOF'
[{"id": "Q1", "heading": "Q1. Which option?", "summary": "s", "status": "open", "answer": null, "recommended": "A",
  "options": [{"label": "A", "effect": "a"}, {"label": "B", "effect": "b"}], "affects": ["T25"], "source": "stub"}]
EOF
run "K1. Q1 has no heading in 90-owner-questions"
cat >> "$C/parts_close.py" <<'EOF'

PARTS['90-owner-questions'] = lambda ctx: "## Decisions for the owner\n\n### Q1. Which option?\n\nText.\n"
EOF
run "K2. Q1 heading present"

# L. the machinery refuses a bad argument
run "L. unknown argument" --nope
rm -rf "$C"
echo; echo "copy deleted: $(ls -d "$C" 2>&1)"
