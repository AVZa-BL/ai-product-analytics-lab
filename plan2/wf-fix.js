export const meta = {
  name: 'analyst-iv-diagnose-fix',
  description: "Fix the accepted critique findings of the slice 2 plan test-first at the source, re-attack the verifier until two rounds in a row find nothing new, run the repository's mutation tool on the package, refresh the evidence, rebuild the plan and repair what its replay finds",
  phases: [
    { title: 'Fix', detail: 'one fixer per fix group, one after another: failing test or reproducer first, then the fix, then the records and sections of every touched task written again' },
    { title: 'Reattack', detail: 'attackers by strategy try to get a claim past the repaired verifier or a good sentence refused; a fixer repairs each class found; repeat until two rounds in a row find nothing new' },
    { title: 'Mutation', detail: "the repository's mutation tool runs on the package in a throwaway copy of the repository; every survivor is a real gap (a test is added), an equivalent change or an explained limit" },
    { title: 'Refresh', detail: 'whole suite, lint, quote check, records and data files rewritten from the new runs; the document rebuilt' },
    { title: 'Replay', detail: 'the rebuilt document is replayed mechanically in a fresh copy of the base repository; real defects are repaired at their source' },
  ],
}

const SC = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad'
const P2 = `${SC}/plan2`
const REPO = '/home/user/ai-product-analytics-lab'
const DESIGN = `${REPO}/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-design.md`
const CONTRACT = `${REPO}/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md`
const CASE = `${REPO}/analyst-iv-diagnose/docs/design/case`
const PLAN = `${REPO}/analyst-iv-diagnose/docs/plans/2026-12-03-analyst-iv-diagnose-replayable-plan.md`
const SANDBOX = `${P2}/sandbox`
const PROJECT = `${SANDBOX}/analyst-iv-diagnose`
const BASE = `${P2}/base`
const TOOLS = `${P2}/tools`
const SECTIONS = `${P2}/sections`
const STATUS = `${P2}/status`
const WORK = `${P2}/work`
const ASSEMBLY = `${P2}/assembly`
const CRIT = `${P2}/critique`
const NOTES = ['crosscheck', 'slice1-tree', 'contract-modules', 'oracle-reuse', 'conventions'].map(t => `${P2}/ground/${t}.md`)
const OWNER = (args && args.ownerDecisions) ? args.ownerDecisions : `none beyond ${P2}/decisions.txt`
const GROUPS = (args && args.fixGroups) ? args.fixGroups : []
const DEFERRED = (args && args.deferred) ? args.deferred : []
const CRITIQUE_SUMMARY = (args && args.critiqueSummary) ? args.critiqueSummary : ''
const CRITIQUE = (args && args.critique) ? args.critique : null // {critics: [{lens, findings}], findings, refuted, rejected, asked}
const FINDINGS = (args && args.findings) ? args.findings : []       // the standing findings of the critique, in full (the critique result's "standing")
const RUN_REATTACK = !(args && args.reattack === false)
const RUN_MUTATION = !(args && args.mutation === false)
const MUT_MODULES = (args && args.mutationModules) ? args.mutationModules : []
const MAX_ROUNDS = (args && args.maxAttackRounds) ? args.maxAttackRounds : 5

// The numbers of the section "How this plan was reviewed" are typed once, below, from these arguments: they must add up before any work starts.
if (!GROUPS.length) throw new Error('args.fixGroups is empty: nothing to fix')
if (!CRITIQUE) throw new Error('args.critique is missing: {critics: [{lens, findings}], findings, refuted, rejected, asked}')
const groupFindingIds = Array.from(new Set(GROUPS.flatMap(g => g.finding_ids)))
const missingFindings = groupFindingIds.filter(id => !FINDINGS.some(f => f.id === id))
if (missingFindings.length) throw new Error(`args.findings lacks the findings ${missingFindings.join(', ')} that the fix groups name`)
const criticSum = CRITIQUE.critics.reduce((n, c) => n + c.findings, 0)
if (criticSum !== CRITIQUE.findings) throw new Error(`the critics' findings add up to ${criticSum}, args.critique.findings says ${CRITIQUE.findings}`)
const accounted = CRITIQUE.refuted + CRITIQUE.rejected + groupFindingIds.length + DEFERRED.length + CRITIQUE.asked
if (accounted !== CRITIQUE.findings) throw new Error(`${CRITIQUE.findings} findings but ${accounted} accounted for (refuted ${CRITIQUE.refuted} + rejected ${CRITIQUE.rejected} + in fix groups ${groupFindingIds.length} + deferred ${DEFERRED.length} + asked ${CRITIQUE.asked}); a finding was dropped silently or counted twice`)

const FINDING = {
  type: 'object',
  properties: {
    id: { type: 'string' },
    severity: { type: 'string', enum: ['blocker', 'major', 'minor', 'nit'] },
    kind: { type: 'string', enum: ['false accept', 'false reject', 'crash', 'disagreement'], description: 'false accept: a sentence or draft that a rule should refuse passes; false reject: a sentence that is right by the contract is refused; crash: the code raises or hangs instead of answering; disagreement: two outputs of the code contradict each other' },
    rule: { type: 'string', description: 'the contract rule that is broken, for example D13 or 8.4 causal; cite the contract text, not the oracle' },
    klass: { type: 'string', description: 'the attack class, for example number-in-words, look-alike-letters, frame-slot-swap, free-text-purpose-marker' },
    input: { type: 'string', description: 'the exact sentence (with its typed fields and cites) or draft or file that got through, or was wrongly refused' },
    outcome: { type: 'string', description: 'what the code answered' },
    why_wrong: { type: 'string' },
    reproducer: { type: 'string', description: 'absolute path of a script that prints the wrong behaviour' },
  },
  required: ['id', 'severity', 'kind', 'rule', 'klass', 'input', 'outcome', 'why_wrong', 'reproducer'],
}

