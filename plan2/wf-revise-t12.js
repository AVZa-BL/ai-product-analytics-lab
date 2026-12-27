export const meta = {
  name: 'revise-t12-top-cut',
  description: 'Revise the finished task T12 in a private copy so that ratio splits follow the top-segments cut of the committed contract, then verify the revision with two independent agents',
  phases: [
    { title: 'Revise', detail: 'one writer changes the code, the tests, the mutation record and the section of T12 in a private copy' },
    { title: 'Verify', detail: 'one verifier attacks the code against the contract, one reads the section; neither sees the writer\'s conclusions' },
  ],
}

const SC = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad'
const P2 = `${SC}/plan2`
const REPO = '/home/user/ai-product-analytics-lab'
const CONTRACT = `${REPO}/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md`
const DESIGN = `${REPO}/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-design.md`
const PRIV = `${P2}/work/revise-t12`
const PROJ = `${PRIV}/sandbox/analyst-iv-diagnose`
const PY = `${P2}/sandbox/analyst-iv-diagnose/.venv/bin/python`
const ERA = `${P2}/work/era/T12`
const TOOLS = `${P2}/tools`
const WRITER_PROMPT_FILE = `${P2}/wf-build.js`
const ENVV = `PLAN_SANDBOX=${PRIV}/sandbox PLAN_WORK=${PRIV}/work PLAN_PROJECT=analyst-iv-diagnose PLAN_CONTRACT=${CONTRACT}`

const CONTRACT_PLACES = [
  'The places of the COMMITTED contract (' + CONTRACT + ') that decide this; read them in the file, never in the file contract/CONTRACT.md of the scratch folder (other numbering):',
  '- 3.1, last sentences of the paragraph after the table of keys: "A dimension (and the crossed split) with more than top_segments values gets entries for its largest values and dimension=(other); largest means the greatest absolute change abs(b_i - a_i) (additive) or the greatest abs(rate_term_pp) (ratio and retention), ties by name, the order of rank; the printed table holds every row."',
  '- 3.4, the row of the split family (additive per dimension: residual, cuts, shares_withheld; ratio and retention per segment: 13 statistics; ratio per dimension and (crossed): rate_effect_pp, mix_effect_pp, reversal, entry_exit; overall: numerator_effect_pp and denominator_effect_pp); 3.3 (order of emission); 5 (the parameter top_segments: 10 per dimension, "entries per dimension; the printed table holds every row"); 9.5 (the blocker segments_outside_top: "a dimension has more than top_segments values", it clears with "none: the printed table holds every row"); 10 (the splits print every row, labelled marginal, the crossed split beside it); 4.5 (ratio effects, entry and exit, reversal).',
].join('\n')

const ENV_BLOCK = [
  'ENVIRONMENT (use exactly this; write nowhere except under ' + PRIV + '/):',
  '- The private project is ' + PROJ + ' (a copy of the build sandbox as T12 left it; slice 1 is the symlink ' + PRIV + '/sandbox/analyst-iv, read only). Python of the project venv: ' + PY + ' . Run pytest like this (PYTHONPATH puts the private source first; the venv\'s editable install points at the LIVE sandbox, which another writer is changing right now and which you must never edit or rely on): cd ' + PROJ + ' && PYTHONPATH=' + PROJ + '/src PYTHONDONTWRITEBYTECODE=1 PYTEST_ADDOPTS="-p no:cacheprovider" RUFF_NO_CACHE=true ' + PY + ' -m pytest <files> -q . Lint: the same environment with  -m ruff check src tests  (line length 100).',
  '- The T12 files as the task finished are in ' + ERA + ' (src/... and tests/..., never edit them): the baseline for every diff. The live sandbox, the live sections and status folders, the repository and final.json are not yours: do not write to them, do not run git commands that change anything.',
  '- Plan tools (env for all of them: ' + ENVV + '): expand the template with  cd ' + PRIV + ' && env ' + ENVV + ' python3 ' + TOOLS + '/embed.py ' + PRIV + '/sections/T12.tpl.md > ' + PRIV + '/sections/T12.md ; check it with  env ' + ENVV + ' python3 ' + TOOLS + '/check_sections.py ' + PRIV + '/sections/T12.md  (it compares every quoted file with the private project and applies the form rules). The template quotes the failing run by @@INCLUDE <absolute path> lines=A-B@@ lines: in the template write the PRIVATE path ' + PRIV + '/sections/T12.red.txt there (the lead rewrites it to the live path when the revision is installed).',
  '- The writer\'s harness of T12 (changes.py with the hand-made changes and their anchors, mutate.py, unedit.py that rebuilds the five modules as they were before the task, expect.py, ...) is copied to ' + PRIV + '/work/T12/ ; adapt its paths to the private project there.',
  '- The machine has 4 CPUs: run at most 2 pytest processes at a time. Foreground sleep is blocked: run long commands with a timeout or in the background and poll their output files. Python 3.12.',
].join('\n')

