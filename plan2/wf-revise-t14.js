export const meta = {
  name: 'revise-t14-pooled-rate',
  description: 'Revise the finished task T14 in a private copy so that the window value of a rate series is the sum of the numerators over the sum of the denominators (committed contract 4.1), then verify the revision with two independent agents',
  phases: [
    { title: 'Revise', detail: 'one writer changes the code, the tests, the mutation record and the section of T14 in a private copy' },
    { title: 'Verify', detail: 'one verifier attacks the code against the contract, one reads the section; neither sees the writer conclusions' },
  ],
}

const SC = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad'
const P2 = `${SC}/plan2`
const REPO = '/home/user/ai-product-analytics-lab'
const CONTRACT = `${REPO}/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md`
const DESIGN = `${REPO}/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-design.md`
const PRIV = `${P2}/work/revise-t14`
const PROJ = `${PRIV}/sandbox/analyst-iv-diagnose`
const PY = `${P2}/sandbox/analyst-iv-diagnose/.venv/bin/python`
const ERA = `${P2}/work/era/T14`
const TOOLS = `${P2}/tools`
const WRITER_PROMPT_FILE = `${P2}/wf-build.js`
const ENVV = `PLAN_SANDBOX=${PRIV}/sandbox PLAN_WORK=${PRIV}/work PLAN_PROJECT=analyst-iv-diagnose PLAN_CONTRACT=${CONTRACT} PLAN_BASELINE=${P2}/base`

const CONTRACT_PLACES = [
  'The places of the COMMITTED contract (' + CONTRACT + ') that decide this; read them in the file, never in the file contract/CONTRACT.md of the scratch folder (other numbering):',
  '- 4.1, Windows and window values: "A window\'s value: additive, the sum or the mean of its daily values (aggregation), or the table\'s period value (as_given); ratio, the sum of the numerators over the sum of the denominators; funnel, users at the last step over users at the first; retention at an age, the sum of retained over the sum of cohort_size of the cohorts of the window."',
  '- 4.2, Usual range: windows of the same length stepping back 7 days give the values V0 (current), V1 (base), V2, ...; the current change is c = V0 / V1 - 1 for an additive series and c = V0 - V1 for a ratio or retention series; the earlier changes are the same quantity between V_j and V_(j+1).',
  '- 3.4 (the family range), 4.5 (ratio metrics and the funnel: the overall rate R_t = sum a / sum b, and the funnel as the product of the step rates), 4.6 and 4.7 (retention: the totals at an age).',
].join('\n')

const ENV_BLOCK = [
  'ENVIRONMENT (use exactly this; write nowhere except under ' + PRIV + '/):',
  '- The private project is ' + PROJ + ' (a copy of the build sandbox as T14 left it; slice 1 is the symlink ' + PRIV + '/sandbox/analyst-iv, read only). Python of the project venv: ' + PY + ' . Run pytest like this (PYTHONPATH puts the private source first; the editable install of that venv points at the LIVE sandbox, which another writer is changing right now and which you must never edit or rely on): cd ' + PROJ + ' && PYTHONPATH=' + PROJ + '/src PYTHONDONTWRITEBYTECODE=1 PYTEST_ADDOPTS="-p no:cacheprovider" RUFF_NO_CACHE=true ' + PY + ' -m pytest <files> -q . Lint: the same environment with  -m ruff check src tests  (line length 100). Here, in the private copy, you MAY run the whole suite (the writers rule against it is about the live sandbox).',
  '- The files of T14 as the task finished (src/... and tests/..., never edit them) are in ' + ERA + ' : the baseline for every diff. The live sandbox, the live sections and status folders, the repository and final.json are not yours: do not write to them, do not run git commands that change anything.',
  '- The record of the finished task (its contract changes, notes, deviations, unverified items) is ' + PRIV + '/status/T14.result.json : read it.',
  '- Plan tools (env for all of them: ' + ENVV + '): expand the template with  cd ' + PRIV + ' && env ' + ENVV + ' python3 ' + TOOLS + '/embed.py ' + PRIV + '/sections/T14.tpl.md > ' + PRIV + '/sections/T14.md ; check it with  env ' + ENVV + ' python3 ' + TOOLS + '/check_sections.py ' + PRIV + '/sections/T14.md  (it compares every quoted file with the private project and applies the form rules). The template quotes the failing run by an @@INCLUDE <absolute path> lines=A-B@@ line: in the template write the PRIVATE path ' + PRIV + '/sections/T14.red.txt there (the lead rewrites it to the live path when the revision is installed).',
  '- The harness of T14 (mutate.py with its absolute path P at the top, mutations_t14.py with the hand-made changes and their anchors, notes.txt, the folder pre = the project as it stood before the task, red_raw.txt, ...) is copied to ' + PRIV + '/work/T14/ (without its big scratch folders mut, world, cov, tmp: mutate.py --setup builds them again). Adapt its paths to the private project there (P becomes ' + PRIV + ' and S the private project) and never run the copy of the live one.',
  '- The machine has 4 CPUs: run at most 2 pytest processes at a time. Foreground sleep is blocked: run long commands with a timeout or in the background and poll their output files. Python 3.12.',
].join('\n')

