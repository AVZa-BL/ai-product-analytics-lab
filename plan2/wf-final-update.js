export const meta = {
  name: 'analyst-iv-diagnose-final-json-rebase',
  description: 'Bring the task list final.json in line with the re-base (RULES): three editors write patch files, no one edits final.json itself',
  phases: [{ title: 'Edit', detail: 'T00-T17, T18-T25, T26-T38' }],
}

const SC = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad'
const P = `${SC}/plan2`
const R = `${P}/rebase/reference`
const RULES = `${P}/rebase/RULES.md`
const VENV = `${P}/baseline2/venv/bin/python`

const CONTEXT = `
## Situation
${P}/final.json is the agreed task list of the replayable plan of Analyst's IV slice 2 (JSON: tasks[] T00..T38 with id, title, layer, step, depends_on, source_files, test_files, modifies_existing, copies, contract_refs, assertions, behaviours_guarded, demo, risk, risk_note, writer_notes, est_source_lines, est_test_lines, cut). It was written against a HEAVY slice 1. The slice 1 on main is LIGHT, and ${RULES} (the binding re-base rules; read sections 0, (a), (b), (c), (d) and (e) whole) says what changes. The reference tree ${R}/tree is the T17 end state on main. The old sections ${P}/sections-old/T00.md..T17.md and the re-based sections ${P}/sections/ (being edited by other writers right now: read, never write) show what each task contains.

## Your job
Make the entries of your tasks true under the rules, with the smallest edits:
- copies: [] for every task (RULES c: no copy marker anywhere). Every file that a copies[] entry named as destination must stay in source_files or test_files of that task (it is now a whole file block).
- source_files / test_files / modifies_existing: add the files the rules say a task creates (RULES a2 and d1: T02 errors, vocab, ledger, readers/text, readers/docx and tests test_ledger, test_reader_text, test_reader_docx, word.py; T04 problems; T09 fence, repair and tests test_fence, test_repair; T00 tests/conftest.py as a whole file; T09 tests/blanks.py; T16 tests/schemas.py), remove files that are gone (tests/test_copy_drift.py). Each file is created by exactly one task (tools/check_final.py checks it). Paths are repository-relative, as the old entries write them ('analyst-iv-diagnose/...').
- title, demo, assertions, behaviours_guarded, risk_note, writer_notes, contract_refs: remove or rewrite every statement that the rules made false: copy drift, 'the nine imports' (slice 2 imports 9 NAMES from analyst_iv: __version__ and 8 names of analyst_iv.proposers; RULES a1), hashes in headers, python-docx and lxml, 'analyst_iv.ledger' / 'analyst_iv.errors' / any heavy module path, ProposerResponse / ReplayCall / feedback argument, the task names 'map' and 'image' (stages are 'mapping' and 'draft'), usage or token counts (main's Response has none). Keep every statement that is still true. Do not invent new behaviours; a statement you add must be a consequence of a rule you cite in your report. CLAUDE.md applies: a behaviours_guarded item that only repeats another is cut.
- est_source_lines / est_test_lines: for T00-T17 use the line counts of the files of the task in ${R}/tree as the rules give them (RULES d1 'After all tasks'): add the new files' lines to the task that creates them. For T18-T38 keep the old estimates except where RULES (e) names a change (state it in your report; an estimate you cannot ground in the rules stays as it is and is listed as 'not re-estimated').
- Where a T18-T38 entry names heavy files that the rules turn into whole file blocks (T19 figures.py, tests/test_figures.py, tests/test_verify_figures.py; T18 verify_evidence; T20 verify_claims; T25 verify), keep the file lists, drop the copy wording, and put in writer_notes the single sentence 'derived from slice 1's plan tree: a whole file block with the origin header of the rules (c)' plus the specific differences of RULES (e) for that task (copy them faithfully, including the corrections marked '(lead)').

## Hard rules
1. Do NOT edit ${P}/final.json. Write your result as a JSON patch file ${P}/work/final-edit-<k>.json (k given below): an object {"T00": {"field": newValueOfThatWholeField, ...}, ...} holding only the fields you change, with the complete new value of each (the patch tool replaces the field). Validate that your file parses (python3 -c "import json;json.load(open(path))").
2. Do not edit any other file except ${P}/work/final-edit-<k>.log (a short log of what you changed and why, one line per field, with the rule cited). Never run git. No network.
3. Evidence: every number you write (line counts) is measured now (wc -l on the reference tree or the old sandbox) and every file path exists in the reference tree or is named by the rules.
4. Final report (JSON schema): the ids you handled, the number of fields changed, what you could not settle (open_issues), what you did not check.
`

const REPORT = {
  type: 'object',
  properties: {
    ids: { type: 'array', items: { type: 'string' } },
    patch_file: { type: 'string' },
    fields_changed: { type: 'number' },
    open_issues: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['ids', 'patch_file', 'fields_changed', 'open_issues', 'not_checked'],
}

const SETS = [
  { k: 'a', ids: 'T00 to T17', note: 'The re-based tree is the end state of exactly these tasks: the est_* lines come from ' + R + '/tree (per file, then summed per task; a file counts for the task that creates it; a task that changes an existing file adds nothing).' },
  { k: 'b', ids: 'T18 to T25 (the cut line is after T25)', note: 'RULES (e) rows T18 to T25 apply. T25 is the verify task that composes the six checks and adds --brief, --replay, --model to cli.py.' },
  { k: 'c', ids: 'T26 to T38', note: 'RULES (e) rows T26 to T38 apply (T33, T36, T37, T38 have rows of their own). T38 is the manual live run.' },
]

phase('Edit')
const results = await parallel(
  SETS.map((s) => () =>
    agent(`${CONTEXT}\n\n## Your set: ${s.ids} (k = ${s.k})\n${s.note}\nWrite ${P}/work/final-edit-${s.k}.json and ${P}/work/final-edit-${s.k}.log.`, {
      label: `final.json ${s.ids}`,
      phase: 'Edit',
      schema: REPORT,
    }).then((r) => r, (e) => ({ ids: [s.ids], patch_file: '', fields_changed: 0, open_issues: [String(e && e.message ? e.message : e)], not_checked: [] })),
  ),
)
for (const r of results) log(r ? `${r.ids.join(',')}: ${r.fields_changed} field(s), ${r.open_issues.length} open issue(s)` : 'an editor returned nothing')
return results