const ATTACK = {
  type: 'object',
  properties: {
    round: { type: 'integer' },
    attacker: { type: 'string' },
    attempts: { type: 'integer', description: 'how many distinct inputs you ran' },
    classes_tried: { type: 'array', items: { type: 'string' } },
    new_findings: { type: 'array', items: FINDING, description: 'only bypasses, false rejects, crashes and disagreements verified by running, that are not in the known list and not a listed limit' },
    notes: { type: 'string' },
  },
  required: ['round', 'attacker', 'attempts', 'classes_tried', 'new_findings', 'notes'],
}

const FIXED = {
  type: 'object',
  properties: {
    group: { type: 'string' },
    tests_added_or_changed: { type: 'array', items: { type: 'string' }, description: 'test ids, and what each guards' },
    red_confirmed: { type: 'boolean', description: 'the new or changed test failed before the fix, for the right reason' },
    green: { type: 'boolean', description: 'the whole suite passed after the fix' },
    suite_summary: { type: 'string', description: 'the pytest summary line of the whole-suite run' },
    ruff_clean: { type: 'boolean' },
    mutations: { type: 'array', items: { type: 'object', properties: { task: { type: 'string' }, change: { type: 'string' }, caught_by: { type: 'string' }, caught: { type: 'boolean' } }, required: ['task', 'change', 'caught_by', 'caught'] }, description: 'the hand-made changes you tried on the fix, each with the task whose mutations.json now lists it' },
    files_changed: { type: 'array', items: { type: 'string' } },
    tasks_touched: { type: 'array', items: { type: 'string' }, description: 'task ids whose tests, code, template, records or red output changed' },
    sections_regenerated: { type: 'array', items: { type: 'string' } },
    contract_changes: { type: 'array', items: { type: 'string' } },
    cuts: { type: 'array', items: { type: 'string' } },
    not_fixed: { type: 'array', items: { type: 'object', properties: { id: { type: 'string', description: 'the finding id' }, why: { type: 'string', description: 'one sentence for the plan: why it was not fixed and what stays open' } }, required: ['id', 'why'] }, description: 'findings of the group you could not reproduce or fix' },
    unverified: { type: 'array', items: { type: 'string' } },
  },
  required: ['group', 'tests_added_or_changed', 'red_confirmed', 'green', 'suite_summary', 'ruff_clean', 'mutations', 'files_changed', 'tasks_touched', 'sections_regenerated', 'contract_changes', 'cuts', 'not_fixed', 'unverified'],
}

const COUNTS = {
  type: 'object',
  properties: { mutants: { type: 'integer' }, killed: { type: 'integer' }, survived: { type: 'integer' }, uncovered: { type: 'integer' }, timeouts: { type: 'integer' } },
  required: ['mutants', 'killed', 'survived', 'uncovered', 'timeouts'],
}

const MUTATED = {
  type: 'object',
  properties: {
    ran: { type: 'boolean', description: 'false only if the tool could not be run here at all; then say why in not_covered' },
    commands: { type: 'array', items: { type: 'string' }, description: 'the commands to quote in the plan, from the repository root, in order: the run, the analysis and the hold-out evaluation, with $VENV and a mktemp folder standing for the private paths; not the commands of your scratch setup' },
    target: { type: 'string', description: 'the source files mutated, as the tool names them' },
    first: COUNTS,
    final: COUNTS,
    hold_first: COUNTS,
    hold_final: COUNTS,
    survivors: {
      type: 'array',
      items: {
        type: 'object',
        properties: { where: { type: 'string' }, change: { type: 'string' }, verdict: { type: 'string', enum: ['real gap', 'equivalent mutant', 'acceptable'] }, why: { type: 'string' }, action: { type: 'string', description: 'the test you added (id), or why none' } },
        required: ['where', 'change', 'verdict', 'why', 'action'],
      },
    },
    tests_added: { type: 'array', items: { type: 'string' } },
    tasks_touched: { type: 'array', items: { type: 'string' } },
    summary: { type: 'string', description: 'ONE sentence with the headline numbers for the owner: how many mutants, how many survived at the end, how many real gaps were found and closed by tests' },
    paragraph: { type: 'string', description: 'ONE paragraph for the plan, plain words: what was run (the files and the sets), the counts at the first run and at the end, how the survivors were judged (real gaps closed by tests, equivalent changes, acceptable survivors, with the counts), and what the tool cannot see; no scratch paths, no model names' },
    not_covered: { type: 'array', items: { type: 'string' } },
    sections_regenerated: { type: 'array', items: { type: 'string' } },
  },
  required: ['ran', 'commands', 'target', 'first', 'final', 'hold_first', 'hold_final', 'survivors', 'tests_added', 'tasks_touched', 'summary', 'paragraph', 'not_covered', 'sections_regenerated'],
}

const REFRESHED = {
  type: 'object',
  properties: {
    suite_green: { type: 'boolean' },
    tests_passed: { type: 'integer' },
    suite_summary: { type: 'string' },
    ruff_clean: { type: 'boolean' },
    quote_check: { type: 'string' },
    independence_check: { type: 'string' },
    examples: { type: 'string' },
    end_to_end: { type: 'string' },
    totals: { type: 'string' },
    records_rewritten: { type: 'array', items: { type: 'string' }, description: 'the record and data files you rewrote or checked (status/*.result.json, work/*/mutations.json, integration.json, assembly/data/*.json)' },
    assemble_summary: { type: 'string', description: 'the last line of bash assemble.sh and the lint line' },
    document_lines: { type: 'integer' },
    scratch_paths_left: { type: 'integer' },
    unresolved: { type: 'array', items: { type: 'string' } },
  },
  required: ['suite_green', 'tests_passed', 'suite_summary', 'ruff_clean', 'quote_check', 'independence_check', 'examples', 'end_to_end', 'totals', 'records_rewritten', 'assemble_summary', 'document_lines', 'scratch_paths_left', 'unresolved'],
}