const REVISER = [
  'You revise ONE finished task, T14 ("Rank, the usual range, looks and the range table"), of the implementation plan for the Python package analyst-iv-diagnose. The plan is a document that a person who has only the repository and the committed design and contract can execute step by step: tests first, the implementation files quoted whole, then evidence. Each section is made from tested real files: a template with markers (@@FILE path@@, @@INCLUDE path lines=A-B@@, @@RUN cmd@@, @@CMD cmd@@, @@MUTATIONS@@) is expanded by tools/embed.py. The writer of T14 followed the method, the forms and the rules of the prompt text in the function writerPrompt of ' + WRITER_PROMPT_FILE + ' (lines 200 to 288: READ IT FIRST and treat every rule in it as binding for everything you write or change, except the rule about the shared sandbox and the whole suite: you work in a private copy); the task is finished and you change only what the defect below requires. Another writer is building the next task (T15, which edits gates.py) in the live sandbox at the same time: you work only in the private copy and you do not touch gates.py, tables.py or report.py.',
  '',
  'THE DEFECT. T14 ranks a series from its daily series. For a series of kind "rate" (a ratio headline, a funnel headline, later a retention series) rank._window_values takes the MEAN OF THE DAILY RATES of each window, and the section says under Limits that the contract is silent. The committed contract is not silent: the value of a window of a ratio is the sum of the numerators over the sum of the denominators, and of a funnel the users at the last step over the users at the first.',
  CONTRACT_PLACES,
  'The two differ whenever the daily denominators differ within or between windows (one busy day, a weekend, a campaign). The lead measured it on the finished code: ' + PRIV + '/probe_ratio_window.py (run it from the project root with PYTHONPATH=<project>/src:<project> and the venv python) writes a table of day-1 retention with a one-day spike of installs in the current week (1,000 installs a weekday at 9%, 5,000 on one Wednesday at 5%, 400 a weekend day at 14%, against 1,000 at 10% and 400 at 15% in the base week). The ledger says: movement change_pp -0.033223 (the rate 10.69% to 7.37%) and range W1 current -0.015714 for the SAME pair of windows: one report prints two different changes. After the fix the range current of that table must be exactly the movement change_pp (-0.033223), as exact fractions, for a ratio headline and for a funnel headline.',
  '',
  'IF YOUR READING OF THE CONTRACT DIFFERS from the above (the window value of a rate is not the pooled one, or something in the specification below cannot be done as stated), change nothing and return ok false with the reason, quoting the contract words.',
  '',
  'WHAT TO BUILD (the smallest change that does it; read the code first: decompose.py analyse, _analyse_funnel, _daily_sums and _daily_rates; diagnose.py prepare; computed_table.py Computed and total_ranges; rank.py series_range and _window_values):',
  '1. decompose.py: `Analysis` gains the field `denominators: Mapping[str, Mapping[date, Fraction]]`, the daily denominators of the series of `daily`: the same keys and exactly the same days as `daily` (a day with a denominator of 0 has no daily rate and so has no entry in either), for a ratio headline the day sums of the denominator column of each key, for a funnel headline the users at the first step by day for the one key that `daily` keeps ("all"), and an empty mapping for an additive headline. Build the sums of numerators and denominators once and use them for both the rates and the denominators (no second pass over the rows). Add the field to the three places that build an Analysis.',
  '2. diagnose.py: the call that builds `Computed` passes `denominators=analysis.denominators`.',
  '3. computed_table.py: `Computed` gains `denominators: Mapping[str, Mapping[date, Fraction]] = field(default_factory=dict)` right after `daily`, and `total_ranges` gives `series_range` the denominators of the series "all" when the headline is a rate. A series that `Computed.ranges` holds is built by a later task, which passes its own denominators.',
  '4. rank.py: `series_range` gains the keyword `denominators: Mapping[date, Fraction] | None = None` (before or after `age` as reads best; keyword only). A series of kind "rate" needs it: when it is None, raise ValueError with a message that says a rate needs its daily denominators (the old mean of the daily rates must not stay as a silent fallback: a series that has no denominators has no value for a window). `_window_values` takes it for a rate: the value of a window is the sum over its days of rate x denominator (the numerator of the day) divided by the sum of the denominators, which is the contract sum of the numerators over the sum of the denominators; for an additive series it is unchanged. A day of a window that has a rate but no denominator is an error of the caller (a ValueError that names the day is enough). Everything that says "mean of its daily rates" goes: the docstrings of series_range and _window_values, the comment on Kind, and the Limits and prose of the section. The onset (find_onset) reads the daily values and stays as it is.',
  '5. The tests of T14 that call series_range for a rate, and any other test that builds a rate series by hand, pass denominators (equal ones where the test does not care, so that their typed figures do not move).',
  '6. Nothing else changes: not tables.py, gates.py, report.py, locations.py, parameters.py, any other task file, the entries or their order. On every table whose daily denominators are equal the whole ledger and the whole report stay byte for byte what they were (show that, see the verification below).',
  '',
  'TESTS (the rules: a test earns its place by guarding behaviour; prefer one parametrized test to several; every expected figure is typed by hand from exact arithmetic done apart from the code, with Python fractions, never copied from the code output; the CLAUDE.md of the repository asks to keep as little as possible). Add as few tests as guard the new behaviour and change the existing ones that the new keyword changes: (a) one pipeline test, parametrized over a ratio table and a funnel table whose daily denominators (daily users at the first step) are uneven, with a spike day in the current week as in the probe, through prepare: the entry range W1 all current has exactly the text and unit of the entry movement all change_pp, and both are typed (the probe gives -0.033223 for its table; type the figures of YOUR tables from exact arithmetic) and the base window W0 is typed too for the case where the denominators of the base differ from those of the window before it; this one test covers the denominators of decompose, the field of Computed, the call of total_ranges and the pooled arithmetic; (b) series_range itself, called with denominators that differ from day to day and between windows: the current change and the earlier ones typed from exact arithmetic (one window must have the mean of its rates different from its pooled rate: say in the Guards cell by how much), the median and the position that follow; (c) a rate with no denominators raises ValueError (and an additive series needs none). Fold (b) and (c) into an existing parametrized test where that is natural. Keep every other figure of the file as it is.',
  '',
  'EVIDENCE (Step 5). The record ' + PRIV + '/work/T14/mutations.json must describe the revised code: re-run the whole catalogue of hand-made changes with the harness (mutate.py and mutations_t14.py, adapted to the private project; re-anchor the changes whose text you changed; drop a change that no longer exists and say so) and add the changes that the new code needs, for example: the denominators ignored (the mean of the daily rates again), the denominators of the wrong day or window, the sum of the denominators over a different window than the sum of the numerators, the rate not multiplied by its denominator, the funnel denominator taken at the last step instead of the first, the ratio denominators taken from the numerators, the field not passed by diagnose.py or by total_ranges, the keyword made optional with a silent fallback, the wrong error for a rate with none. Each change is made on its own on a private copy of the project and undone; the tests are run against it (the harness does it); a change that no test refuses stays in the record with the reason. The record is a JSON list of {change, caught_by, caught}; embed.py makes the first paragraph of Step 5 from it, so no number of that paragraph is typed.',
  '',
  'THE SECTION. Update ' + PRIV + '/sections/T14.tpl.md (the template) and expand it to ' + PRIV + '/sections/T14.md. The task now modifies two more files that it quotes whole in Step 3 (decompose.py and diagnose.py, replacing the quotes of the earlier tasks, like the five it quotes already): the Files lines (Modify), Depends on (T11 created the arithmetic of decompose.py and T10 and T12 diagnose.py: say what is used from each), the prose of Step 3 (what the denominators are, where they come from, who passes them, the pooled value and why: one short paragraph), the Step 6 commit (git add lists every file the task changes). What the revision changes must be changed everywhere it is said: Why; the lines that count the tests and the rows (pytest --collect-only -q); the Guards and Missed-without-it cells of the changed and added tests; Step 2 (the failing run is redone the way the writer did it: the revised test file against the copy of the project as it stood before the task, ' + PRIV + '/work/T14/pre, with the path of that copy renamed to the project path in the saved text, see red_raw.txt and the saved T14.red.txt; the quoted line range of the @@INCLUDE@@ line and the sentence that explains the failure are checked against the new output); Step 5; Limits: the default "a rate\'s value in a window is the mean of its daily rates" and the item "Not tried: a ratio table whose daily denominators differ" are false after the change: replace them by what is true (state the defaults the code takes where the contract is silent, for example that a day whose denominator is 0 has no rate and counts as a day missing from the series, that a series of a later task passes its own denominators, and what was not tried), and keep every other limit that remains true. The plan reads as if T14 had always been like this: the section never mentions a revision, an earlier version, a change of mind, "now", "no longer", "had been", "was changed" or this defect (the checker has a PROCESS rule against words that tell how the plan was made). Step 5 follows the rule of the writer prompt: the @@MUTATIONS@@ paragraph, then one or two sentences naming the kinds of change tried and, if a test or file was cut as redundant, one sentence of evidence; NO history of how the list grew. Nothing in the project (src, tests) cites a section number of the design, the contract or the plan.',
  '',
  ENV_BLOCK,
  '',
  'LOG: append one line to ' + PRIV + '/work/T14/revise.log when you finish each of: contract read (and your reading confirmed or not), tests written, red run saved, code written, green, mutations, section expanded.',
  '',
  'RETURN the structured result. contract_changes: the complete list for the result file of the task (the three of the finished task that remain true, plus the new ones: {name, was, now, why}: decompose.Analysis.denominators, computed_table.Computed.denominators, rank.series_range keyword denominators and its rule for a rate); notes_for_later_tasks: the notes of the finished task that remain true (read them in the record) edited where the revision changes them, plus the new ones a later task needs (T26 and T27 give series of a change log scope to series_range through Computed.ranges, and must pass the denominators of the series from Computed.denominators[seg]; T33 and T34 give the retention total at an age, whose denominators are the sizes of the cohorts of the window); deviations: those of the finished task that remain true (the second one, about the mean of the daily rates, is gone); unverified: those that remain true plus the new ones; defaults_text: the new sentence of Limits about the defaults taken where the contract is silent.',
].join('\n')

