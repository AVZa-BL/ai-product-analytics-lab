import json, os, re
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

sub("(4,210 tests when the run began;", "(4,481 tests when this run begins;", 1)
sub("about 4,210 tests", "about 4,481 tests", 1)
sub("An independent review of the whole assembled document (sixteen lenses, skeptics, a triage) found the defects below; you fix the ones of your group.",
    "A gather of six investigators over the plan text and the code (they ran the code) found the defects below; the lead reproduced the first one; you fix the ones of your group.", 1)
sub("besides the 39 known", "besides the 40 known", 1)
sub("fixd-<group>", "r4cs-<group>")
sub("item 25 or later", "item 25 (w) or later", 1)
i = common.index("The review's raw material")
j = common.index("copy a script to", i)
j2 = common.index("before you run it if it writes files", j)
k = common.index(").", j2) + 2
common = common[:i] + ("The gather's raw material: " + P2 + "/work/r4c/ (text/reports_all.json holds every candidate with the paths of its reproducers and what the investigators ran; their scripts and saved outputs are under g1-chunk2, g2-chunk3, g3-chunk4-and-f3, g4-chunks5-7, g5-review and synth; they were written against the tree as it stands now, but read a script first: it may hold a path of its own copy, and copy it to " + P2 + "/work/r4cs-<group>/ before you run it if it writes files).") + common[k:]
common += ("\nTHIS RUN: three groups S1, S2 and S3 run one after another, each by its own fixer; you are the fixer of one group. The plan text before this run is described in " + P2 + "/work/fixd-lead-notes.md (last section: 'R4c text run'); the scratch contract's last record is item 25 (v): do NOT edit " + P2 + "/contract/CONTRACT.md, report the sentence that must change under contract_changes. The sandbox as this run found it is saved in " + P2 + "/work/r4cs-before/ (src, tests, pyproject.toml): never edit it; it is the reference of the verifier. A mutation tool is being built under " + P2 + "/work/mut by another step and will run over the final tree later: do not run it and do not touch that folder. The scratch folder of your group is " + P2 + "/work/r4cs-<group>/. final.json: you may edit ONLY the spec_refinements entry that your brief names (exactly json.dumps(indent=1, ensure_ascii=False), no final newline, assert the round trip first, before-copy in " + P2 + "/work/patches/r4cs-<group>/); the count of spec_refinements stays 28. The assembler's guards (counted amendments, the owner box of at most 1,100 words, the rule that no digit stands outside backticks in plan text) stay as they are.")

fixed = src[src.index('const FIXED = ') + len('const FIXED = '):]
fixed = fixed[:fixed.index('\n')]