const REVISER = [
  'You revise ONE finished task, T12 ("Ratio and funnel through the pipeline"), of the implementation plan for the Python package analyst-iv-diagnose. The plan is a document that a person who has only the repository and the committed design and contract can execute step by step: tests first, the implementation files quoted whole, then evidence. Each section is made from tested real files: a template with markers (@@FILE path@@, @@INCLUDE path lines=A-B@@, @@RUN cmd@@, @@CMD cmd@@, @@MUTATIONS@@) is expanded by tools/embed.py. The writer of T12 followed the method, the forms and the rules of the prompt text in the function writerPrompt of ' + WRITER_PROMPT_FILE + ' (lines 200 to 288: READ IT FIRST and treat every rule in it as binding for everything you write or change); the task is finished and you change only what the defect below requires. Another writer is building the next task in the live sandbox at the same time: you work only in a private copy.',
  '',
  'THE DEFECT. T12 writes every segment of a ratio dimension into the ledger, and its section says under Limits that "the contract gives the top and the fold to the additive splits only". The committed contract says otherwise.',
  CONTRACT_PLACES,
  'So a ratio dimension with more than top_segments (10) values must get entries for its 10 largest segments by rank (the greatest abs(rate_term_pp), ties by name: the typed RatioSplit.rows of decompose.py are ranked that way already) and one more row "<dimension>=(other)" that holds the rest; the printed table must still print every row; and the blocker segments_outside_top must be given for such a dimension as it is for an additive one. Read the code of T12 and of the additive path (computed_table.py: _split, top_cut, _other; tables.py: _split_block with the rows beyond the top and _typed_cells; gates.py: _dimension_blockers) before you change anything: the additive code is the model, mirror it.',
  '',
  'IF YOUR READING OF THE CONTRACT DIFFERS from the above (the cut does not apply to a ratio dimension, or something in the specification below cannot be done as stated), change nothing and return ok false with the reason, quoting the contract\'s words.',
  '',
  'WHAT TO BUILD (the smallest change that does it):',
  '1. computed_table.py: _ratio_split keeps the top TOP_SEGMENTS rows (top_cut) and writes after them one "<dim>=(other)" row for the rest, with the 13 per-segment statistics of the contract. The contract does not define them for the group; take these defaults and state them under Limits: the four numerators and denominators are the sums over the folded rows; denominator_change and denominator_change_pct from the sums (no percent when the summed base denominator is 0); rate_base and rate_current are the pooled rates (sum of numerators over sum of denominators) and, when the pooled denominator of ONE window is 0, the rule of 4.5 for entry and exit applies to the group (it takes the other window\'s rate, so that its rate_change_pp is 0); rate_term_pp is the SUM of the folded rows\' rate_term_pp (so that all the rate terms still add up to the rate effect); share_base and share_current are the sums of the folded rows\' shares; the (other) row has no rank entry (the additive one has none). The entries of the whole of a ratio dimension (seg all) get one more statistic, cuts (cnt: the number of values beyond the top, 0 when none), placed where the order of the statistics of the split family in locations.py puts it (read that table; change locations.py only if it is unavoidable, and then say so). This statistic is a contract change (the contract lists cuts for the additive split only, but the numbers of the blocker of 9.5 cannot be had without it): list it among the contract changes. The crossed cells of a ratio keep the whole and no row, so they have no cut and no cuts. The reversal flag, the entry_exit list and the two effects of a dimension stay those of the whole typed split (all its rows), never of the kept rows only. The class of the counts (whole or one decimal) stays decided once over every cell of every split, the folded rows included.',
  '2. gates.py: _dimension_blockers gives segments_outside_top for a ratio dimension too, by the same text and numbers as for an additive one, from its cuts entry. A dimension that a failed check has withheld (entries with no text) says nothing, as before; keep the order of the blockers and every existing behaviour (the reversal blocker is given before the shares check).',
  '3. tables.py: the printed table of a ratio split holds EVERY row: the rows of the top from their entries and the rows beyond the top printed from the typed rows with the same cells (as _split_block does for an additive split); the (other) row of the ledger is not printed as a row; and the line under the table says how many values lie beyond the top (the additive block says so in its last line: choose the smallest form that does the same for a ratio, and state it under Limits). A row beyond the top that a failed check withholds says so like any other cell.',
  '4. Nothing else changes: not locations.py (unless unavoidable), decompose.py, parameters.py, any other task\'s file; report.py and diagnose.py only if a test shows it is needed (then say why).',
  '',
  'TESTS (the rules: a test earns its place by guarding behaviour; prefer one parametrized test to several; every expected figure is typed by hand from exact arithmetic done apart from the code, with Python fractions, never copied from the code\'s output; the CLAUDE.md of the repository asks to keep as little as possible). Update the existing tests that the new statistic and the new line change (counts of entries, printed lines), and add as few tests as guard the new behaviour: (a) a ratio dimension with 12 segments through prepare: the entries of the 10 largest in rank order, then the (other) row with its 13 statistics typed in full, cuts 2, the whole\'s effects unchanged by the cut (they are those of all 12 rows), the blocker segments_outside_top with its text; and the same dimension with exactly 10 segments: no (other) row, cuts 0, no blocker (the boundary); (b) the printed table of that dimension holds all 12 rows (the two beyond the top printed from the typed rows, the (other) row not printed as a row) and says that 2 values lie beyond the top; (c) a failed check (the partial window) still withholds everything of such a dimension, the (other) row and cuts included, and gives no blocker. Choose rows for the fixtures so that a tie at the cut, a segment of one window only among the folded rows (entry and exit) and a folded group whose pooled denominator is 0 in one window are each covered by at least one case, while the number of tests stays small (one parametrized test with a few rows is better than several tests). Build the fixtures with the helpers already in tests/test_ratio_pipeline.py. Keep tests/test_planted_ratio.py unless its numbers change.',
  '',
  'EVIDENCE (Step 5). The record ' + PRIV + '/work/T12/mutations.json must describe the revised code: re-run the whole catalogue of hand-made changes (the writer\'s changes.py / mutate.py: re-anchor the changes whose text you changed; drop a change that no longer exists and say so) and add the changes that the new code needs (for example: no cut for a ratio; the cut at 9 or 11 rows; (other) with no rate term, or the mean of the terms; pooled rates not pooled; the zero-denominator rule of the group left out; a rank entry for (other); cuts wrong or absent; the table printing the top only, or the (other) row as a row; the blocker not given for a ratio, or given when cuts is 0; the kept rows chosen by name instead of by rank). Each change is made on its own on a private copy of the project and undone; the two T12 test files are run against it (the harness does it); a change that no test refuses stays in the record with the reason. The record is a JSON list of {change, caught_by, caught}; embed.py makes the first paragraph of Step 5 from it, so no number of that paragraph is typed.',
  '',
  'THE SECTION. Update ' + PRIV + '/sections/T12.tpl.md (the template) and expand it to ' + PRIV + '/sections/T12.md. What the revision changes must be changed everywhere it is said: Why; the lines that count the tests and the rows; the Guards and Missed-without-it cells of the changed and added tests; Step 2 (the failing run is redone the way the writer did it, with the harness unedit.py: the revised tests against the five modules as they were before the task; the quoted line ranges of the @@INCLUDE@@ lines and the sentence that counts the failing rows are redone from the new output); Step 3 prose; Step 5; Limits (the sentence that says a ratio dimension writes every segment is false after the change: replace it by the defaults of the new code, and keep every other default that remains true); the Files lines. The plan reads as if T12 had always been this way: the section never mentions a revision, an earlier version, a change of mind, "now", "no longer", "had been", "was changed" or this defect (the checker has a PROCESS rule against words that tell how the plan was made). Step 5 follows the rule of the writer prompt: the @@MUTATIONS@@ paragraph, then one or two sentences naming the kinds of change tried and, if a test or file was cut as redundant, one sentence of evidence; NO history of how the list grew ("run first against", "the steps had been named", "three cuts followed ... from the matrix"): the present Step 5 has four paragraphs of that kind: replace them by the rule. The Limits keep what remains unverified and what was not tried. Nothing in the project (src, tests) cites a section number of the design, the contract or the plan.',
  '',
  ENV_BLOCK,
  '',
  'LOG: append one line to ' + PRIV + '/work/T12/revise.log when you finish each of: contract read (and your reading confirmed or not), tests written, red run saved, code written, green, mutations, section expanded.',
  '',
  'RETURN the structured result. contract_changes: the complete list for the result file of the task (the ten of the finished task that remain true, edited where the revision changes them, plus the new ones: {name, was, now, why}); notes_for_later_tasks: the notes of the finished task that remain true plus the new ones a later task needs (T34 builds retention ratio splits through the same function; T26, T27 and T32 add entries to the same files); defaults_text: the new sentence of Limits about the defaults taken where the contract is silent.',
].join('\n')