const VERIFIER_CODE = [
  'You are an INDEPENDENT verifier of a revision of task T14 of the implementation plan for the Python package analyst-iv-diagnose. A writer has changed the code, the tests and the section of T14 in the private copy ' + PRIV + ' so that the value of a window of a rate series (a ratio headline, a funnel headline) is the sum of the numerators over the sum of the denominators of the window, as the committed contract says, instead of the mean of the daily rates. Trust no report of that writer: you have not been given one, and you must not look for one (do not read ' + PRIV + '/work/T14/revise.log or any result file of the writer; read the code and run it). Your job is to find what is wrong.',
  '',
  'What the committed contract demands. Read these places yourself in ' + CONTRACT + ' (never in contract/CONTRACT.md of the scratch folder):',
  CONTRACT_PLACES.split('\n').slice(1).join('\n'),
  'In short: V (the value of a window) of a ratio is the sum of its numerators over the sum of its denominators, of a funnel the users at the last step over the users at the first; the change of a rate series is V0 - V1 (points), of an additive one V0 / V1 - 1; the movement family of the same run already says the same V0 - V1 for the headline (decompose.movement). The writer was told: Analysis gets the field denominators (same keys and days as daily, empty for an additive headline), Computed gets the field denominators, total_ranges passes those of "all", series_range gets the keyword denominators which a rate requires (ValueError when None), and the window value of a rate is the sum of rate x denominator over the sum of the denominators.',
  '',
  'What to do:',
  '1. Apart from the project code (use Python fractions; do not import analyst_iv_diagnose.decompose or rank for the expected figures), derive the expected V0, V1, V2, ... and the changes of at least five tables of your own making, and compare with what the project writes: (a) a ratio table (written as a file as the helpers of tests/test_ratio_pipeline.py and tests/test_rank.py show: a header, a breakdown of period,platform,numerator,denominator over at least 6 weeks of days) whose current week has a spike day; (b) a ratio table with equal daily denominators (the figures must equal those of the era copy); (c) a funnel table (period,platform and the users at each step) with uneven daily users; (d) a ratio table with two dimensions; (e) a ratio table in which a day of the history has a denominator of 0 (decide from the contract what must happen and say whether the code does it: the daily series has no rate for that day). In each, the entry range W1 all current must equal the entry movement change_pp (text and unit), W0 must be the change of the base window against the one before it, and the earlier changes must be those of the earlier windows (min, max, median, position, n).',
  '2. Differential run against the era copy: write a script that runs the SAME inputs through the era project (copy ' + ERA + ' src and tests next to the private project\'s pyproject into a scratch folder under ' + PRIV + '/verify and run from there with its own PYTHONPATH) and through the revised project, and diffs the whole rendered ledger and the report of the command: for the case (additive), for every additive fixture of the tests, and for ratio and funnel tables with EQUAL daily denominators there must be no difference at all; for a table with unequal denominators only the entries of the family range (and the lines that print them, the looks, the blockers that read them) may differ, and then the range current must equal the movement change.',
  '3. Boundaries: a series with exactly 4 earlier changes and with 19; a window with a day missing in the middle of the history (the history stops there, as before); a base window whose value is 0 for a rate (a change from 0 is defined for a rate: V0 - V1; check what the code does and whether it is what the contract says); a rate series whose denominators are huge integers or fractions; a key of daily without a key in denominators; series_range called with denominators for an additive series; the day grain (day_vs_week_earlier: no onset, the history of the same weekday) for a ratio table.',
  '4. The whole suite and the linter in the private project (commands below), and the coverage of the changed lines by the tests (a line trace is enough: every executable line that the revision adds or changes must be run by a test, and say which test).',
  '5. Read the whole diff of the source files and the tests against the era copy (diff -u ' + ERA + '/src/analyst_iv_diagnose/<file> ' + PROJ + '/src/analyst_iv_diagnose/<file>): flag any change that the defect does not need, logic that duplicates an existing helper, dead code, a comment that is wrong or still says the mean of the daily rates, a test that repeats another, and a test whose typed figures were evidently copied from the code output (check three typed figures of the new tests by your own arithmetic, and say which).',
  '',
  'Report each defect with a reproduction (the input, the observed output, the expected one) and a severity: major (a wrong figure, a breach of the contract, a crash, a regression), minor, nit. Say what you checked and what you did not. Write scratch files only under ' + PRIV + '/verify/ .',
  '',
  ENV_BLOCK,
].join('\n')