const REPLAYED = {
  type: 'object',
  properties: {
    round: { type: 'integer' },
    clean: { type: 'boolean' },
    command: { type: 'string' },
    report: { type: 'string', description: 'absolute path of the JSON report of the run you report' },
    summary_line: { type: 'string' },
    first_run_fatal: { type: 'array', items: { type: 'string' } },
    soft_differences: { type: 'array', items: { type: 'object', properties: { where: { type: 'string' }, verdict: { type: 'string', enum: ['real defect', 'benign noise'] }, why: { type: 'string' }, handled: { type: 'string' } }, required: ['where', 'verdict', 'why', 'handled'] } },
    fixes: { type: 'array', items: { type: 'string' } },
    unresolved: { type: 'array', items: { type: 'string' } },
  },
  required: ['round', 'clean', 'command', 'report', 'summary_line', 'first_run_fatal', 'soft_differences', 'fixes', 'unresolved'],
}

const COMMON = `Project: the implementation plan for Analyst's IV Diagnose (slice 2, package analyst_iv_diagnose; the product that explains a metric movement and whose code checks every sentence a model writes). The finished plan document is ${PLAN}: it is installed by bash ${P2}/assemble.sh and is never edited by hand. It was assembled from task sections (templates ${SECTIONS}/<task>.tpl.md, expanded by PLAN_PROJECT=analyst-iv-diagnose python3 ${TOOLS}/embed.py <template> > <section>) that quote files of the tested sandbox ${SANDBOX}: the project is ${PROJECT} with its venv .venv (Python 3.12); ${SANDBOX}/analyst-iv is slice 1 as its own plan builds it (read only; the source of every copy; installed editable in that venv); the pristine repository files that tasks patch are in ${P2}/baseline. The assembly (generated parts, data files, templates, lint) is under ${ASSEMBLY}/. The agreed structure and decisions: ${P2}/final.json (JSON; read parts of it with Python). Interface contract stubs: ${P2}/contract/. The specification, committed and read only: the design ${DESIGN} and the contract ${CONTRACT} (the design cites the contract as "contract N.M"); the generator of the test case is ${CASE}. Ground-truth notes, written by readers who ran the real code (list sections with grep -n '^## ' and read only what you need; they are huge): ${NOTES.join(', ')}. The owner's decisions are design section 2 and ${P2}/decisions.txt. The owner's answers to open questions: ${OWNER}.
Records the document is built from, which every change to a task's tests, code or section must keep true: ${STATUS}/<task>.result.json (keys include collected_tests, mutations, cuts, unverified, contract_changes), ${WORK}/<task>/mutations.json (the hand-made changes that Step 5 of a section counts: a list of {change, caught_by, caught}; the result file lists the same changes), ${SECTIONS}/<task>.red.txt (the saved failing run of Step 2), ${P2}/integration.json (the whole suite, independence, examples, end to end). bash ${P2}/assemble.sh stops with a message at a mismatch between a section and these records (the tests that Step 4 prints against collected_tests, the changes that Step 5 states against the result file, the writers' total against the whole suite) and at any quoted file that differs from the sandbox.
Rules: CLAUDE.md applies (a test, helper, option, CI job or document is added only if something breaks or is missed without it; prefer one parametrized test to copies; show evidence for a cut). Never touch ${REPO} yourself (assemble.sh installs the document there; nothing else may), and never edit ${BASE}, ${P2}/baseline or the design, the contract or the case. Never retype code or output into a section: fix the sandbox file or the template and expand it again with embed.py; then check with PLAN_PROJECT=analyst-iv-diagnose python3 ${TOOLS}/check_sections.py --latest-per-file <all sections in task order> (the task order is the id order of final.json). Environment for sandbox runs: export PYTEST_ADDOPTS='-p no:cacheprovider' RUFF_NO_CACHE=true; cd ${PROJECT}; use .venv/bin/python -m pytest and .venv/bin/ruff (the environment does not persist between shell commands, so repeat the export). The default python3 of the machine is 3.13: run project code with the venv. The machine has 4 CPUs.
Conventions of the sections and of the files (the replay tool and the document lint rely on them; read the writer rules in ${P2}/wf-build.js, "Section template" to "How the finished plan is checked", if you edit a template): six steps per task; Step 5 is ONE paragraph whose first line is the marker @@MUTATIONS@@ (made from work/<task>/mutations.json) followed by one or two sentences on the kinds of change tried; Step 6 is the commit as a subshell over several lines; every file is a FILE block, a COPY block (diff against the slice 1 file) or, for an existing repository file, a PATCH block; commands are bash blocks or "$ " blocks and quoted output must be what the command prints at that point of the plan; every quoted file ends with exactly one newline; no scratch paths, placeholders or labels of decisions.txt in the project or the plan; nothing in the project cites a section number of the design, the contract or the plan; no network and no API key anywhere; nothing imported from referee, numpy, scipy or yaml; test data is synthetic.`

const KNOWN_LIMITS = `Do not report as new what the design already states as a limit (design section 15, contract 8.8 "Known passes" and the two asserted gaps C14 and A1 of 8.7): a finding must show that the code does not do what the contract says, or that the plan states a limit wrongly or hides it. Where the oracle (${P2}/ground/oracle-reuse/oracle/) and the contract text differ, the contract text wins.`