S1 = ("DEFECT (the lead reproduced it): a retention export taken before a cohort's cell is due, that leaves the cohort's rows out, fails the check 'parts sum to total' and withholds every figure of the run.\n"
"REPRODUCE: copy the folder " + P2 + "/work/r4c/synth/g2w to " + P2 + "/work/r4cs-S1/g2w; read " + P2 + "/work/r4c/g2-chunk3/run_b.py; from the sandbox root with PYTHONPATH=src run the sandbox venv python on it with the copied folder and the variant name nocohort_notdue (it removes the rows of cohort 2026-11-29 from retention.csv and sets as_of 2026-11-30 in header.md; the case's own as_of is 2026-12-01; it writes under <folder>/v/). Wrong output: 'parts sum to total | failed | no row for 2026-11-29 D1 all' in the data checks and 'withheld (check failed: parts sum to total)' in every cell of 'What moved' (saved: " + P2 + "/work/r4c/synth/nd.out lines 48-49 and 85); 'missing or duplicate rows' passes on the same file. The variant nocohort_due (removes 2026-11-27, the case's own as_of) must keep failing the sum with 'no row for 2026-11-27 D1 all'.\n"
"WHY IT IS A DEFECT: the plan's own rule reads a cohort with no row as a blank cell, 'not yet observable while the cohort is not due' (contract 4.6 cell states, CONTRACT.md item 19 (b), the last clause of Refinement 20 in assembly/parts_close.py, the entry 'A window that the table does not reach, and a cohort with no row'); `cell_state` and the partial-window check already read it so. Only `cohorts._View.first_absent` and `segment_sum` (cohorts.py about 455 to 493) name such a cohort as an absent row and fail the sum, and `quality._segment_sums` (quality.py about 547) prints it.\n"
"FIX: a cohort whose blank cell at that age is not_yet_observable by `cell_state(cell, header, header.as_of)` is not an absent row; `segment_sum` then takes that cohort as unread, as it already does for the older pair. Read how `quality._segment_sums`, `computed_table` and the gates treat a `segment_sum` of None and say in your return what state the check has for a not-due cohort and why; follow the existing handling of None and do not invent a state. A cohort that is DUE and has no row still fails.\n"
"TESTS FIRST: (1) a row in the parametrized tests of tests/test_cohorts.py (last quoted by T33, like cohorts.py) for `first_absent`, `segment_sum` and `absent_row`: one cohort absent and not due is not named, one absent and due is named; (2) one row in tests/test_retention_pipeline.py (last quoted by T34): the case with the cohort of 2026-11-29 left out and as_of 2026-11-30, compared with the same file where the row is present and as_of 2026-11-30: the report must be identical except for lines that name the missing cohort; and the due variant still fails. Find the expected figures by running, not by guessing. BEFORE the fix run the whole suite and every retention example the project holds (tests/data, tests/replays, the end-to-end tests) and say what you checked: a looser check must not let a hole through, so also try a cohort that is not due AND whose neighbour is due and absent (must fail).\n"
"MUTATION CHECK: (a) make `first_absent` ignore the cell state again: the not-due rows must fail; (b) make it skip every absent cohort: the due rows must fail; record both under the task whose section quotes cohorts.py last (T33: work/T33/mutations.json, status/T33.result.json, and the MUTATIONS paragraph of its section; T33 is safe to re-expand: run section_state first and say what it printed).\n"
"PLAN TEXT: add one clause to Refinement 20: in assembly/parts_close.py (the tuple 'A window that the table does not reach, and a cohort with no row') and the matching spec_refinements entry of final.json (index 19: plan_wording and, if it repeats the sentence, issue): `parts_sum_to_total` names the row that is not there unless the cohort is not yet due. Grep the sections, the README (T37), the assembly templates and the owner questions for any sentence that says a missing cohort fails the sum without that exception, and change it (UNSAFE sections: hand-edit the prose in both .md and .tpl.md, patch only fenced bodies of blocks whose last quote the section is). T34 holds the pipeline test and is UNSAFE: patch only the fenced body of tests/test_retention_pipeline.py in the section where it is last quoted.")