const VERIFIER_SECTION = [
  'You are an INDEPENDENT reader of a plan section. The plan is the implementation plan for the Python package analyst-iv-diagnose; it is read and executed by a person who has only the repository, the committed design (' + DESIGN + ') and contract (' + CONTRACT + '), and the plan. The section ' + PRIV + '/sections/T14.md (task T14, "Rank, the usual range, looks and the range table") has just been revised, together with its template ' + PRIV + '/sections/T14.tpl.md and the files it quotes in the private project ' + PROJ + '. Trust no report of the writer (you have none): read the files. Your job is to find what is wrong in the section.',
  '',
  'The change that was made, so that you can check it was made everywhere: the value of a window of a rate series is now the sum of the numerators over the sum of the denominators (contract 4.1) and no longer the mean of the daily rates; for that, decompose.py (Analysis.denominators) and diagnose.py are modified by this task as well as the five files it modified before, computed_table.py has Computed.denominators and passes them in total_ranges, and rank.series_range takes the keyword denominators, which a rate requires. The section must read as if T14 had always been like this.',
  '',
  'What to do:',
  '1. Run the checker: env ' + ENVV + ' python3 ' + TOOLS + '/check_sections.py ' + PRIV + '/sections/T14.md , and re-expand the template into a scratch file under ' + PRIV + '/verify/ with  env ' + ENVV + ' python3 ' + TOOLS + '/embed.py ' + PRIV + '/sections/T14.tpl.md  and diff it with the section (a difference means the section is not what the template makes; the lead rewrites only the path of the @@INCLUDE@@ line).',
  '2. Check every sentence of the prose against the files it quotes and the tests: the counts of tests and rows (pytest --collect-only -q on the test file, in the private project with PYTHONPATH=' + PROJ + '/src and the venv python ' + PY + '); each Guards cell: does the test do what the cell says (read the test)? each figure typed in the prose against the test file; each "Missed without it" claim: is it true (could the named wrong code pass the test)? Step 2: the quoted failing output and the sentence that explains the failure against ' + PRIV + '/sections/T14.red.txt and the test file (re-run the failing run the way the writer did: the revised test file against the copy of the project before the task, ' + PRIV + '/work/T14/pre, if you can). Step 3: the description of the files against the files. Step 5: the numbers of the first paragraph against ' + PRIV + '/work/T14/mutations.json; the prose after it follows the rule (kinds of change tried; if a test was cut as redundant, one sentence of evidence; NO history of how the list was made).',
  '3. Limits: every default that the code takes where the contract is silent is stated; nothing is stated as a default that the code does not take; the old claim that a rate window value is the mean of its daily rates is gone from the section and from the docstrings and comments of the quoted files; the items "Not built here" and "Not tried" are true.',
  '4. Words: the plan must never tell how it was produced or revised. Flag every phrase that does ("had been", "first run", "was changed", "no longer", "now" as in a change of state, "the writer", "earlier version", "revision", "the sandbox", the notes), every scratch, sandbox or absolute path, any section number of the design, contract or plan cited inside a quoted src or tests file (comments, docstrings, messages), any placeholder.',
  '5. Whether the contract changes and the deviations are all true and complete: diff the source files and the test file against the era copy (' + ERA + ') and list every public signature or behaviour change; the section "Modify" and "Depends on" lines (every file the task changes is listed, quoted whole in Step 3 and in the git add of Step 6); whether the section statements about the contract (cites of its sections) resolve in the COMMITTED contract (open the committed file and check that each cited number says what the section says it says).',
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
const revised = await agent(REVISER, { label: 'revise:T14', phase: 'Revise', schema: REVISER_SCHEMA })
if (!revised) return { stopped: 'the reviser returned nothing' }
if (!revised.ok) return { stopped: 'the reviser says the contract does not say what it was told', revised }
log(`reviser done: suite ${revised.whole_suite_passed} passed, ${revised.whole_suite_failed} failed; ruff ${revised.ruff_clean}; mutations ${revised.mutations_refused}/${revised.mutations_total}`)

phase('Verify')
const [code, section] = await parallel([
  () => agent(VERIFIER_CODE, { label: 'verify:code', phase: 'Verify', schema: VERIFIER_SCHEMA }),
  () => agent(VERIFIER_SECTION, { label: 'verify:section', phase: 'Verify', schema: VERIFIER_SCHEMA }),
])
return { revised, code, section }