phase('Fix')
const fixed = []
const failedGroups = []               // groups whose fixer returned nothing: their findings are not fixed
for (const g of GROUPS) {
  log(`fix group ${g.group}: ${g.title}`)
  const r = await agent(`${COMMON}

You are the fixer for group ${g.group}: "${g.title}" (severity ${g.severity}; tasks ${g.tasks.join(', ')}; findings ${g.finding_ids.join(', ')}). The group, as the triager wrote it: ${JSON.stringify(g)}
The findings of the group, in full as the critics and skeptics left them (their scratch work, with reproducer scripts, is under ${CRIT}/<lens>/): ${JSON.stringify(FINDINGS.filter(f => g.finding_ids.includes(f.id)))}
Restart safety: the machine can restart without warning and kills you but not the files. Journal in ${STATUS}/fix-${g.group}.log (append one line when you finish each of: reproduced, test written and red, fix and green, records and sections updated). On your first action read the journal and the sandbox: an earlier attempt of yours may have changed files; continue from its last line after checking the state, never redo what is done and verified, never leave a half-edited file.

Method, strictly test first:
1. Read each finding and run its reproducer to see the wrong behaviour yourself. If you cannot reproduce one, do not fix it: list it under not_fixed with one sentence for the plan.
2. Add the failing test (extend an existing parametrized test; add a test file only if nothing fits, and then it belongs to one task: its section quotes it with a FILE marker and the task's source_files/test_files of final.json name it). Run it and watch it fail for the right reason; keep the output.
3. Fix the code minimally, at the cause. Run the task's tests, then the WHOLE suite (fixers run one after another, so the whole suite is yours to run) and ruff check src tests.
4. Mutation check on the fix: break the fixed behaviour in a way the new test must catch, confirm it does, restore. Append each such hand-made change to work/<task>/mutations.json of the task that owns the code (create the file's entry in the same {change, caught_by, caught} shape; keep the earlier entries) and make the mutations list of status/<task>.result.json identical to it.
5. Bring the records and sections of every touched task up to date: collected_tests of status/<task>.result.json = what pytest collects for the task's test files (pytest --collect-only -q on them); the section template: the narrative tables "Test | Guards | Missed without it" and any prose the change makes false (not the Step 5 paragraph: its number comes from mutations.json; keep the sentence naming the kinds of change true); then expand every section whose quoted files changed (find them with grep -l '<path>' ${SECTIONS}/*.tpl.md) and check them all (check_sections.py --latest-per-file over all sections). If a task's test file changed, regenerate its saved failing run: copy the project (without .venv) to a scratch folder under ${WORK}/${g.group}/, remove the task's own source files and the destinations of its copies from the copy, run the task's Step 2 command there with PYTHONPATH pointing at the copy's src and write the output to ${SECTIONS}/<task>.red.txt: it must still fail for the right reason. If you change a public name, a field or a format of the contract stubs, change ${P2}/contract/ too and list it under contract_changes. If you add or remove a file, change the task's source_files or test_files in final.json to match and run python3 ${TOOLS}/check_final.py ${P2}/final.json.
6. Do not run assemble.sh and do not touch the document; a later step does. Do not edit integration.json: the refresh step rewrites it from a fresh whole-suite run.
Fix the cause, never the symptom: a check that refuses a bad sentence only for the exact words of your reproducer is not fixed; generalise to the class (the finding names it) and say what the class covers and what it does not. A fix that would need the design or the contract to change is not made: list it under not_fixed with the exact lines. Return the structured result.`,
    { label: `fix:${g.group}`, phase: 'Fix', schema: FIXED })
  if (!r) { log(`FIXER FAILED for ${g.group}`); failedGroups.push(g); continue }
  fixed.push(r)
  if (!r.green || !r.red_confirmed) log(`group ${g.group}: green=${r.green} red_confirmed=${r.red_confirmed}; not_fixed=${r.not_fixed.length}`)
}

