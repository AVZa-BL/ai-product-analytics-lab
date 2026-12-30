import json, os
P2 = os.environ['P2']
src = open(P2 + '/wf-fix-d.js').read()

def literal(name):
    i = src.index('const %s = ' % name) + len('const %s = ' % name)
    j = src.index('\n', i)
    return json.loads(src[i:j])

common = literal('COMMON')
def sub(old, new, count=None):
    global common
    n = common.count(old)
    assert n >= 1 and (count is None or n == count), (old[:50], n)
    common = common.replace(old, new)

sub("(4,210 tests when the run began;", "(4,486 tests when this run begins;", 1)
sub("about 4,210 tests", "about 4,486 tests", 1)
sub("An independent review of the whole assembled document (sixteen lenses, skeptics, a triage) found the defects below; you fix the ones of your group.",
    "A gather of six investigators over the plan text and the code (they ran the code), a fix run of three groups after it and an independent verifier found the defect below; you fix it.", 1)
sub("besides the 39 known", "besides the 40 known", 1)
sub("fixd-<group>", "r4cs4-<group>")
sub("item 25 or later", "item 25 (x) or later", 1)
i = common.index("The review's raw material")
j = common.index("copy a script to", i)
j2 = common.index("before you run it if it writes files", j)
k = common.index(").", j2) + 2
common = common[:i] + ("The raw material of this defect: " + P2 + "/work/r4cs-S2/ (the group that found it; gate_dip.py and the folder hole/ reproduce it), " + P2 + "/work/r4cs-verify/ (the verifier's before and after runs, after_nocohort_due.out shows six identical lines '4 FAIL; the onset is not located'), and " + P2 + "/work/r4c/ (the gather). Copy a script to " + P2 + "/work/r4cs4-<group>/ before you run it if it writes files).") + common[k:]
common += ("\nTHIS RUN: one group, S4, by one fixer; then an independent verifier. The plan text before this run is described in " + P2 + "/work/HANDOVER.md (last sections) and " + P2 + "/work/fixd-lead-notes.md; the scratch contract's last record is item 25 (w) (the group R4c-S: S1 a cohort that is not yet due, S2 the words of a `none` onset, S3 the header of report.py): do NOT edit " + P2 + "/contract/CONTRACT.md, report the sentence that must change under contract_changes. The sandbox as this run found it is saved in " + P2 + "/work/r4cs4-before/ (src, tests, pyproject.toml): never edit it; it is the reference of the verifier. A mutation tool under " + P2 + "/work/mut will run over the final tree later: do not run it and do not touch that folder. The scratch folder of your group is " + P2 + "/work/r4cs4-<group>/. final.json: you may edit ONLY spec_refinements, and only as your brief allows (exactly json.dumps(indent=1, ensure_ascii=False), no final newline, assert the round trip first, before-copy in " + P2 + "/work/patches/r4cs4-<group>/); if you add a refinement, the count in assembly/parts_close.py (the list R of refinements()) and in final.json must both become 29. The assembler's guards (counted amendments, the owner box of at most 1,100 words, the rule that no digit stands outside backticks in plan text) stay as they are. T34 and T35 are UNSAFE sections (never re-expand their templates; patch fenced bodies of blocks whose last quote the section is, and hand-edit prose in both the .md and the .tpl.md).")

fixed = src[src.index('const FIXED = ') + len('const FIXED = '):]
fixed = fixed[:fixed.index('\n')]

