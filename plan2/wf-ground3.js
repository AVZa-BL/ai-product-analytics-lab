export const meta = {
  name: 'analyst-iv-diagnose-ground3',
  description: 'Rebuild the lost oracle exports (165 example sentences, word lists, battery, fixtures, case ledger) from the contract text, plus a state map of the T17 tree and a seam check for T18-T38',
  phases: [
    { title: 'Read', detail: 'five readers: two independent example exports, the word and form lists, the fixtures and case ledger, the T17 state map' },
    { title: 'Reconcile', detail: 'one agent merges the two exports against the contract and resolves every cite on the real case ledger' },
    { title: 'Verify', detail: 'one agent re-derives the counts and the four anchor rows from scratch' },
  ],
}

const SC = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad'
const P2 = `${SC}/plan2`
const G = `${P2}/ground`
const DATA = `${G}/oracle-reuse/data`
const CONTRACT = `${P2}/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md`
const DESIGN = `${P2}/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-design.md`
const CASE = `${P2}/base2/analyst-iv-diagnose/docs/design/case`
const REF = `${G}/ref`            // a ready environment: ref/.venv (Python 3.12), ref/analyst-iv (main's slice 1), ref/analyst-iv-diagnose (the T17 tree, installed editable)
const PY = `${REF}/.venv/bin/python`
const TREE = `${REF}/analyst-iv-diagnose`
const ANCHOR = `${P2}/sandbox/analyst-iv-diagnose/tests/data/rules/evidence.json`
const T18_DESIGN = `${P2}/extra/claude-plans/keen-hopping-rossum-agent-a4080f3c0002031af.md`
const RULES = `${P2}/rebase/RULES.md`

const COMMON = `
## Situation
The scratch workspace of the plan for Analyst's IV slice 2 (package analyst_iv_diagnose) was lost with its container once. What was pushed to a backup survived; the notes in ${G}/ and the "oracle" (throwaway scripts that checked the contract's example sentences and exported them as data for the plan's tests) did NOT. T00 to T17 are built on main's light slice 1 (the tree ${TREE}, 1,188 tests, installed editable in ${PY}'s environment; main's slice 1 is ${REF}/analyst-iv). T18 to T38 are still to be built, and their writers need the data the oracle exported. You rebuild that data from the COMMITTED TEXT, which is the authority: the contract ${CONTRACT} (revision 8; its sections 1, 7.1, 7.4, 8.1 to 8.8 and 9 matter most) and the design ${DESIGN}. The case generator files are ${CASE}/ (standard library only; the built tree holds its own copy under ${TREE}/tests/case/ and tests/case_data.py).

## Rules
- Write ONLY under ${G}/ (your own files named below; scratch under ${G}/work-<your name>/). Never write in ${TREE}, ${REF}, the repository or anywhere else. Never run git. No network except pip/uv through the pre-set proxy if you really need a package (you should not).
- The contract text wins over any memory of the old oracle. Everything you state is read from the contract ("contract line N") or run ("command, output"). Where the contract is ambiguous or inconsistent, do not choose silently: list it under open_issues with the line numbers and your reading.
- The machine has 4 cores and other jobs run: keep test runs short; set PYTEST_ADDOPTS='-p no:cacheprovider' RUFF_NO_CACHE=true. Run Python as ${PY} (it has analyst_iv and analyst_iv_diagnose installed).
- Machine restarts: write your files early, keep updating them; when done write your structured summary as JSON to ${G}/<name>.summary.json as the last action. If a file of yours already exists, read it and continue; do not delete.
- Return the structured summary.
`