S2 = ("DEFECT: `gates._NO_ONSET` (gates.py about 259 to 262) reads 'no onset was found: the series does not move in the headline's direction on any day of the pair'. That is false for a series that moves in the headline's direction on some days and then recovers: `find_onset` returns onset 'none' for it too.\n"
"REPRODUCE: " + P2 + "/work/r4c/g5-review/onset_try.py (read it; a three-day fall then a recovery gives onset none with 14 days checked) and the gather's run of Android 803 on 2026-11-25 against about 1,570 to 1,610 before: the gate line prints those words (find the run under " + P2 + "/work/r4c/g2-chunk3 or g5-review, or build your own). What 'none' means in the code: read `find_onset` (the module that defines OnsetResult: grep) and write the true rule from the code. The gather's reading, to be verified and corrected if the code says otherwise: no day of the pair starts a run that stays beyond its weekday's baseline to the end of the current window.\n"
"FIX: new words in the one place `gates._NO_ONSET`, true for the rule, one clause, short; keep the contract's words 'the onset is not located' for not_located. Check whether the gate line's words can reach a model prompt (where the gate text is shown to the model, and whether it is fenced) and whether the verify rules (verify_claims, verify_binding, verify_reasons) treat any word of the new sentence; say what you found. A word that a file wrote must not reach the prompt outside a fence.\n"
"TEST FIRST: the constant NO_ONSET in tests/test_gate_states.py (and every other test or case-report assertion that spells the words: grep tests, src, sections, README, templates) changes to the new words and fails; then the code. Add a test row ONLY if no test pins the words for an onset that is none on a series that dips and recovers (one parametrized row is enough); otherwise change the words only.\n"
"PLAN TEXT: the words are printed in Refinement 19 ('The words of condition 4 for an onset that is `none`' in assembly/parts_close.py about 1372 to 1380) and in final.json spec_refinements entry index 18 (plan_wording and issue): change both. The sections that quote gates.py or test_gate_states.py (T35 holds the words per grep; T28 and T38 may; use section_state to find the sections that are the LAST quote of each block): patch fenced bodies, hand-edit prose in both .md and .tpl.md, and quote the README (T37) if it holds the words. Report under contract_changes the sentence of CONTRACT.md 25 (l) that holds the old words; the lead edits it.\n"
"MUTATION CHECK: change the words in the code by one character: the test must fail; record it under the task whose section quotes gates.py last (work/<task>/mutations.json, status/<task>.result.json and the MUTATIONS paragraph if that task is safe to re-expand; an unsafe section gets the paragraph by hand). Whole suite, ruff, assemble.")

S3 = ("DEFECT: the header comment of src/analyst_iv_diagnose/report.py (its 'Left out here' sentence) says that, of the 53 left-out definitions of slice 1's report.py, ten are in tables.py and 'the others are the readout of an A/B test: Referee's verdict, its effect notes, the ship wording and the counts, which no module here holds'. The gather found this false: the left-out definitions include slice 1's figure-aware cut of a cited line (_around, _held, _passages and the long _CUT note), _digest and _hidden.\n"
"FIX THE SENTENCE so that it is true: (1) the origin block is in slice 1's plan tree at commit d9a6907, which is on the branch main-88v6ax: git -C /home/user/ai-product-analytics-lab show d9a6907:analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md; take the lines that the header's own Origin sentence names (the fenced text of the block analyst-iv/src/analyst_iv/report.py), list its top-level definitions with ast, subtract the definitions of the sandbox report.py and the ten that tables.py holds (read tools/check_headers.py to see how it counts 'N other definitions' and what it accepts), group the rest by what they do (read each one) and write the sentence from that: groups named truthfully, definitions named only where you read them, about the same length; (2) tools/check_headers.py must stay green for this pair as tools/gate.sh runs it (run it with the arguments gate.sh uses) and the origin line numbers stay as they are; (3) NO code change, no test, no mutation.\n"
"SECTIONS AND PLAN TEXT: the header is part of every section's quote of report.py that includes it; the LAST quote of report.py (use section_state; T34 per grep, UNSAFE) must carry the new header: patch only the fenced body of the report.py block, with a python3 -I script that copies the sandbox file's text; earlier quotes stay as they are. Grep assembly/ (parts_close.py, templates, data), final.json notes, the README and the sections for 'readout of an A/B test' and for sentences that repeat the false claim and fix them (report each place).\n"
"ALSO, report only, edit nothing: read the 'Left out here' and 'Adapted here' sentences of the other derived files (the files with a '# Origin:' first line: grep the sandbox src) and report any claim that you can show false by the same method, with the evidence. Run python3 -I " + P2 + "/work/check_origin_lines.py /home/user/ai-product-analytics-lab " + P2 + "/sandbox2/analyst-iv-diagnose (22 ok before) and report ok and bad.")