phase('Reattack')
const STRATEGIES = [
  { key: 'figures', brief: 'numbers and what they hold (rules D2, D3, D4; the figure scan and its conventions in contract 8.2): numbers as words and fractions, percent versus percentage points, rounding at the boundary (the third decimal at 5), signs (hyphen, minus sign, en dash, plus), direction words with unsigned figures (fell, rose, up, down, below, above, by, after a hedge), thousands separators and decimal commas, Unicode and full-width digits, scientific notation, ranges "A to B pp" with one or two units, the interval level, dates, times, ISO weeks and ranges, retention ages (D1, Wk2, Day-1, 1-day, N-day), counts before arms, variants, checks and the counted nouns (one, two and counts in words), digit-only names inside and outside backticks, names with digits (iOS 3.4), registered lists with and without their units, hedges (about, roughly, nearly, at least) carried or dropped, figures hidden in code spans, links, headings, tables, quotations and the brief paragraphs (parsed entries cited outside a premise sentence).' },
  { key: 'words', brief: 'words and the engine that reads them (the classes of contract 8.4, the engine of slice 1 that reads a sentence as a person reads it): inflections, synonyms and phrasings of the causal, confidence, quantifier, counterfactual, equivalence, noise, time, forecast, verdict, refutation, singling-out, closed-world, mix-and-rate, retention and premise-agreement classes that the lists do not hold; the listed words written with look-alike letters (Cyrillic, Greek, full-width), zero-width and soft-hyphen and bidirectional characters, spaces replaced by filler characters, line breaks and hyphenation inside phrases, apostrophes and quotation styles, negations, questions and passives; the context rules (both only in the reversal form, complete only in the rerun phrase, unusual only with the range phrase, after/following/since by kind with and without an ISO date, when/once at the time, only/sole/alone in event sentences, the only in the enumeration, cause words allowed by a cited event or by the cause kind, comparatives in a sentence that cites a range entry); and the other direction: right sentences that are refused for using a listed word as part of a name or in another sense (a segment, event or metric name that holds a listed word; the event\'s own words), and right paraphrases of the 165 example Pass sentences that a rule refuses without a reason in the contract.' },
  { key: 'binding', brief: 'binding of sentences to entries (rules D5, D9, D10, D11, D13, D19; contract 8.3): fields against the cited entries (metric, win, ev, age equal; seg equal or all; a key an entry lacks is exempt), a segment value, event id or event name of the closed sets written in the text but not declared, crossed cells, enumerations ("S is the only platform that fell") with a missing segment, a wrong sign or an (other) value, one subject and one metric per sentence, split wording (accounts for, is concentrated in, offsets) against withheld shares and signs, ratio and retention wording (mix and rate effects, shifted toward, the reversal form), the search budget (range entries exist only for the total and for change-log scopes; looks), event sentences (the frames F1 to F6 and their slots: every figure read against the entry the slot names, swapped numbers, day versus days, lag signs, series names, the absence form, the installs statement, the contrast form), retention binding (the definition entry, one age, one window, one segment, the age written D<n>), withheld and not-computed entries, sections that may cite only their families.' },
  { key: 'gates', brief: 'gates, reasons, actions and the premise (rules D7, D8, D15, D16, D17, D18; contract 8.5 and 8.6 and 9.x): the data gate (a failed or not_checkable check, withheld entries, the actions it leaves), the range gate (position beyond_all, within and edge, n below n_min, p_min against p_min_act, what stays open at each), reasons (the hypothesis shape, the closed lists consistent with the cause table, the investigation kinds and registered sources, instrumentation hypotheses, placement of the typed fields), the product-action gate (the seven conditions of 9.4, the typed run_check against the free-text action, the first clause\'s relative and purpose markers, naming in the entry\'s words every check and phrase that gate.unread lists, the installs statement when the rival fits, the order of condition 7 after the investigate sentences, the campaign rule, closed events, the support line equal to the typed expect values, conditions 5 and 7 read on the final kept set after two repairs), blockers printed (D17: the report text against the printed lines), the premise (D18: agreement words only where allowed, the named cause only inside a verbatim quotation, the named segment).' },
  { key: 'pipeline', brief: 'everything around the sentences: the model-answer channel and the data channel. The draft and premise answers (missing, extra, mistyped or duplicated fields, unknown sections or enum values, huge strings, control characters, repeated ids, a draft that is valid JSON but not a draft), the repair loop (two repairs, then the sentence is dropped; what is printed under Not supported), the replay file format and the offline run, the command line (exit statuses, flags, no network and no key needed offline), the report in Markdown against the report as JSON (same facts, same numbers, same blockers), the rendering of untrusted text from the inputs (backticks, links, tables, HTML, Markdown injection through segment, event and metric names), input files with hostile cells (formula-like cells, newlines, huge numbers, NaN, empty files, duplicate rows, wrong header keys, missing columns, a very long change log), the caps and limits (the ledger size limit of 400,000 characters has no module of its own: find out what happens at and past it, the cite cap, the character caps), determinism (the same inputs give the same bytes), and the independence rule (no import of the lab, referee, numpy, scipy or yaml; no network at import).' },
]
const known = []                      // every attack outcome so far, so that attackers do not repeat
let dry = 0
let roundNo = 0
let attackAttempts = 0
let attackFindings = 0
const reattackFixed = []
const attackUnfixed = []              // attack findings that no fixer fixed: {id, why}
while (RUN_REATTACK && dry < 2 && roundNo < MAX_ROUNDS) {
  roundNo += 1
  const attacked = (await parallel(STRATEGIES.map(st => () => agent(`${COMMON}

You are an attacker on round ${roundNo}, strategy "${st.key}". The verifier of Analyst's IV Diagnose (its six checks verify_evidence, verify_figures, verify_binding, verify_claims, verify_gates and verify_reasons, the rules D1 to D19 of contract 8, and the draft, report and command line around them) has just had fixes. Get a false, unsupported or unfaithful sentence past it (a false accept), or find a legitimate sentence it wrongly refuses (a false reject: over-strictness empties the report into "Not supported"), or make it crash or hang, or make two of its outputs disagree. Focus: ${st.brief}
How to work: read the verifier's public functions in the contract stubs (${P2}/contract/) and the code in ${PROJECT}/src; read the tests that run the contract's 165 example sentences, the 9 battery rows and the 487 forms (they show how to build a typed sentence, a ledger and a draft) and reuse their builders. Work in ${CRIT}/reattack-r${roundNo}-${st.key}/ (read-only on the sandbox: write scripts there, run them with ${PROJECT}/.venv/bin/python). Generate attacks from templates in bulk (hundreds), run them, and keep only what the code gets WRONG by the contract's text (cite the rule). Report only new_findings that you reproduced by running; each needs a reproducer script that prints the wrong behaviour. Do not repeat anything in the known list below; a variant of a known class that the fix did not generalise to IS new, say so.
${KNOWN_LIMITS}
Known list (earlier outcomes by round, with classes tried and findings): ${JSON.stringify(known)}
Fix groups already applied: ${JSON.stringify(GROUPS.map(g => ({ group: g.group, title: g.title, findings: g.finding_ids })))}`,
    { label: `attack:r${roundNo}:${st.key}`, phase: 'Reattack', schema: ATTACK }))))
  attacked.forEach((r, i) => { if (!r) log(`attacker ${STRATEGIES[i].key} failed in round ${roundNo}`) })
  const found = attacked.map((r, i) => (r ? Object.assign({}, r, { strategy: STRATEGIES[i].key }) : null)).filter(Boolean)
  const fresh = found.flatMap(f => f.new_findings.map(x => Object.assign({ attacker: f.attacker, strategy: f.strategy }, x)))
  const attempts = found.reduce((n, f) => n + f.attempts, 0)
  attackAttempts += attempts
  attackFindings += fresh.length
  log(`reattack round ${roundNo}: ${attempts} attempts, ${fresh.length} new findings`)
  found.forEach(f => known.push({ round: roundNo, attacker: f.attacker, classes: f.classes_tried, attempts: f.attempts }))
  if (!fresh.length) { dry += 1; continue }
  dry = 0
  fresh.forEach(x => known.push({ round: roundNo, id: x.id, kind: x.kind, rule: x.rule, klass: x.klass, input: x.input.slice(0, 200), outcome: x.outcome }))
  // one fixer per attacker that found something, one after another (they share the sandbox)
  for (const st of STRATEGIES) {
    const mine = fresh.filter(x => x.strategy === st.key)
    if (!mine.length) continue
    const g = { group: `R${roundNo}-${st.key}`, title: `${st.key} weaknesses found in re-attack round ${roundNo}` }
    const r = await agent(`${COMMON}

You are the fixer for group ${g.group}: "${g.title}". Same method and same restart safety as every fixer (journal ${STATUS}/fix-${g.group}.log): reproduce each finding, add the failing test (extend the parametrized tests of the check; a false reject gets a test with the sentence that must pass), fix the CLASS not the instance, run the whole suite and ruff, mutation-check the fix, and bring the records, sections and red outputs of every touched task up to date exactly as the fixers of the review did: (a) failing test first; (b) minimal fix; (c) whole suite and ruff check src tests; (d) append the hand-made changes of your mutation check to work/<task>/mutations.json of the owner task and make the mutations list of status/<task>.result.json identical; (e) collected_tests of status/<task>.result.json = pytest --collect-only -q on the task's test files; (f) edit the section template's narrative tables and any prose the change makes false, expand every section whose quoted files changed, regenerate the saved failing run (${SECTIONS}/<task>.red.txt) of a task whose test file changed, and run check_sections.py --latest-per-file over all sections; (g) do not run assemble.sh and do not edit integration.json. A fix that would need the design or the contract to change is not made: list it under not_fixed with the exact lines.
${KNOWN_LIMITS}
Findings: ${JSON.stringify(mine)}`,
      { label: `fix:${g.group}`, phase: 'Reattack', schema: FIXED })
    if (r) { fixed.push(r); reattackFixed.push(r) } else { log(`FIXER FAILED for ${g.group}`); attackUnfixed.push(...mine.map(x => ({ id: x.id, why: 'the fixer did not finish; the weakness is open (kind: ' + x.kind + ', rule ' + x.rule + ')' }))) }
  }
}
log(`reattack ended after ${roundNo} round(s); dry rounds in a row: ${dry}; ${attackAttempts} attempts, ${attackFindings} findings`)

