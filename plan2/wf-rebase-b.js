export const meta = {
  name: 'analyst-iv-diagnose-rebase-sections',
  description: 'Re-base the plan sections T00-T17 of slice 2 onto the light slice 1 on main: 12 writers, one section group each',
  phases: [
    { title: 'Write', detail: 'one writer per section (or small group) edits sections/Tnn.md under RULES.md' },
  ],
}

const SC = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad'
const P = `${SC}/plan2`
const R = `${P}/rebase/reference`
const RULES = `${P}/rebase/RULES.md`
const SB2 = `${P}/sandbox2`
const VENV = `${P}/baseline2/venv/bin/python`

const CONTEXT = `
## Situation
Analyst's IV slice 2 (project folder analyst-iv-diagnose, package analyst_iv_diagnose) has a REPLAYABLE PLAN: one section file per task (${P}/sections/T00.md ... T17.md), each a markdown document whose fenced blocks a tool (${P}/tools/replay_plan.py) writes into a fresh repository and runs. The sections were written against a HEAVY slice 1 (a long plan tree). The slice 1 that is on main is LIGHT (12 modules). The binding rules for the re-base are in ${RULES} (the architect's rules, corrected by the lead; read sections (a), (b), (c), (d0) and the paragraph of (d1) for your task, and (f) for the gate; skim the rest). Where the rules and an old sentence disagree, the rules win.

Already done for you, mechanically (by ${P}/tools/rebase_blocks.py; the status of every quoted file block of your section is in ${P}/work/rb/<id>.log):
- every <!-- file: ... --> block of ${P}/sections/<id>.md now holds the re-based text of that file as of that task (old quote + the diff between the old sandbox file and the reference tree). 'same' = equals the reference tree file exactly; 'moved' = an earlier version of a file a later task changes, diff applied; 'fallback' = the diff did not apply so the header lines were replaced and the imports were re-pointed and sorted; 'dropped' = the file is not in the new tree (remove its block and everything that talks about it); 'unchanged' = no change.
- The OLD sections are kept, read only, in ${P}/sections-old/ (with the old templates in ${P}/sections-stale/). The OLD sandbox (T00-T17 on the heavy base) is ${P}/sandbox/analyst-iv-diagnose, read only.
- THE REFERENCE: ${R}/tree is the T17 end state of the project re-based onto main (75+ files). It is the answer key for the final text of every file. ${R}/check_imports.py, check_headers.py, repoint.py and ci.patch are the reference's scripts (the plan's tools directory ${P}/tools has the current copies, plus gate.sh).
- ${SB2} is a repository snapshot = main's tree + the reference project + T00's CI patch applied: the state at the END of T17. Use it as the PLAN_SANDBOX of the tools. Main's slice 1 (read only) is ${SB2}/analyst-iv.
- Python for every command: ${VENV} (3.12, pytest, ruff). Call ruff as: ${VENV} -m ruff. Run tests with: cd <a scratch project> && PYTHONPATH=src ${VENV} -m pytest -q -p no:cacheprovider.

## What a section is made of (read your old section first: ${P}/sections-old/<id>.md)
A task heading, a Why paragraph, lists of files (Create / Copy / Modify), Depends-on, a table of tests (one row per test or parametrized group: what it guards, a boundary, and what would be missed without it), a failing run (a bash block starting with '# expect: fail' followed by a text block that quotes lines of the real failing output), the file blocks (tests first, then the code), the passing runs ('$ command' text blocks with the recorded output), the whole-suite command, a commit block (a bash subshell that does git add of every file of the task and git commit), an evidence paragraph (hand-made changes, produced by the marker @@MUTATIONS@@ from ${P}/work/<id>/mutations.json), and Limits. The replay tool executes every block in order and compares recorded outputs (after normalising paths and durations).

## Hard rules
1. Edit ONLY your own section file(s) under ${P}/sections/ and scratch files under ${P}/work/rb/<id>/ (you may create that folder). Never edit anything else: not ${R}, not ${SB2}, not ${P}/sandbox, base, base2, sections-old, tools, final.json, RULES.md, not the repository at /home/user/ai-product-analytics-lab. Never run git anywhere except inside a scratch copy you made yourself. No network, no model calls.
2. Never type a recorded output by hand. A '$ command' block's recorded output is re-recorded by the lead from a real replay (tools/replay_plan.py --rewrite). If a number or a line of such a block is stale because of your edit, leave it and list it under stale_outputs in your report. The same holds for numbers in prose that only a replay can give (a whole-suite count, the number of tests collected after the re-base): do not guess them; use a measured number or write the sentence so that it does not need the number, and list it.
3. A file block is the whole file, byte for byte, with one newline at the end. To make a file block from a file of the reference, do not retype: write a template with one line '@@FILE analyst-iv-diagnose/<path>@@' and run: PLAN_SANDBOX=${SB2} PLAN_PROJECT=analyst-iv-diagnose python3 ${P}/tools/embed.py template.md. It prints '<!-- file: PATH -->' and the fenced block. A new file that a task creates is quoted at its final text (it must equal the reference file; check with cmp); a file that a LATER task changes again is quoted as of this task: the later task quotes it whole again.
4. No copy marker anywhere ('<!-- copy: ... -->' is gone from the plan; a derived file is a whole file block with the header of RULES (c)). No section, comment or prose may cite a section number of the design, the contract or the plan by number except the contract numbers that already stand (check_sections.py checks the numbers after the word contract against the committed contract).
5. The prose describes the finished state, not how the plan was built: no 'the writer', 'the lead', 'the sandbox', 'the oracle', 'final.json', 'was changed after', 'at first' (the PROCESS list of ${P}/tools/check_sections.py; run it, see 7).
6. CLAUDE.md applies: before you add or keep a test, a helper or a sentence, ask whether anything would break or be missed without it; if not, leave it out. A new test row in a table earns its place by guarding behaviour (a boundary, a reference value, a security property, an output format); prefer one parametrized row to several. Do not carry over a heavy test only because it exists.
7. Check your work: (a) your edited section must still parse: ${VENV} ${P}/tools/replay_plan.py <section> --only-lint prints the lint problems (a section alone has no earlier tasks, so ignore a problem that only says a path is not yet created; every other LINT line is yours to fix); (b) PLAN_SANDBOX=${SB2} PLAN_BASELINE=${P}/baseline3 PLAN_CONTRACT=${P}/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md PLAN_PROJECT=analyst-iv-diagnose python3 ${P}/tools/check_sections.py --latest-per-file ${P}/sections/T00.md ... ${P}/sections/T17.md (all 18 in order; other writers edit theirs at the same time, so judge only the lines that name your own section) must report no problem for your section; (c) for every NEW or CHANGED file block, cmp the block text with the reference file or run the check of RULES (f) on a scratch tree you built from ${R}/tree (copy it to ${P}/work/rb/<id>/tree and edit there if you need to experiment).
8. Say what you did not check. A claim in the report that you did not verify is a defect.

## Report
Return the JSON of the schema: for every section you edited, what changed (blocks replaced, added, removed; prose sentences changed, with the line of the old section), what you verified and how (commands), stale_outputs (recorded outputs or numbers that a replay must re-record), and open_issues (anything the rules do not settle, or a deviation from RULES that you needed; the lead decides).
`