VERIFY = ("YOU ARE THE VERIFIER (you did not write the change; the three fixers' returns are in the prompt below). You write nothing under " + P2 + "/sandbox2, " + P2 + "/sections, " + P2 + "/assembly, " + P2 + "/final.json or " + P2 + "/contract; your scratch is " + P2 + "/work/r4cs-verify/ (use copies of src and tests there for anything that edits a file, such as re-running a mutation). Journal: " + P2 + "/status/r4cs-verify.log. Check by running, one command at a time, reading 'echo exit $?':\n"
"(1) The diff: diff -ru " + P2 + "/work/r4cs-before/src " + P2 + "/sandbox2/analyst-iv-diagnose/src (and tests, pyproject.toml): read every hunk; the change must be exactly what the groups say (cohorts.py, gates.py, report.py header; tests test_cohorts.py, test_retention_pipeline.py, test_gate_states.py and what else the fixers name) and nothing else; any other file is a problem. Say if a hunk is larger than needed.\n"
"(2) Whole suite and ruff in the sandbox (cd " + P2 + "/sandbox2/analyst-iv-diagnose; PYTEST_ADDOPTS='-p no:cacheprovider' RUFF_NO_CACHE=true .venv/bin/python -m pytest -q > file; the last line is the result; .venv/bin/python -m ruff check src tests); the expected number of tests is 4,481 plus the added rows. Do NOT run ruff format.\n"
"(3) Re-run the reproducers against the new tree and against " + P2 + "/work/r4cs-before (PYTHONPATH there, the sandbox venv python): nocohort_notdue (run_b.py, copy the folder first) must now show the sum check not failed and the figures printed; nocohort_due must still fail; the unedited case (variant base) must print a report byte-identical before and after; the dip-and-recover series of " + P2 + "/work/r4c/g5-review/onset_try.py must print the new words in its gate line. Read the whole new report of nocohort_notdue as a user would: is any other line wrong or misleading for a cohort that is not due (a window state, a headline, a blocker)?\n"
"(4) Re-run each mutation the fixers recorded (apply it to a COPY of the tree under " + P2 + "/work/r4cs-verify/, never to the sandbox) and confirm the named test fails; try one more mutation per fix that the recorded tests might miss (for S1: a cohort that is not due AND whose neighbour is due and absent; for S2: nothing that pins the new words) and say whether it is caught.\n"
"(5) Records and sections: for every task the fixers touched, status/Tnn.result.json and work/Tnn/mutations.json agree (the mutations lists identical), the section's Step 5 paragraph and narrative table are true, the sections quote the new text (python3 " + P2 + "/work/section_state.py with the environment of the checks: the criterion is that 'differs' lines that are not SUPERSEDED are absent for ALL sections: run it for every section: ALL=$(ls " + P2 + "/sections/T[0-9][0-9].md | sed 's#.*/##; s#\\.md##' | tr '\\n' ' ')), python3 tools/check_sections.py --latest-per-file sections/T*.md: 0 problems; stale_terms 0; check_final --contract 0/0; check_coverage 0/0; python3 work/check_modifies.py final.json sections: 0 problems; baseline2/venv/bin/python -I work/check_deps.py: at most 40 missing; the header pair of report.py through tools/check_headers.py as gate.sh calls it; python3 -I work/check_origin_lines.py (22 ok, 0 bad). The environment of every plan tool: export PLAN_PROJECT=analyst-iv-diagnose PLAN_SANDBOX=" + P2 + "/sandbox2 PLAN_BASELINE=" + P2 + "/baseline3 PLAN_CONTRACT=" + P2 + "/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md PLAN_WORK=" + P2 + "/work PYTEST_ADDOPTS='-p no:cacheprovider' RUFF_NO_CACHE=true; cd " + P2 + ".\n"
"(6) Per-file test counts: collect (cd sandbox; PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$PWD/src .venv/bin/python -m pytest --collect-only -q -p no:cacheprovider | grep '::' | sed 's/::.*//' | sort | uniq -c) and compare with " + P2 + "/work/old34/counts_new6.txt (baseline2/venv/bin/python -I work/diff_counts.py old new): only the rows the fixers added may differ; every difference is explained.\n"
"(7) Plan text: bash " + P2 + "/assemble.sh twice (exit 0, lint PASS, identical sha256 prefix; the build re-measures when src or tests changed, so the hash differs from f1ef7565a1de2a26: that is expected); read the installed text of Refinement 19 and 20 and every place the fixers changed; check that no digit stands outside backticks, that final.json spec_refinements has 28 entries and round-trips exactly, that the owner box is within its limit, and that no sentence says the old words or the old rule (grep the installed plan for 'does not move in the headline' and for 'parts sum to total').\n"
"Return problems with the exact place, what is wrong, and your evidence; verdict 'pass' only with no must_fix or should_fix problem. What you did not check goes under not_checked.")