const VERIFIER_CODE = [
  'You are an INDEPENDENT verifier of a revision of task T12 of the implementation plan for the Python package analyst-iv-diagnose. A writer has changed the code, the tests and the section of T12 in the private copy ' + PRIV + ' so that ratio splits follow the top-segments cut of the committed contract. Trust no report of that writer: you have not been given one, and you must not look for one (do not read ' + PRIV + '/work/T12/revise.log or any result file of the writer; read the code and run it). Your job is to find what is wrong.',
  '',
  'What the committed contract demands. Read these places yourself in ' + CONTRACT + ' (never in contract/CONTRACT.md of the scratch folder):',
  CONTRACT_PLACES.split('\n').slice(1).join('\n'),
  'In short: a ratio dimension with more than top_segments (10) values gets entries for its 10 largest segments by rank (greatest abs(rate_term_pp), ties by name) and for "<dimension>=(other)" that holds the rest; the printed table holds every row; the blocker segments_outside_top (with its text of 9.5 and its numbers) is given as for an additive dimension; the crossed cells of a ratio are effects only. The contract does not define the (other) row of a ratio nor a cuts entry for a ratio; the writer was told to take these defaults: numerators and denominators summed over the folded rows; denominator_change and its percent from the sums (no percent when the summed base denominator is 0); pooled rates (and, when the pooled denominator of one window is 0, the rule of 4.5: the group takes the other window\'s rate, rate change 0); rate_term_pp the SUM of the folded terms; shares summed; no rank entry for (other); one more entry "cuts" (cnt) in the whole of each ratio dimension (not for the crossed cells), 0 when nothing is cut. Judge whether these defaults are sound against 4.5; say so if one is not.',
  '',
  'What to do:',
  '1. State in your own words what a ratio split of 12 segments must write. Then, apart from the project\'s code (use Python fractions; do not import analyst_iv_diagnose.decompose for the expected figures), derive the expected 13 statistics of the 10 largest segments and of the (other) row for at least four tables of your own making: (a) 12 segments with distinct rate terms; (b) a tie at the cut (two segments with equal abs(rate_term_pp) across the boundary: ties by name); (c) folded segments of which one has users in one window only (entry and exit); (d) a folded group whose pooled denominator is 0 in one window, and one whose pooled base denominator is 0 (percent change). Run the project\'s own entry point on each (the helpers of tests/test_ratio_pipeline.py show how a table and a header are written and prepared; prepare/run_diagnosis/main) and compare every entry\'s text, value, unit and place in the order of the ids.',
  '2. Print the report of the command for the 12-segment table and read it as a person: are all 12 rows printed? is the (other) row printed as a row? does a line say how many values lie beyond the top? does the blocker appear under Not shown with the text and numbers of 9.5? The reversal flag, entry_exit and the two effects: are they those of all the rows?',
  '3. Boundaries and regressions: exactly 10 segments; 11; two dimensions (one cut, one not); the crossed split with many cells; a funnel; the case\'s additive ledger and an additive table with 12 segments are UNCHANGED (write a script that runs the same input through the era copy of the task (' + ERA + ': set PYTHONPATH to ' + ERA + '/src, which holds only the five changed modules, so put the private project\'s other modules after it, or copy the private project to a scratch folder under ' + PRIV + '/verify and overwrite those five files with the era versions) and through the revised project, and diffs every entry); the ids of the case; a failed check (a partial window) withholds all of a cut dimension and gives no blocker; a ratio dimension whose names collide with the text "(other)" or hold "=" and "|" and ";"; a ratio table whose counts are not whole (the class of the counts of the (other) row).',
  '4. The whole suite and the linter in the private project (the commands are in ENVIRONMENT below).',
  '5. Read the whole diff of the five modules and the tests against the era copy (diff -u ' + ERA + '/src/analyst_iv_diagnose/<file> ' + PROJ + '/src/analyst_iv_diagnose/<file>): flag any change that the defect does not need, logic that duplicates an existing helper, dead code, a comment that is wrong, a test that repeats another, and a test whose typed figures were evidently copied from the code\'s output (check three typed figures by your own arithmetic).',
  '',
  'Report each defect with a reproduction (the input, the observed output, the expected one) and a severity: major (a wrong figure, a breach of the contract, a crash, a regression), minor, nit. Say what you checked and what you did not. Write scratch files only under ' + PRIV + '/verify/ .',
  '',
  ENV_BLOCK,
].join('\n')