S4 = ("DEFECT (found by the S2 fixer, reproduced by the verifier of the last run): when a data check fails, for example `rows_complete`, the relation entries of the ledger are withheld: they have empty text and `withheld` True. `gates._onset_read` (gates.py about 777) reads an entry with empty text through its branch `if not onset.text[:1].isdigit()` as the onset `not_located`, so line 4 of EVERY event's gate line reads `FAIL; the onset is not located`, which is false (the onset was not read), while `gate.state` of the same event says `closed at condition 1: a data check failed`. `gates._scope_read` handles the same case correctly (`if moved is None or moved.withheld`: it returns the reading None, which `_event_gate` prints as `not read (<state>)`); the line for a head that is not beyond_all reads `not read (closed at condition 2 ...)`. Only the onset line is wrong.\n"
"REPRODUCE: read " + P2 + "/work/r4cs-S2/gate_dip.py and the folder " + P2 + "/work/r4cs-S2/hole (the case with the rows of Android before 2026-10-26 removed, which fails the check of rows); and " + P2 + "/work/r4cs-verify/after_nocohort_due.out (`grep -n '4 FAIL'` gives six identical lines under six events whose state reads `closed at condition 1: a data check failed`). Copy what you run to " + P2 + "/work/r4cs4-S4/ first.\n"
"FIX (the lead's suggestion; check it against the code and say what you found): treat a withheld onset like a missing one, `if onset is None or onset.withheld:` in `_onset_read`, so the reading is None and line 4 reads `not read (closed at condition 1: a data check failed)` like line 3. Find every way a relation entry `onset` can be withheld or absent (ledger.withhold, hypotheses.relation_of, tables) and say whether any of them is NOT a failed data check; then say what the `reason` of `_onset_read` (the second value, used in `gate.state` when condition 4 is the first to fail) should be in that case and keep the existing reason for `onset is None`. Check the same for the other relation readers of gates.py (`_scope_read`, the overlaps line, `in_window`, `lag_start`) and fix ONLY a reading that is false in the same way; list the others you read and found right.\n"
"TESTS FIRST: (1) one parametrized row in tests/test_gate_states.py (the file that pins the gate lines; read how it builds a ledger and how its rows for `not_located` at lines 217 and 219 are written) for an event whose onset entry is withheld with a failed data check: line 4 reads `not read (closed at condition 1: a data check failed)` (use the exact words the code prints; find them by running) and gate.state is unchanged; the test must FAIL before the fix and the not_located row must still pass; (2) if the project has an end-to-end row that runs a case with a failed data check through the gate line (grep tests, tests/replays, tests/data for 'closed at condition 1' and 'onset is not located'), change its expected text and say which; add NO second row that repeats the first. Find expected texts by running, not by guessing. Before the fix run the whole suite and every example that holds a failed data check, and say what you checked.\n"
"CONTRACT AND PLAN TEXT: grep the committed contract and design (" + P2 + "/base2/analyst-iv-diagnose/docs/design/), the scratch contract, assembly/ (parts_close.py, templates, data), final.json notes, the README (T37), the sections and the owner questions for the words `the onset is not located` and for any sentence that says line 4 reads them for an onset that was not read; correct each (UNSAFE sections: hand-edit prose in both .md and .tpl.md, patch only fenced bodies of blocks whose last quote the section is; T35 holds gates.py and test_gate_states.py last per section_state, say what it printed). If the committed contract or design says what line 4 reads for a withheld onset, follow it and report a conflict; if it is silent (as the lead believes, it gives the words to `not_located` only), add ONE refinement (Refinement 29, ONE entry in the list R of `refinements()` in assembly/parts_close.py at the END and the matching spec_refinements entry of final.json, both counts 29): 'The line 4 of an event whose onset is withheld' with the words printed and the reason; the entry's wording must hold no digit outside backticks. Report the sentence of CONTRACT.md 25 (l) that says the new words are never printed for a missing day (the lead edits it): it stays true for the words of `none`, but line 4 of such an event now reads `not read (...)`; say it exactly.\n"
"MUTATION CHECK: (a) remove the `withheld` clause again: the new row must fail; (b) make a withheld onset read as `none`: a row must fail; record both under T35 (work/T35/mutations.json, status/T35.result.json collected_tests and the Step 5 count and table of T35 by hand, because T35 is UNSAFE); say what T35's records read before and after. Whole suite, ruff check src tests (NOT ruff format), bash " + P2 + "/assemble.sh (needs the newest gate output to have passed: work/gate-L41.out does).")