phase('Mutation')
let mutated = null
if (RUN_MUTATION) {
  mutated = await agent(`${COMMON}

You run the repository's own mutation tool on Analyst's IV Diagnose, so that the claim "a test fails when the code is wrong" also rests on measurement and not only on hand-made changes. The tool is the repository's tools/mutation (read tools/mutation/README.md in ${REPO}, read only; slice 1's notes on the tool are sections 5.1 to 5.8 of ${SC}/ground/repo-conventions.md (grep -n '^### 5' on it); grep -n -i mutation on ${NOTES.join(' ')} for what slice 2's notes say). Facts of the tool: it copies the WHOLE repository root for its base run and for every worker (its ignore list lacks .venv, so a venv inside the root is copied each time); --only takes comma-separated substrings of the source file's path; the sets are training (the default) and hold (--set hold, other operators, --sample N); analyze.py then hold_eval.py read $MUT_OUT; a run past --timeout (default 180 s) records no kills; it is resumable. Steps:
1. Build a throwaway repository root at ${P2}/mut-root: git -C ${REPO} archive HEAD tools | tar -x -C ${P2}/mut-root (create the folder), then copy ${SANDBOX}/analyst-iv and ${SANDBOX}/analyst-iv-diagnose into it WITHOUT .venv, caches or egg-info (rsync with excludes). Make a venv OUTSIDE it (${P2}/venv-mut; uv venv --python 3.12; uv pip install --python ${P2}/venv-mut/bin/python -e '${P2}/mut-root/analyst-iv[llm]' -e '${P2}/mut-root/analyst-iv-diagnose[dev]' pytest-cov); the root's two projects must be the ones the venv imports (editable installs point there). Check that the project's tests pass in the root with that venv before you mutate anything.
2. The files to mutate: ${MUT_MODULES.length ? `exactly these substrings: ${JSON.stringify(MUT_MODULES)}` : 'the modules of the package that hold logic (src/analyst_iv_diagnose except __init__, __main__ and the command line), starting with the verifier core (draft, the six verify_* modules, verify, figures, quotes, locations) and the gates and computations (gates, rank, decompose, cohorts, events, computed_table, lifecycle, premise, hypotheses, periods, quality, tables, report); if the whole set is too slow, mutate the verifier core and the gates first, then the rest as time allows, and say what you left out in not_covered'}. Name each file by a path substring that matches exactly it (for example analyst_iv_diagnose/verify_claims.py), because a bare word such as table or gates also matches other files.
3. From ${P2}/mut-root with ${P2}/venv-mut/bin first on PATH and MUT_OUT=${P2}/mut-out: python tools/mutation/run.py analyst-iv-diagnose --only <the substrings> --no-all --workers 4; python tools/mutation/analyze.py analyst-iv-diagnose; then the hold set (python tools/mutation/run.py analyst-iv-diagnose --set hold --only <same> --no-all --sample <a number of the order of the training set's size> --workers 4) and python tools/mutation/hold_eval.py analyst-iv-diagnose. The runs take from minutes to hours: start each in the background, give long timeouts, never poll with sleep in the foreground, and check progress by reading $MUT_OUT. The first measurement is what you report as first and hold_first.
4. For every survivor decide: a real gap (an assertion too weak or a rule with no test) means add a test in the SANDBOX (test first: the mutant survives, you add the test, the mutant is now killed; use tools/mutation/probe.py on a copy as the README explains); an equivalent mutant or an acceptable survivor gets one sentence of reason. Do not add tests to chase equivalent mutants (CLAUDE.md). The sandbox is the source of truth: never edit the throwaway copy and expect it to count; refresh the copy from the sandbox before you re-run.
5. A test you add belongs to one task: put it in that task's test file (extend a parametrized test where you can), and bring that task's records and section up to date exactly as the fixers did: collected_tests of status/<task>.result.json, the section template's narrative tables, the sections that quote the file expanded again, the saved failing run (${SECTIONS}/<task>.red.txt) if the test file changed, a hand-made change for the new test appended to work/<task>/mutations.json and to the result file's mutations, check_sections.py --latest-per-file over all sections. Then run the whole suite and ruff check src tests in the sandbox.
6. Re-run the tool at the end on the final tests so that final and hold_final describe the tests the plan holds. Write the summary (one sentence) and the paragraph (one paragraph, plain words) as the structured result asks, and the commands as the plan will quote them: run, analyse, hold-out run and its evaluation, from the repository root, written with $VENV standing for the venv's folder and a mktemp folder for MUT_OUT (no path of this machine). State what the tool cannot see: faults of a kind its operators do not generate (word lists, tables of locations, regular expressions and messages are mostly outside them), and anything outside the files it mutates.
Do not write outside ${P2}/ and ${SANDBOX}/. Do not touch ${REPO}.

Fix groups applied so far (the review's and the re-attack's): ${JSON.stringify(fixed.map(f => ({ group: f.group, tests: f.tests_added_or_changed, tasks: f.tasks_touched })))}`,
    { label: 'mutation', phase: 'Mutation', schema: MUTATED })
} else {
  log('mutation phase skipped (args.mutation is false)')
}