const SUMMARY = {
  type: 'object',
  properties: {
    name: { type: 'string' },
    files: { type: 'array', items: { type: 'string' }, description: 'absolute paths of every file you wrote that a later writer may use' },
    counts: { type: 'string', description: 'the counts you measured, each next to the number the contract states (rows, printed cells, sentences, battery rows, forms ...)' },
    differences_from_contract_statements: { type: 'array', items: { type: 'string' } },
    open_issues: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['name', 'files', 'counts', 'differences_from_contract_statements', 'open_issues', 'not_checked'],
}

const EXPORT_BRIEF = (tag) => `${COMMON}
## Your job (name: ex-${tag}): export the example sentences of the contract as data
You are one of TWO readers who do this independently. Do not look for, read or copy the other's files (${DATA}/examples.A.json and examples.B.json; ${G}/ex-A* and ${G}/ex-B*): a reconciler compares the two exports later, and that comparison is worth something only if you worked alone.

Read the contract's section 1 (the notation of the examples: its brackets, the cite groups EVC F4C PA INST, the earlier-sentence names ACQ CAMP REL, "as in Pass 1 but X"), section 7.1 (the fourteen fields of a typed sentence and their closed sets) and section 8 whole (8.1 to 8.8: every table row has a Pass cell and a Fail cell, some hold several examples; "<br>" separates examples inside a cell; a Fail cell ends with its problem code after a dash). Export EVERY example sentence as one record into ${DATA}/examples.${tag}.json (a JSON list in the order of the contract, ascii-safe JSON written with ensure_ascii=False and indent=1).

Each record has exactly these keys (the schema of the old export; the four first records of the old export are in ${ANCHOR}: read that file and ${T18_DESIGN} section 3.2 to see how each key is used, and make your first four records equal to those four after the normalisation the next paragraph names):
id, ok (true for a Pass cell, false for a Fail cell), why ("" for a Pass; for a Fail the text after the dash: problem code, then the reason, as written), section, kind, text (the sentence as printed, without its curly quotes), cites (a list), metric, windows ("W1" or "W0"), segment, event, age, cause_kind, predicts, check, action, expect (null unless a cell states more), fixture ("case" unless a fixture is named), others (null, or the list of cites of other kept sentences that the cell says the rule reads), prior (a list of earlier sentences by the rule of the contract), plus these extra keys: row (the contract section and row label, e.g. "8.2 D2 numbers"), cell (the printed cell number in document order, 1-based, counting every printed cell of section 8), line (the contract line number of the cell), repeat_of (null, or the cell number this cell repeats), battery (false), and notation_cites (the cites exactly as the contract writes them).
**Cites in your export are in the contract's NOTATION** (for example "movement.change_pct", "split.share_of_change", "relation.lag_start(iOS, ev7)", "EVC"): expand the cite groups into their members, apply the declared-segment and declared-event defaults the notation describes, and write each cite as "family.stat" or "family.stat(segment, event)" or with "[D1]" as the contract does; do NOT invent ledger ids and do NOT write the full pipe-separated location strings: the reconciler resolves cites against the real ledger. Where a field is not stated by the cell, use the value the notation's defaults give ("none" for an unused enum field, as the anchor records do); if the contract does not say, put the string "?" and list it under open_issues.
Cell by cell, in document order. Keep the sentence text byte for byte (including the typographic characters inside the sentence); strip only the outer quotes. A sentence that carries the words "as in the Pass" etc. takes its fields from the cell it names with the stated changes (the contract's "(as in Pass 1 but X)" rule): apply the rule and say in notes which cells you derived that way.
Also write ${G}/ex-${tag}.md: the method (how you split cells and examples), the counts per contract section (rows, printed cells, examples, Pass and Fail), the cells you could not parse and why, and every ambiguity. Compare your counts with what the contract states in its section 1 ("165 sentences run, in 58 rows of section 8; the tables print 169 cells: four repeat another row's cell, one is a report text, and one example, the D8 Pass on a within series, is run but printed only by its W0 twin") and say where they differ: the statement belongs to revision 7 and revision 8 may have changed a row (check the lines that say rev 8 / "changed in" if any).
Also write a stdlib-only script ${G}/ex-${tag}.check.py that loads your JSON and asserts: unique ids within a file+row, the 20 anchor keys present in every record, ok/why consistent (why empty iff ok), every enum field inside the closed sets of contract 7.1; it prints the counts. Run it.
`

const LISTS_BRIEF = `${COMMON}
## Your job (name: lists): the word lists, the battery, the each-form data
Read contract sections 7.4 (registered lists), 8.4 (the word classes: lists are comma-separated, every form written out; the Causal and Closed-world rows are lemma tables), 8.7 (the battery) and 8.8 (known passes), and the design's text on the each-form test.
Write, under ${DATA}/:
1. words.py: a standalone, stdlib-only Python module holding every closed list of 7.4 and 8.4 as data (tuples of strings; one named constant per class; the lemma tables as dicts lemma -> forms), with a docstring naming the contract section of each. Not a copy of any code: a transcription of the contract text. A self-test at the bottom (python words.py) prints the number of forms per class.
2. each_form_lists.json: the data of the contract's each-form test (8.4: "one parametrized test asserts that each form of every refusal list of this section ... is refused in the context its row names (8.7)"): a list of {class, rule_id, form, context} where context is the sentence frame (or the row of 8.7) the contract names for that class; the total is the number of forms the contract's own statement gives (section 1 says 487 forms; count yours and explain any difference, rev 8 may have changed lists). Say precisely how you counted a form (is "driven by" one form or two; is a lemma's every form counted).
3. battery.json: the battery of 8.7 as records {id, text, expected (refused or passes), rule_id, problem code, context fields as 8.7 states them}; the contract says nine rows.
4. known_passes.json: the known passes of 8.8, same shape.
5. ${G}/lists.md: how each file was made, the counts per class, every place where the contract's lists contradict each other (a word in a refusal list that a registered phrase or a known pass also uses, a form listed twice, a class named in a row but not defined), and where a parse was a judgment.
6. ${DATA}/lists.check.py: stdlib-only; loads the four files and asserts: no empty class, no duplicate form within a class, every battery row's rule id is a rule of the contract, the form total equals the number you report; prints the counts. Run it.
`

const FIXTURES_BRIEF = `${COMMON}
## Your job (name: fixtures): the fixture recipes and the case ledger from the real code
1. Section 1 of the contract holds the table of fixtures (data recipes and ledger recipes). Write ${DATA}/fixtures.json: one record per fixture {name, kind ("data"|"ledger"), recipe_text (as written), families_touched, puts: [{location_notation, field, value}] and removes: [...] for the ledger recipes in machine form (the values exactly as the contract writes them: range.n 4, range.p_min 0.2000 ...), flags_needed (for data recipes: which command-line roles the recipe needs: retention table, players file, change log, ...), what_changes (one sentence)}. Fifteen fixtures plus the case are named in the contract (check the number; the old export said "the case and its fifteen variants"): list every one, and say where the contract is not precise enough to put a value.
2. Build the REAL ledger of the case with the built code, the way the plan's rules harness will: look at ${TREE}/src/analyst_iv_diagnose/diagnose.py (prepare, DiagnoseRequest, PremiseQuotes), ${TREE}/tests/case_data.py and ${TREE}/tests/case/ (the case's files are written by make_files.py and gen_retention.py into a temporary folder), and ${T18_DESIGN} section 3.2 for the call. The case's quotes (typed in the harness): size and direction "fell 8% week over week", segment "iOS looks worst", cause "the new tutorial that shipped in iOS 3.4 caused it", other metric "D1 retention also looks down", all in brief paragraph 2 (paragraph 1 is the title). Write the script ${G}/oracle-reuse/build_case.py (runs with ${PY}; writes the files into a temporary folder) and its output ${DATA}/case_ledger.json: every entry as {id, location, label, value, unit, trust, withheld, family}, in ledger order, plus the gate entries. State the number of entries per family (the contract's section 3.4 lists the eighteen families) and compare with the contract's statements about the case's numbers (section 1: for example the headline -7.99%, iOS -12.07%, 107.5% of the net change, D1 retention 37.50% to 35.41%, mix -2.99 pp, rate +0.91 pp; take every figure the contract states about the case and check it against the ledger; report each that differs).
3. ${DATA}/case_files.md5: the md5 of each file of the case as the built tests pin them (tests/test_case_files.py), and a line saying which test pins them.
4. Try the data recipes you can run with the built code (the ones whose flags exist at T17: the built command line may not have --retention or --players flags yet: say which exist) and write ${DATA}/data_recipes_run.md: for each recipe: ran or not, and why not.
5. Write ${G}/fixtures.md: method, counts, what you could not do.
`

const STATE_BRIEF = `${COMMON}
## Your job (name: state): a map of the built tree and a seam check for T18 to T38
1. ${G}/t17-state.md and ${G}/t17-api.json: for every module of ${TREE}/src/analyst_iv_diagnose (and tests/ support files: conftest.py, blanks.py, schemas.py, word.py, case_data.py, case/): line count, the top-level public names with their signatures (use ast; dataclass fields included), the imports (own and from analyst_iv), and its first docstring line. Plus the test inventory (file, collected tests: ${PY} -m pytest --collect-only -q).
2. The task list ${P2}/final.json (do not edit it; another job writes patch files ${P2}/work/final-edit-*.json right now: read final.json only) names for T18 to T38 the files each task creates and what it depends on. For each task T18 to T38, list the names it will need from modules that exist (the contract stubs in ${P2}/contract/src/analyst_iv_diagnose/*.py are what the old writers were told to implement against; ${P2}/contract/CONTRACT.md section 10 and its new section 14 explain the imports and the amendments) and check each against the BUILT module: missing, renamed, a different signature or type, a different value of a constant (examples to check by name: MAX_CITES, MAX_PROBLEM_LINES, Sentence fields, DraftReport, Gates and its fields, TABLE_NOT_SHOWN, EntryClass, Entry/Ledger API, Problem, closed-set names, locations.make/parse, tables.is_blank vs figures.is_blank). Write the result as a table: task, needed name, where the stub or note says it comes from, built reality (file:line), verdict (ok / differs / missing), and what the writer of the task should do.
3. List every stub file of ${P2}/contract/src/analyst_iv_diagnose whose module is already BUILT and differs from the built module in a public name or signature (the built one wins): a short table.
4. The heavy tree ${P2}/base/analyst-iv/src/analyst_iv holds slice 1's plan tree (read only): list the files T18 to T38 derive from it (RULES ${RULES} (c) and (e) say which: verify_evidence, figures, verify_figures, verify_claims, verify, ...), with their line counts, and for each the list of names it imports from modules that the heavy tree has and slice 2 does not (try: ${P2}/tools/repoint.py --siblings on a copy in ${G}/work-state/, then ${P2}/tools/check_imports.py on the result, and report what is left; never touch the heavy tree).
5. ${G}/state.md: at most 120 lines of headline findings first, evidence after.
`

phase('Read')
const reads = await parallel([
  () => agent(EXPORT_BRIEF('A'), { label: 'ex-A', phase: 'Read', schema: SUMMARY }),
  () => agent(EXPORT_BRIEF('B'), { label: 'ex-B', phase: 'Read', schema: SUMMARY }),
  () => agent(LISTS_BRIEF, { label: 'lists', phase: 'Read', schema: SUMMARY }),
  () => agent(FIXTURES_BRIEF, { label: 'fixtures', phase: 'Read', schema: SUMMARY }),
  () => agent(STATE_BRIEF, { label: 'state', phase: 'Read', schema: SUMMARY }),
])
const names = ['ex-A', 'ex-B', 'lists', 'fixtures', 'state']
reads.forEach((r, i) => log(`${names[i]}: ${r ? `${r.files.length} file(s); ${r.open_issues.length} open issue(s); ${r.counts.slice(0, 160)}` : 'returned nothing'}`))
if (!reads[0] || !reads[1] || !reads[3]) throw new Error('an example exporter or the fixtures reader returned nothing: relaunch with resumeFromRunId')

phase('Reconcile')
const reconciled = await agent(`${COMMON}
## Your job (name: reconcile): merge the two exports into the final examples.json
Two independent readers exported the example sentences of the contract: ${DATA}/examples.A.json and ${DATA}/examples.B.json (their notes: ${G}/ex-A.md, ${G}/ex-B.md; summaries ${G}/ex-A.summary.json, ${G}/ex-B.summary.json). The fixtures reader wrote ${DATA}/fixtures.json and ${DATA}/case_ledger.json (notes ${G}/fixtures.md); the lists reader wrote the lists (not your concern).
1. Compare A and B record by record (key them by contract line and cell). Write ${G}/reconcile.md listing every difference (record, key, A's value, B's value) and, for each, the answer you took from reading the contract line itself (quote it). A difference you cannot settle goes to open_issues: do not guess in favour of either reader; mark the record with "unsettled": true and list it.
2. Resolve every cite. The final cites are FULL LOCATION STRINGS in the grammar of the built code (${TREE}/src/analyst_iv_diagnose/locations.py: make/parse; the anchor records ${ANCHOR} show the shape: movement|metric="Daily active players"|win="W1"|seg="all"|stat="change_pct"). For each record: take the notation cites, the declared metric/window/segment/event of the sentence, and the fixture; build the location with locations.make (never by string concatenation) and look it up in ${DATA}/case_ledger.json (fixture "case") or, for a ledger-recipe fixture, in the case ledger edited by that fixture's puts/removes (${DATA}/fixtures.json: apply them in a script, do not rely on memory). A cite that does not resolve is not dropped: record it in ${G}/unresolved_cites.json with the record id, the notation, the location you built and the reason, and keep the notation in the record as "cites_unresolved". For a brief cite ("brief.md, paragraph N" or the contract's notation for premise paragraphs) keep the string the built code uses for the paragraph entries (look at how the ledger holds them).
3. Write the final ${DATA}/examples.json: a JSON list, same 20 keys as the anchor records (plus the extra keys row, cell, line, repeat_of, battery, notation_cites, and unsettled where true), cites resolved. Printed cells that repeat another cell stay in the file with repeat_of set (a plan test must run each sentence once: the harness skips repeat_of rows; say so in your notes) so that the number of records equals the printed cells; the contract says 169 printed cells and 165 run: reproduce both numbers or explain.
4. Write ${DATA}/examples.check.py (stdlib only): loads examples.json, prints the counts (records, printed cells, run sentences = records with repeat_of null, Pass, Fail, per contract section), and asserts: every record has all keys; ids unique per row; each why empty iff ok; every cite is a string containing "|" or is the brief-paragraph form; no unsettled record unless listed in ${G}/reconcile.md. Run it and keep its output in ${G}/examples.check.out.
5. Anchor: the first four records of ${ANCHOR} (the old export's rows 1 to 4) must equal the first four records of your examples.json on the 20 keys (cites as full strings). Report any difference. If the old four records and the contract disagree, the contract wins and you say so.
Report counts and every open issue.`, { label: 'reconcile', phase: 'Reconcile', schema: SUMMARY })
if (!reconciled) throw new Error('the reconciler returned nothing')
log(`reconcile: ${reconciled.counts.slice(0, 200)}; ${reconciled.open_issues.length} open issue(s)`)

phase('Verify')
const verified = await agent(`${COMMON}
## Your job (name: verify): check the exports from scratch, trusting nothing the others wrote
Files to check: ${DATA}/examples.json (final), ${DATA}/each_form_lists.json, battery.json, known_passes.json, words.py, fixtures.json, case_ledger.json, case_files.md5, and the notes in ${G}/ (reconcile.md, ex-A.md, ex-B.md, lists.md, fixtures.md, t17-state.md, state.md).
Do, and report each result as a command with its output:
1. Run the three check scripts that exist (${DATA}/examples.check.py, ${DATA}/lists.check.py, and the ex-A / ex-B ones).
2. Independently count, with your OWN short script that reads the contract text directly (not their JSON): the table rows of section 8 (the contract says 58), the printed example cells (169), the number of "<br>"-separated examples; compare with the record counts of examples.json. Any difference is a finding.
3. Take 12 records at random (use a fixed list of ids you choose from different rows: include a D8 within row, an F4 frame row, a product-action row, a premise row, a retention row, a "(as in Pass 1 but ...)" row) and for each re-read its cell in the contract and compare every key of the record with the cell. Report each mismatch.
4. For 20 records, check that the sentence text equals the contract's text byte for byte (grep the contract for the text), including typographic characters.
5. Check each cite of 10 records resolves in ${DATA}/case_ledger.json by reading the ledger yourself.
6. words.py against contract 8.4: for 5 classes, compare the list of forms with the contract's row character by character (a script that splits the contract's row on commas and compares sets).
7. The contract's statements about the case's numbers: spot-check 8 of them against case_ledger.json.
Write ${G}/verify.md with a table: check, result, evidence. Open issues must name the file and record.`, { label: 'verify', phase: 'Verify', schema: SUMMARY })
log(`verify: ${verified ? verified.open_issues.length + ' open issue(s); ' + verified.counts.slice(0, 200) : 'returned nothing'}`)

return { reads, reconciled, verified }