const VERIFIER_SECTION = [
  'You are an INDEPENDENT reader of a plan section. The plan is the implementation plan for the Python package analyst-iv-diagnose; it is read and executed by a person who has only the repository, the committed design (' + DESIGN + ') and contract (' + CONTRACT + '), and the plan. The section ' + PRIV + '/sections/T12.md (task T12, "Ratio and funnel through the pipeline") has just been revised, together with its template ' + PRIV + '/sections/T12.tpl.md and the files it quotes in the private project ' + PROJ + '. Trust no report of the writer (you have none): read the files. Your job is to find what is wrong in the section.',
  '',
  'The change that was made, so that you can check it was made everywhere: ratio splits now follow the top-segments cut of the contract (the 10 largest segments by rank get entries and the rest are folded into "<dimension>=(other)"; the printed table still holds every row; the blocker segments_outside_top is given for a ratio dimension; the whole of a ratio dimension has one more entry, cuts). The section must read as if T12 had always been like this.',
  '',
  'What to do:',
  '1. Run the checker: env ' + ENVV + ' python3 ' + TOOLS + '/check_sections.py ' + PRIV + '/sections/T12.md , and re-expand the template into a scratch file under ' + PRIV + '/verify/ with  env ' + ENVV + ' python3 ' + TOOLS + '/embed.py ' + PRIV + '/sections/T12.tpl.md  and diff it with the section (a difference means the section is not what the template makes; the lead rewrites only the paths of the @@INCLUDE@@ lines).',
  '2. Check every sentence of the prose against the files it quotes and the tests: the counts of tests and rows (pytest --collect-only -q on the two test files, in the private project with PYTHONPATH=' + PROJ + '/src and the venv python ' + PY + '); each Guards cell: does the test do what the cell says (read the test)? each figure typed in the prose against the test file; each "Missed without it" claim: is it true (could the named wrong code pass the test)? Step 2: the quoted failing output and the sentence that counts the failing rows against ' + PRIV + '/sections/T12.red.txt and the test files (re-run the failing run the way the writer did, with the harness ' + PRIV + '/work/T12/unedit.py, if you can). Step 3: the description of the files against the files. Step 5: the numbers of the first paragraph against ' + PRIV + '/work/T12/mutations.json; the prose after it follows the rule (kinds of change tried; if a test was cut as redundant, one sentence of evidence; NO history of how the list was made).',
  '3. Limits: every default that the code takes where the contract is silent is stated; nothing is stated as a default that the code does not take; the old claim that a ratio dimension writes every segment with no top and no (other) is gone from the section and from the quoted files\' docstrings and comments.',
  '4. Words: the plan must never tell how it was produced or revised. Flag every phrase that does ("had been", "first run", "was changed", "no longer", "now" as in a change of state, "the writer", "earlier version", "revision", "the sandbox", the notes), every scratch, sandbox or absolute path, any section number of the design, contract or plan cited inside a quoted src or tests file (comments, docstrings, messages), any placeholder.',
  '5. Whether the contract changes and the deviations are all true and complete: diff the five modules and the test files against the era copy (' + ERA + ') and list every public signature or behaviour change; the section\'s "Modify" and "Depends on" lines; whether the section\'s statements about the contract (cites of its sections) resolve in the COMMITTED contract (the numbers 3.1, 3.4, 4.5, 5, 9.5, 10 and the like: open the committed file and check that each cited number says what the section says it says).',
  '',
  'Report each defect with its place (line of the section or file) and a severity: major (a false statement, a count that is wrong, a missing change, a replay failure), minor, nit. Say what you checked and what you did not. Write scratch files only under ' + PRIV + '/verify/ .',
  '',
  ENV_BLOCK,
].join('\n')