const REPORT = {
  type: 'object',
  properties: {
    ids: { type: 'array', items: { type: 'string' } },
    changes: {
      type: 'array',
      items: {
        type: 'object',
        properties: { section: { type: 'string' }, what: { type: 'string' } },
        required: ['section', 'what'],
      },
    },
    checked: { type: 'array', items: { type: 'string' }, description: 'each: the command or reading and its result' },
    stale_outputs: { type: 'array', items: { type: 'string' } },
    open_issues: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['ids', 'changes', 'checked', 'stale_outputs', 'open_issues', 'not_checked'],
}

const NEWMODS = (id, what) => `
## New modules of this task (RULES a2): ${what}
These files are NEW in the plan: they were not in the old section. Write each as a whole file block, byte for byte from ${R}/tree (rule 3), in the order the rules give (a module after every module it imports; tests before code, as the other tasks do: the failing run comes before the code blocks). Add a row to the table of tests for each new test file (one row per test or parametrized group, as the old rows are written: what it guards, a boundary, what would be missed without it). The reference's collected counts per file are in RULES 0.2; count the tests of each file yourself too (${VENV} -m pytest --collect-only -q <file> in a scratch tree) and write sentences that match.
EVIDENCE: the section's evidence paragraph is made from ${P}/work/${id}/mutations.json (a list of {change, caught_by, caught}) by the marker @@MUTATIONS@@ of tools/embed.py. For every NEW module of this task, make hand-made changes to its code (one logic change at a time: a comparison flipped, a bound off by one, a check removed, a branch swapped, a value changed; at least 8 per module and as many as it takes to touch every branch that the module's tests are meant to guard), each on a private copy of a scratch tree (cp -r ${R}/tree to ${P}/work/rb/${id}/tree and mutate there; restore after each), run the tests of this task against it (the test files that import the module, not the whole suite) and record the real outcome: caught_by is the id of the first failing test, caught is true or false. A change that no test refuses is listed as such with the reason (equivalent change, or a gap: say which); do not hide it. Append your entries to ${P}/work/${id}/mutations.json (keep the old entries: they are about code that is still here, but delete an old entry whose change is about code that this re-base removed or rewrote: say which in the report). Then regenerate the paragraph: write a template with one line @@MUTATIONS@@ and run PLAN_WORK=${P}/work PLAN_SANDBOX=${SB2} PLAN_PROJECT=analyst-iv-diagnose python3 ${P}/tools/embed.py <template named ${id}.tpl.md> (the task is taken from the template's file name), replace the old first paragraph of the evidence step with its output, and rewrite the sentence that says what the changes are to (the kinds of change, each module) so that it matches the list. The numbers must come from the file, not from you.
`

const TASKS = [
  {
    ids: ['T00'],
    brief: `Section T00 (scaffold). RULES d1 'T00 Scaffold'. The pyproject block, the ci.yml PATCH block (make it with the marker @@PATCH .github/workflows/ci.yml@@ and PLAN_BASELINE=${P}/baseline3 PLAN_SANDBOX=${SB2}: baseline3 is main's file before the patch; the output must equal ${R}/ci.patch in content and be applied with git apply by the replay tool; check with git apply --check on a copy of ${P}/baseline3/.github/workflows/ci.yml), the old '<!-- copy: ... conftest.py -->' block becomes a whole '<!-- file: analyst-iv-diagnose/tests/conftest.py -->' block, test_independence.py is already moved. Rewrite the prose lines listed under T00 in RULES d1 (they are lines of the old section ${P}/sections-old/T00.md). The independence test's rows and what it guards change as RULES d1 says (IMPORTED = proposers only; the test count stays 27).`,
  },
  {
    ids: ['T02'],
    brief: `Section T02 (the door). RULES d1 'T02'. Remove the copy-drift test block and its rows and every sentence about the drift scan (title too: drop 'and the copy-drift scan'; the commit message and git add follow). Add the new modules and tests listed in RULES d1 T02 (errors, vocab, ledger, readers/text, readers/docx and tests test_ledger, test_reader_text, test_reader_docx, word.py). Word files are made by tests/word.py (a zip of three parts), no python-docx. Fix the prose lines of RULES d1 T02 (T02:7, T02:14, T02:57, T02:187, T02:286, the limits paragraph T02:1091 of the old section).` + NEWMODS('T02', 'errors.py, vocab.py, ledger.py, readers/text.py, readers/docx.py and the tests test_ledger.py, test_reader_text.py, test_reader_docx.py and the helper tests/word.py'),
  },
  {
    ids: ['T04'],
    brief: `Section T04 (periods and header). RULES d1 'T04': add problems.py (whole file block with its origin header, from ${R}/tree) to Create, to the code blocks (it is imported by header.py, so it comes before header.py) and to the commit block; header.py and tests are already re-pointed. State in Limits that problems.py has no test file of its own and what holds it (the rows of test_repair.py at T09 pin Problem.line and Question.line; say it in words, no task number). The existing evidence paragraph is about periods.py and header.py and stays as it is (problems.py is 50 lines of dataclasses; if you can name a mutation of it that no test refuses, it is a gap: say so in Limits instead of adding tests).`,
  },
  {
    ids: ['T08'],
    brief: `Section T08 (tables). RULES d1 'T08': tables.py is re-pointed with the new header (the block was handled by the 'fallback' step: check it against ${R}/tree/src/analyst_iv_diagnose/tables.py; the header names code_span (was _code)); fix the prose lines T08:1068 and T08:1094 of the old section ${P}/sections-old/T08.md as RULES says (no copy-drift test; the table of blank characters is a private copy of slice 1's ranges that no test compares: now said with the header's 'Kept as written there' and the check of RULES (c)).`,
  },
  {
    ids: ['T09'],
    brief: `Section T09 (report). RULES d1 'T09 Report'. report.py (moved: check the hand edits of RULES d0: header, _attempt_line, _attempts_json; compare with ${R}/tree and fix the block if the diff did not carry them), test_report.py, tests/blanks.py ('<!-- copy: ... blanks.py -->' becomes a whole file block), new modules fence.py and repair.py with tests test_fence.py and test_repair.py. The title 'report copy' goes. Fix the prose lines T09:25, T09:978, T09:1440 and the sentences about the attempts line (no tokens; 'mapping attempt 1: 1 problem(s) to repair'; JSON keys 'stage attempts' and 'number model answer problems feedback_sent').` + NEWMODS('T09', 'fence.py, repair.py and the tests test_fence.py, test_repair.py (and blanks.py, a test helper, whole)'),
  },
  {
    ids: ['T10'],
    brief: `Section T10 (pipeline and CLI). RULES d1 'T10': diagnose.py (fallback block: compare with ${R}/tree and fix), cli.py, test_diagnose.py (hand edit of RULES d0: no python-docx, tests.word, the picture case), test_cli.py. Fix prose T10:1275 and every sentence that names slice 1's modules or the copy of cli.py; the header of cli.py is the prose one (RULES c). Check that the picture case of test_diagnose.py reads word("DAU fell 8% week over week.", pictures=1) and what the test asserts about pictures still holds with the light reader (the light reader ignores pictures: say what the test shows).`,
  },
  {
    ids: ['T12'],
    brief: `Section T12 (ratio: tables and report). RULES d1 'T12': computed_table, tables (+header), gates, report (+hand edits), diagnose, test_ratio_pipeline. Several blocks are 'moved' or 'fallback' versions of files that T14 changes again: compare each with the reference only for the parts this task is not responsible for and make sure the imports and headers equal the reference's. Fix prose T12:3109 (the list of what the tests import) and any statement about slice 1 or copies.`,
  },
  {
    ids: ['T16'],
    brief: `Section T16 (the draft). RULES d1 'T16': draft.py (header; stage="draft"; imports), test_draft.py, tests/schemas.py ('<!-- copy: ... schemas.py -->' becomes a whole file block with the header '# Kept whole.' line from the reference). Fix prose T16:7, T16:861, T16:888 (the header is the prose one of RULES (c), not hashes), T16:1491. Keep the T16 fence rule (no word a file wrote may reach the model prompt outside a fence) untouched.`,
  },
  {
    ids: ['T17'],
    brief: `Section T17 (the premise). RULES d1 'T17': premise.py (stage="mapping"), quotes.py (header only), test_premise.py (hand edits of RULES d0), computed_table, diagnose. Fix prose T17:20 ('the task map' becomes 'the stage mapping'), T17:1937 (copy-drift), T17:1966 (the list of imports from slice 1: fence, Entry, Ledger, AnswerError, Attempt, AttemptLog, run_with_repairs are this package's own; slice 1 gives Proposer and Request) and every other sentence that says 'map' for the task or names ReplayCall / ProposerResponse / feedback.`,
  },
  {
    ids: ['T01', 'T03', 'T05', 'T06'],
    brief: `Sections T01, T03, T05, T06 (case files, parameters, breakdown and quality, decompose). RULES d1 says: T01 no change, T03 no change, T05 re-point only (already done in the blocks), T06 no change. Your job is a SWEEP: read each of the four old sections' prose and fences, and find every sentence or recorded line that is no longer true after the re-base: any mention of analyst_iv modules other than proposers and __version__, of slice 1's ledger/problems/errors/readers, of 'copy', 'copy drift', 'the nine imports', 'python-docx', 'lxml', of test counts that change, or of a heavy-tree path. Use grep over the section text and read the context. Fix what is stale with the smallest edit; leave the rest alone. If nothing is stale in a section, say so with the grep you ran.`,
  },
  {
    ids: ['T07', 'T11', 'T13'],
    brief: `Sections T07 (ledger and gates), T11 (ratio), T13 (onset). RULES d1: T07 re-point only (imports of Entry, Fact, Ledger, Unit now come from this package: the blocks are done, but T07's PROSE says things like 'ledger of slice 1' or 'Fact of slice 1': fix them; the ledger is now this package's own module, created in an earlier task), T11 re-point only, T13 no change. Your job is a SWEEP of the prose and the fences: find every sentence or recorded line that is no longer true after the re-base (mentions of slice 1's ledger, errors, problems, readers, 'copy', 'drift', 'the nine imports', heavy-tree paths, test counts). Use grep over each section and read the context; fix with the smallest edit. If nothing is stale in a section, say so with the grep you ran.`,
  },
  {
    ids: ['T14', 'T15'],
    brief: `Sections T14 (rank), T15 (hypotheses). RULES d1: T14 re-point (diagnose, computed_table, tables with header, gates, report, test_rank), T15 re-point (hypotheses, gates, test_hypotheses, test_gate_actions). The blocks are done (some are 'fallback' or 'moved': compare their imports and headers with ${R}/tree). Your job is the SWEEP of the prose and the fences: find every sentence or recorded line that is no longer true after the re-base (mentions of slice 1's ledger, problems, errors, readers, 'copy', 'drift', the nine imports, heavy-tree paths). Fix with the smallest edit; if nothing is stale in a section, say so with the grep you ran.`,
  },
]

phase('Write')
const results = await parallel(
  TASKS.map((t) => () =>
    agent(`${CONTEXT}\n\n## Your assignment: ${t.ids.join(', ')}\n${t.brief}`, {
      label: `rebase ${t.ids.join('+')}`,
      phase: 'Write',
      schema: REPORT,
    }).then(
      (r) => r,
      (e) => ({ ids: t.ids, error: String(e && e.message ? e.message : e) }),
    ),
  ),
)
for (const r of results) {
  if (!r) log('a writer returned nothing')
  else if (r.error) log(`writer ${r.ids.join('+')} failed: ${r.error}`)
  else log(`writer ${r.ids.join('+')}: ${r.changes.length} change(s), ${r.open_issues.length} open issue(s), ${r.stale_outputs.length} stale output(s)`)
}
return results