// the numbers of the section "How this plan was reviewed" and the deferred items, typed once here
const notFixed = fixed.flatMap(f => f.not_fixed.filter(x => groupFindingIds.includes(x.id)))
failedGroups.forEach(g => g.finding_ids.forEach(id => notFixed.push({ id, why: 'the fixer of its group did not finish; the finding is open' })))
const notFixedIds = Array.from(new Set(notFixed.map(x => x.id)))
const deferredItems = DEFERRED.map(d => ({ id: d.finding_id, why: d.why })).concat(notFixedIds.map(id => ({ id, why: notFixed.find(x => x.id === id).why })))
const attackIds = new Set(known.filter(k => k.id).map(k => k.id))
const attackOpenRaw = reattackFixed.flatMap(f => f.not_fixed).concat(attackUnfixed)
attackOpenRaw.filter(x => !attackIds.has(x.id)).forEach(x => log(`a fixer reported as not fixed an id that no attacker found: ${x.id}`))
const attackOpen = attackOpenRaw.filter(x => attackIds.has(x.id))
const attackOpenIds = Array.from(new Set(attackOpen.map(x => x.id)))
const attackOpenItems = attackOpenIds.map(id => ({ id, why: attackOpen.find(x => x.id === id).why }))
const review = {
  critics: CRITIQUE.critics,
  findings: CRITIQUE.findings,
  refuted: CRITIQUE.refuted,
  rejected: CRITIQUE.rejected,
  fixed: groupFindingIds.length - notFixedIds.length,
  deferred: deferredItems.length,
  asked: CRITIQUE.asked,
  fix_groups: GROUPS.length,
  attack_rounds: roundNo,
  attack_attempts: attackAttempts,
  attack_findings: attackFindings,
  attack_fixed: attackFindings - attackOpenItems.length,
  attack_dry_rounds: dry,
  deferred_items: deferredItems,
  attack_open_items: attackOpenItems,
}
const mutationData = (mutated && mutated.ran) ? { paragraph: mutated.paragraph, summary: mutated.summary, commands: mutated.commands } : null