const REVISER_SCHEMA = {
  type: 'object',
  properties: {
    ok: { type: 'boolean', description: 'false when the contract does not say what the task was told it says, or the work could not be done' },
    summary: { type: 'string' },
    files_changed: { type: 'array', items: { type: 'string' } },
    whole_suite_passed: { type: 'integer' },
    whole_suite_failed: { type: 'integer' },
    ruff_clean: { type: 'boolean' },
    mutations_total: { type: 'integer' },
    mutations_refused: { type: 'integer' },
    mutations_not_refused: { type: 'array', items: { type: 'object', properties: { change: { type: 'string' }, reason: { type: 'string' } }, required: ['change', 'reason'] } },
    contract_changes: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, was: { type: 'string' }, now: { type: 'string' }, why: { type: 'string' } }, required: ['name', 'was', 'now', 'why'] } },
    deviations: { type: 'array', items: { type: 'string' } },
    notes_for_later_tasks: { type: 'array', items: { type: 'string' } },
    unverified: { type: 'array', items: { type: 'string' } },
    defaults_text: { type: 'string' },
    could_not_do: { type: 'array', items: { type: 'string' } },
  },
  required: ['ok', 'summary', 'files_changed', 'whole_suite_passed', 'whole_suite_failed', 'ruff_clean', 'mutations_total', 'mutations_refused', 'mutations_not_refused', 'contract_changes', 'deviations', 'notes_for_later_tasks', 'unverified', 'defaults_text', 'could_not_do'],
}