VERIFY = ("YOU ARE THE VERIFIER (you did not write the change; the fixer's return is in the prompt below). You write nothing under " + P2 + "/sandbox2, " + P2 + "/sections, " + P2 + "/assembly, " + P2 + "/final.json or " + P2 + "/contract; your scratch is " + P2 + "/work/r4cs4-verify/ (use copies of src and tests there for anything that edits a file, such as re-running a mutation). Journal: " + P2 + "/status/r4cs4-verify.log. Check by running, one command at a time, reading 'echo exit $?':\n"
"(1) The diff: diff -ru " + P2 + "/work/r4cs4-before/src " + P2 + "/sandbox2/analyst-iv-diagnose/src (and tests, pyproject.toml): read every hunk; the change must be exactly what the fixer says (gates.py, tests/test_gate_states.py and what else it names) and nothing else; any other file is a problem. Say if a hunk is larger than needed.\n"
"(2) Whole suite and ruff in the sandbox (cd " + P2 + "/sandbox2/analyst-iv-diagnose; PYTEST_ADDOPTS='-p no:cacheprovider' RUFF_NO_CACHE=true .venv/bin/python -m pytest -q > file; the last line is the result; .venv/bin/python -m ruff check src tests); the expected number of tests is 4,486 plus the added rows. Do NOT run ruff format.\n"
"(3) Re-run the reproducers against the new tree and against " + P2 + "/work/r4cs4-before (PYTHONPATH there, the sandbox venv python): the case with a failed data check (hole, nocohort_due) must now print `not read (closed at condition 1: a data check failed)` in line 4 of every event and keep gate.state; the unedited base case (variant base of " + P2 + "/work/r4c/g2-chunk3/run_b.py, copy the folder first) and the dip-and-recover series must print reports byte-identical before and after (line 4 of an event that has an onset must not change); a case whose onset is `not_located` and a case whose onset is `none` (no data check fails) must still print their own words. Read one whole new report of a failed-check case as a user would: is any other line wrong or misleading for an event whose onset was not read?\n"
"(4) Re-run each mutation the fixer recorded (apply it to a COPY of the tree under " + P2 + "/work/r4cs4-verify/, never to the sandbox) and confirm the named test fails; try two more that the recorded tests might miss (for example: a withheld `in_window` or `lag_start` with an onset that is a date; the onset entry withheld while the data checks all passed) and say whether each is caught.\n"
"(5) Records and sections: status/T35.result.json and work/T35/mutations.json agree (the mutations lists identical), T35's Step 5 paragraph and narrative table are true, the sections quote the new text (python3 " + P2 + "/work/section_state.py with the environment of the checks, run for EVERY section: ALL=$(ls " + P2 + "/sections/T[0-9][0-9].md | sed 's#.*/##; s#\\.md##' | tr '\\n' ' '); the criterion is that no 'differs' line that is not SUPERSEDED is present), python3 tools/check_sections.py --latest-per-file sections/T*.md: 0 problems; stale_terms 0; check_final --contract 0/0; check_coverage 0/0; python3 work/check_modifies.py final.json sections: 0 problems; baseline2/venv/bin/python -I work/check_deps.py: at most 40 missing; tools/check_headers.py for the pairs gate.sh runs (none of the headers should have changed); python3 -I work/check_origin_lines.py /home/user/ai-product-analytics-lab " + P2 + "/sandbox2/analyst-iv-diagnose (22 ok, 0 bad). The environment of every plan tool: export PLAN_PROJECT=analyst-iv-diagnose PLAN_SANDBOX=" + P2 + "/sandbox2 PLAN_BASELINE=" + P2 + "/baseline3 PLAN_CONTRACT=" + P2 + "/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md PLAN_WORK=" + P2 + "/work PYTEST_ADDOPTS='-p no:cacheprovider' RUFF_NO_CACHE=true; cd " + P2 + ".\n"
"(6) Per-file test counts: collect (cd sandbox; PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$PWD/src .venv/bin/python -m pytest --collect-only -q -p no:cacheprovider | grep '::' | sed 's/::.*//' | sort | uniq -c) and compare with " + P2 + "/work/old34/counts_new7.txt (baseline2/venv/bin/python -I work/diff_counts.py old new): only the rows the fixer added may differ; every difference is explained.\n"
"(7) Plan text: bash " + P2 + "/assemble.sh twice (exit 0, lint PASS, identical sha256 prefix; the build re-measures when src or tests changed and reads the newest gate output, which still says 4,486; the hash of the last build was 5ed310a859b3c1df and will differ); read the installed text of every place the fixer changed; check that no digit stands outside backticks, that final.json spec_refinements has 28 entries (29 if the fixer added Refinement 29: then the count in parts_close.py agrees and the build prints it) and round-trips exactly, that the owner box is within its limit, and that no sentence says that line 4 reads `the onset is not located` for an onset that was not read (grep the installed plan for 'onset is not located' and read every hit).\n"
"Return problems with the exact place, what is wrong, and your evidence; verdict 'pass' only with no must_fix or should_fix problem. What you did not check goes under not_checked.")

VERDICT = {"type": "object", "properties": {"verdict": {"type": "string", "enum": ["pass", "problems"]}, "problems": {"type": "array", "items": {"type": "object", "properties": {"where": {"type": "string"}, "what": {"type": "string"}, "evidence": {"type": "string"}, "severity": {"type": "string", "enum": ["must_fix", "should_fix", "nit"]}}, "required": ["where", "what", "evidence", "severity"]}}, "checked": {"type": "array", "items": {"type": "string"}}, "not_checked": {"type": "array", "items": {"type": "string"}}, "assemble_hashes": {"type": "string"}, "suite_summary": {"type": "string"}}, "required": ["verdict", "problems", "checked", "not_checked", "assemble_hashes", "suite_summary"]}