phase('Refresh')
const refreshed = await agent(`${COMMON}

You are the integrator after the fixes. All fixers and the mutation run are finished; the sandbox is yours alone.
1. Run the whole suite and lint as CI will: cd ${PROJECT} && .venv/bin/python -m pytest -q -p no:cacheprovider ; .venv/bin/ruff check src tests . Fix failures at the cause (and expand the sections that quote what you change).
2. Run PLAN_PROJECT=analyst-iv-diagnose python3 ${TOOLS}/check_sections.py --latest-per-file over every section in task order and fix anything it reports.
3. Records. For each task compare its status/<task>.result.json with the sandbox: collected_tests equals what pytest collects for the task's test files, mutations equals work/<task>/mutations.json, the section's Step 4 and Step 5 numbers agree (bash ${P2}/assemble.sh checks them). Correct what the fixers got wrong, at the source.
4. Rewrite ${P2}/integration.json from fresh runs, keeping its keys exactly (read the file first; the keys are suite_green, tests_passed, ruff_clean, suite_seconds, independence_test_files, quote_check, independence_check, examples, end_to_end, fixes, unresolved, totals): the whole suite (count and time, one measurement), the independence check as the plan defines it (the nine imports with referee, numpy, scipy, yaml and the SDK blocked, the lab's name nowhere, no assignment to an analyst_iv attribute; grep to prove it), the contract's examples (how many of the 165 example sentences, the 9 battery rows and the 487 forms pass), the offline end-to-end command exactly as the plan documents it on the case that the generator writes into a temporary folder, and the totals (files, lines of source and tests, tests). Add to "fixes" a line for each fix group and for the mutation run; "unresolved" lists what is still open.
5. Write these data files of the assembly with exactly this content (they are the one place the document takes its numbers from; do not change a number):
   ${ASSEMBLY}/data/review.json = ${JSON.stringify(review)}
${mutationData ? `   ${ASSEMBLY}/data/mutation.json = ${JSON.stringify(mutationData)}` : `   There is no mutation run: make sure ${ASSEMBLY}/data/mutation.json does not exist (delete it if an earlier stage left one).`}
6. Rebuild the document: bash ${P2}/assemble.sh. It stops at the first stale record, quote or lint problem with a message: fix each at its source (a record, a template under ${ASSEMBLY}/templates/, a section template, a part, the sandbox) and run it again until it ends with its "wrote" line and the lint line reports 0 problems. Then grep the document for /tmp/, scratchpad, the planning workspace's name, and the words TBD, TODO and FIXME, and fix any hit at its source. Read the new sections of the document ("How this plan was reviewed", "Mutation evidence", "What is not verified", the box "For the owner") once as the owner would: every number must match the records, no sentence may claim more than was done.
Write nowhere except ${P2}/ and ${SANDBOX}/ (assemble.sh installs the document). Never edit the installed document by hand.

Fixers' reports (the review's groups and the re-attack's): ${JSON.stringify(fixed)}
Mutation run: ${JSON.stringify(mutated)}
Critique summary: ${CRITIQUE_SUMMARY}
Deferred findings (already in review.json): ${JSON.stringify(deferredItems)}
Re-attack: ${roundNo} round(s), ${attackAttempts} attempts, ${attackFindings} findings; by round: ${JSON.stringify(known.filter(k => k.attempts).map(k => ({ round: k.round, attacker: k.attacker, attempts: k.attempts })))}`,
  { label: 'refresh', phase: 'Refresh', schema: REFRESHED })

phase('Replay')
let replayed = null
for (let round = 1; round <= 3; round++) {
  replayed = await agent(`You are the replay operator, round ${round} of at most 3. The plan document ${PLAN} was rebuilt after the fixes (bash ${P2}/assemble.sh). Prove that the document itself can be followed literally with the replay tool, which writes every quoted file, applies every quoted copy and patch and runs every quoted command in a fresh copy of the base repository, comparing exit statuses and recorded output and, at the end, the replayed tree with the sandbox (read its docstring first: PLAN_PROJECT=analyst-iv-diagnose python3 ${TOOLS}/replay_plan.py --help).

1. Run it with a directory that does not exist yet: PLAN_PROJECT=analyst-iv-diagnose python3 ${TOOLS}/replay_plan.py ${PLAN} --repo ${BASE} --root ${P2}/replay-f${round}-a --compare ${SANDBOX} --report ${P2}/replay-f${round}-a.json . It installs packages and runs the whole suite at the end of every task, so it takes tens of minutes to hours: start it in the background (run_in_background), give it a long timeout, wait for its completion notice and read its output; do not poll with sleep in the foreground.
2. For every FATAL and LINT line find the cause and fix it at the SOURCE, never in the document: the code or test in ${PROJECT}, the section template ${SECTIONS}/<task>.tpl.md, the records, or the assembly parts and templates under ${ASSEMBLY}/. Then regenerate (embed.py for each touched template, check_sections.py --latest-per-file over all sections in task order, bash ${P2}/assemble.sh). If a source file of a task changes, every section that quotes it is expanded again and the task's records are brought up to date.
3. For every DIFF (output differs): a real defect (the plan quotes output the commands do not produce) is fixed at the source like a FATAL; benign noise (a path, a duration, a temporary name) is handled by adding a narrow normalisation to normalise() in ${TOOLS}/replay_plan.py and to embed.py's normalise() if both must agree. Never widen a pattern so that real differences disappear.
4. After your last fix run the replay again from scratch in a new directory and report THAT run: clean is true only if its report says ok with 0 fatal problems and 0 output differences. When (and only when) it is clean: python3 ${TOOLS}/record_replay.py <that report> ${round}; bash ${P2}/assemble.sh again (the recorded digest must equal the document's, or the lint says so); and report the path of the report.
Never touch ${REPO} except through assemble.sh. A plan that does not replay is not finished: do not declare clean to be done.

The refresh report, for context: ${JSON.stringify(refreshed)}`,
    { label: `replay:${round}`, phase: 'Replay', schema: REPLAYED })
  if (replayed && replayed.clean) break
  log(`replay round ${round} not clean: ${replayed ? replayed.unresolved.length + ' unresolved' : 'agent failed'}`)
}

return {
  fixed: fixed.map(f => ({ group: f.group, tests: f.tests_added_or_changed, red: f.red_confirmed, green: f.green, suite: f.suite_summary, ruff: f.ruff_clean, mutations_total: f.mutations.length, mutations_uncaught: f.mutations.filter(m => !m.caught).length, tasks: f.tasks_touched, files: f.files_changed, contract_changes: f.contract_changes, cuts: f.cuts, not_fixed: f.not_fixed, unverified: f.unverified })),
  failed_groups: failedGroups.map(g => g.group),
  reattack: { rounds: roundNo, dry_in_a_row: dry, attempts: attackAttempts, findings: attackFindings, open: attackOpenItems, known },
  review,
  mutated,
  refreshed,
  replayed,
}