const VERIFIER_SCHEMA = {
  type: 'object',
  properties: {
    no_major_defect: { type: 'boolean' },
    summary: { type: 'string' },
    defects: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string' },
          severity: { type: 'string', enum: ['major', 'minor', 'nit'] },
          where: { type: 'string' },
          what: { type: 'string' },
          reproduction: { type: 'string' },
        },
        required: ['id', 'severity', 'where', 'what', 'reproduction'],
      },
    },
    checked: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['no_major_defect', 'summary', 'defects', 'checked', 'not_checked'],
}

phase('Revise')
const revised = await agent(REVISER, { label: 'revise:T12', phase: 'Revise', schema: REVISER_SCHEMA })
if (!revised) return { stopped: 'the reviser returned nothing' }
if (!revised.ok) return { stopped: 'the reviser says the contract does not say what it was told', revised }
log(`reviser done: suite ${revised.whole_suite_passed} passed, ${revised.whole_suite_failed} failed; ruff ${revised.ruff_clean}; mutations ${revised.mutations_refused}/${revised.mutations_total}`)

phase('Verify')
const [code, section] = await parallel([
  () => agent(VERIFIER_CODE, { label: 'verify:code', phase: 'Verify', schema: VERIFIER_SCHEMA }),
  () => agent(VERIFIER_SECTION, { label: 'verify:section', phase: 'Verify', schema: VERIFIER_SCHEMA }),
])
return { revised, code, section }