def js(x):
    return json.dumps(x, ensure_ascii=True)

out = []
out.append("""export const meta = {
  name: 'r4c-s4-onset-line',
  description: 'Fix the false line 4 of an event gate when a data check failed and the onset entry is withheld (S4), test first, bring records, sections and plan text up to date, verify independently, repair',
  phases: [
    { title: 'Fix', detail: 'S4: line 4 of an event whose onset was not read' },
    { title: 'Verify', detail: 'independent check: diff, suite, reproducers, mutations, records, sections, build' },
    { title: 'Repair', detail: 'fix what the verifier found (up to two rounds)' },
  ],
}
""")
out.append("const COMMON = " + js(common))
out.append("const FIXED = " + fixed)
out.append("const VERDICT = " + js(VERDICT))
out.append("const VERIFY = " + js(VERIFY))
out.append("const GROUPS = " + js([
    {"group": "S4", "title": "Line 4 of an event gate does not say the onset is not located when the onset was not read", "brief": S4},
]))
out.append("""
phase('Fix')
const fixed = []
for (const g of GROUPS) {
  log('fix group ' + g.group + ': ' + g.title)
  const r = await agent(COMMON.split('<group>').join(g.group) + '\\n\\nYou are the fixer for group ' + g.group + ': "' + g.title + '". The lead\\'s brief for the group:\\n' + g.brief, { label: 'fix:' + g.group, phase: 'Fix', schema: FIXED })
  if (!r) { log('FIXER FAILED for ' + g.group); continue }
  fixed.push(r)
  log('group ' + g.group + ': green=' + r.green + ' red_confirmed=' + r.red_confirmed + ' assemble=' + r.assemble_exit + ' suite=' + r.suite_summary)
}
if (fixed.length < GROUPS.length) { return { fixed, failed: GROUPS.filter(g => !fixed.some(f => f.group === g.group)).map(g => g.group) } }

phase('Verify')
const summary = JSON.stringify(fixed.map(f => ({ group: f.group, findings: f.findings, tests: f.tests_added_or_changed, green: f.green, suite: f.suite_summary, mutations: f.mutations, files: f.files_changed, tasks: f.tasks_touched, sections: f.sections_regenerated, contract_changes: f.contract_changes, unverified: f.unverified, final_json_notes: f.final_json_notes, notes: f.notes_for_later_tasks })))
let v = await agent(COMMON.split('<group>').join('verify') + '\\n\\n' + VERIFY + '\\n\\nThe fixer returned:\\n' + summary, { label: 'verify:1', phase: 'Verify', schema: VERDICT })
const rounds = [v]
for (let i = 0; i < 2 && v && v.verdict !== 'pass' && v.problems.some(p => p.severity !== 'nit'); i++) {
  phase('Repair')
  const fix = await agent(COMMON.split('<group>').join('repair' + (i + 1)) + '\\n\\nYou are the REPAIRER (group repair' + (i + 1) + '). An independent verifier found these problems in the work of the fixer (its return follows); fix every must_fix and should_fix problem that is real (reproduce it first; if it is not real say so with evidence), keep the method of the brief (test first, whole suite, records, sections, plan text, assemble), and do not widen the change.\\nProblems:\\n' + JSON.stringify(v.problems) + '\\nFixer:\\n' + summary, { label: 'repair:' + (i + 1), phase: 'Repair', schema: FIXED })
  if (!fix) { log('REPAIRER FAILED'); break }
  rounds.push({ repair: fix })
  v = await agent(COMMON.split('<group>').join('verify' + (i + 2)) + '\\n\\n' + VERIFY + '\\n\\nThis is verification round ' + (i + 2) + '. The repairer says:\\n' + JSON.stringify({ findings: fix.findings, tests: fix.tests_added_or_changed, mutations: fix.mutations, files: fix.files_changed, sections: fix.sections_regenerated, unverified: fix.unverified }) + '\\nThe earlier problems were:\\n' + JSON.stringify(v.problems) + '\\nThe fixer returned:\\n' + summary, { label: 'verify:' + (i + 2), phase: 'Verify', schema: VERDICT })
  rounds.push(v)
}
return { fixed, rounds }
""")
open(P2 + '/wf-r4c-s4.js', 'w').write('\n'.join(out))
print('written', len('\n'.join(out)))