VERDICT = {"type": "object", "properties": {"verdict": {"type": "string", "enum": ["pass", "problems"]}, "problems": {"type": "array", "items": {"type": "object", "properties": {"where": {"type": "string"}, "what": {"type": "string"}, "evidence": {"type": "string"}, "severity": {"type": "string", "enum": ["must_fix", "should_fix", "nit"]}}, "required": ["where", "what", "evidence", "severity"]}}, "checked": {"type": "array", "items": {"type": "string"}}, "not_checked": {"type": "array", "items": {"type": "string"}}, "assemble_hashes": {"type": "string"}, "suite_summary": {"type": "string"}}, "required": ["verdict", "problems", "checked", "not_checked", "assemble_hashes", "suite_summary"]}

def js(x):
    return json.dumps(x, ensure_ascii=True)

out = []
out.append("""export const meta = {
  name: 'r4c-s-sandbox-fixes',
  description: 'Fix the three sandbox defects found by the gather (a cohort that is not yet due, the words for an onset that is none, the false header of report.py), test first, bring records, sections and plan text up to date, verify independently, repair',
  phases: [
    { title: 'Fix', detail: 'S1 not-due cohort, S2 no-onset words, S3 report.py header, one fixer after another in the shared sandbox' },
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
    {"group": "S1", "title": "A cohort that is not yet due and has no row is not an absent row for the sum of the segments", "brief": S1},
    {"group": "S2", "title": "The words of condition 4 for an onset that is none are true for a series that dips and recovers", "brief": S2},
    {"group": "S3", "title": "The header of report.py says truthfully what slice 1's report definitions are left out", "brief": S3},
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
let v = await agent(COMMON.split('<group>').join('verify') + '\\n\\n' + VERIFY + '\\n\\nThe fixers returned:\\n' + summary, { label: 'verify:1', phase: 'Verify', schema: VERDICT })
const rounds = [v]
for (let i = 0; i < 2 && v && v.verdict !== 'pass' && v.problems.some(p => p.severity !== 'nit'); i++) {
  phase('Repair')
  const fix = await agent(COMMON.split('<group>').join('repair' + (i + 1)) + '\\n\\nYou are the REPAIRER (group repair' + (i + 1) + '). An independent verifier found these problems in the work of the three fixers (their returns follow); fix every must_fix and should_fix problem that is real (reproduce it first; if it is not real say so with evidence), keep the method of the brief (test first, whole suite, records, sections, plan text, assemble), and do not widen the change.\\nProblems:\\n' + JSON.stringify(v.problems) + '\\nFixers:\\n' + summary, { label: 'repair:' + (i + 1), phase: 'Repair', schema: FIXED })
  if (!fix) { log('REPAIRER FAILED'); break }
  rounds.push({ repair: fix })
  v = await agent(COMMON.split('<group>').join('verify' + (i + 2)) + '\\n\\n' + VERIFY + '\\n\\nThis is verification round ' + (i + 2) + '. The repairer says:\\n' + JSON.stringify({ findings: fix.findings, tests: fix.tests_added_or_changed, mutations: fix.mutations, files: fix.files_changed, sections: fix.sections_regenerated, unverified: fix.unverified }) + '\\nThe earlier problems were:\\n' + JSON.stringify(v.problems) + '\\nThe fixers returned:\\n' + summary, { label: 'verify:' + (i + 2), phase: 'Verify', schema: VERDICT })
  rounds.push(v)
}
return { fixed, rounds }
""")
open(P2 + '/wf-r4c-s.js', 'w').write('\n'.join(out))
print('written', len('\n'.join(out)))
