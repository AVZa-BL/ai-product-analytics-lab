export const meta = {
  name: 'review-cut-line',
  description: 'Read-only review of the built tasks T18 to T25 (the cut line) by four lenses; each lens has its findings re-checked by a second agent that tries to refute them',
  phases: [
    { title: 'Review', detail: 'four reviewers, one lens each, probing the built code with their own examples' },
    { title: 'Verify', detail: 'one skeptic per lens re-runs the evidence of every finding and tries to refute it' },
  ],
}

const P2 = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2'
const PROJ = P2 + '/sandbox2/analyst-iv-diagnose'
const OUT = P2 + '/work/review-T25'

const PREAMBLE = `You review code that was built test-first for the plan of a Python command-line tool, analyst-iv-diagnose (tasks T00 to T25 are built; T25 is the cut line: the six verification checks composed with the two model steps, runnable offline end to end on saved answers). You are READ-ONLY on the project: never edit, create or delete any file under ${PROJ}, ${P2}/sections, ${P2}/contract or ${P2}/final.json, never run git, never run the whole test suite (the lead's gate does that), never call a network or a model. You may run single test files with the project venv: cd ${PROJ} && PYTEST_ADDOPTS='-p no:cacheprovider' .venv/bin/python -m pytest tests/<file>.py -q (repeat the export in every shell command; the environment does not persist). Probe code goes under ${OUT}/<your lens>/ (create it): write a script there that imports analyst_iv_diagnose from the project venv (.venv/bin/python script.py; the package is installed in editable mode) and calls the built code with examples of YOUR OWN, not copies of the examples in tests/data. A finding without a command you ran and the output you saw is not a finding: say so under not_checked instead.

Where things are. Project: ${PROJ} (src/analyst_iv_diagnose/*.py, tests/). Slice 1 on main, read only: ${P2}/sandbox2/analyst-iv/src/analyst_iv. The contract that the code must follow: ${P2}/contract/CONTRACT.md (131 KB; its section 14 at the end AMENDS everything above it for the re-base onto main's slice 1 and for what T25 built; where the two disagree section 14 wins; the numbering of CONTRACT.md differs from the committed contract after section 3, cite your section numbers as CONTRACT.md N). The design: ${P2}/base2/analyst-iv-diagnose/docs/design/ (the design document, revision 7, and the committed contract revision 7). The plan sections that quote the code: ${P2}/sections/T18.md to T25.md (each is the text of one task of the plan: why, the files quoted whole, the commands with their real output). The task list with dependencies and what each task is to build: ${P2}/final.json (read the entries T18 to T38). Notes of the writers for later tasks: ${P2}/work/relay.md. The writers' own status: ${P2}/status/T18.result.json to T25.result.json (their deviations, unverified lists, hand-made changes).

What the tasks built: T18 the rules harness (tests/rules_harness.py, tests/test_harness.py, tests/test_rules.py, tests/data/rules/*.json: one example sentence per row, run through every check that exists); T19 check 2, figures and quotations (figures.py, verify_figures.py); T20 and T21 check 4, claims (verify_claims.py: the closed word lists, the forms); T22 check 3, binding (verify_binding.py); T23 checks 5 and 6 (verify_gates.py, verify_reasons.py); T24 the model sections of the report (report.py, tables.py); T25 verify.py (the six checks composed; run_draft, run_premise), diagnose.py (run_diagnosis), cli.py (the command), tests/test_verify.py, test_tamper.py, test_end_to_end.py, test_cli.py, tests/replays/*.json.

House rules of this project (CLAUDE.md): before adding or keeping a test, a helper, a config option, a CI job or a document, ask whether anything would break, or be missed, without it; if not it should not be there. A test earns its place by guarding behaviour (a boundary, a reference value, a security property, an output format), not by repeating another test or by matching prose. Prefer one parametrized test to several copies. Show evidence for a cut and say what remains unverified. A rule of the design: no word that a file wrote may reach the model prompt outside a fence (the fence module), and no word that a model wrote may be printed unescaped in the report.

How to report. Return the structured result: findings (each with a short id like R1-03, severity: blocker = wrong behaviour on realistic input or a security hole or a plan section that cannot replay; major = a rule of the contract broken or a guard missing that a later task relies on; minor = a weakness that is unlikely to bite; nit = wording or style), the task that owns it (T18 to T25), the file and line, the claim in one sentence, the evidence (the command you ran, trimmed, and what it printed), and the fix you suggest in one or two sentences. Also list checked_ok (what you tried that held, one line each, with how many probes) and not_checked (what you could not check and why). Be exact and stingy: ten findings that are real are worth more than forty that are not. Do not repeat what the writers already list as unverified unless you can settle it. Write the same JSON to ${OUT}/<your lens>.json as well.`

const LENSES = [
  {
    key: 'rules',
    text: `Your lens: do the six checks do what the contract says? Read CONTRACT.md sections 7 and 8 (the rules D1 to D19, the tables of passing and failing example sentences, the closed word lists) and section 14. Then probe the built checks (verify_evidence, verify_figures, verify_claims, verify_binding, verify_gates, verify_reasons and verify.verify) with at least 60 sentences of your own that sit just on each side of a rule: a number a hair off, a segment named but not cited, a direction word that the sign of the figure contradicts, a quotation that is not in the cited entry, a share word on the wrong share, a premise sentence with no brief read, an action the gates do not allow, a sentence that cites an entry of another metric. Use tests/rules_harness.py (fixture, run the checks) to build a ledger, gates and closed sets exactly as the tests do, and type each sentence as a model would answer. Report (a) a sentence that a rule must refuse and the checks accept (a false pass: the dangerous direction), (b) a sentence that is plainly fine and a check refuses (a false fail), and (c) a rule of CONTRACT.md section 8 for which you find no code and no test. Order your findings by the danger of the false pass.`,
  },
  {
    key: 'fence',
    text: `Your lens: hostile input, escaping and the fence. Probe with hostile text: (1) files: a brief and a header and a breakdown whose cells and names hold prompt-injection sentences, markdown and HTML, backticks, table bars, line feeds, zero-width and blank-looking characters, lone surrogates, very long values, a NUL, a BOM, formulas; follow each such word from the reader through the ledger into (a) the model request that diagnose.py and verify.py build (every word a file wrote must stand inside a fence block: read repair.py, fence.py and the request builders and find any path where file text reaches the prompt or the repair feedback outside a fence), (b) the report in Markdown and in JSON (tables.py and report.py escape), (c) the status line and the messages that cli.py prints to stderr (a word of a file in an error message). (2) the saved answers of a model: a replay file or a model answer that holds JSON with extra keys, duplicate keys, deep nesting, huge numbers, NaN, a sentence text with markdown or a blocker line, a cite that is no entry, ids of another run; what draft.parse_report, verify.py and the report do with each; whether a model sentence can stand for a line that code prints (the final check of run_diagnosis). (3) the command: --out paths (existing file, symlink, a name that escapes with .., a folder that cannot be written), the replay path, files that cannot be read, exit statuses against CONTRACT.md section 1.3 and the exit table. Report only what you reproduced.`,
  },
  {
    key: 'pipeline',
    text: `Your lens: the composed pipeline and its fit to the tasks that come next. Read CONTRACT.md sections 1, 4, 5 and 14 and the design, then read diagnose.py, verify.py (run_draft, run_premise, the repair loop and drop_failed), cli.py and the tests test_verify.py, test_end_to_end.py, test_tamper.py, test_cli.py, and run the command offline on the replays in tests/replays and on variants of them that you write under ${OUT}/pipeline/ (a draft that needs two repairs, one that never gets clean, one with a sentence dropped so that a conclusion cites an entry its body no longer cites, an empty answer, an answer for the wrong stage, a premise that fails, no brief, --no-model with and without --replay). Check: the order of the steps and the number of model calls against the design (at most six calls of propose per run), the status and exit code of each ending, what is written when, that dropped sentences are never lost from the JSON and a blocker is never dropped, that the progress lines equal what Provenance prints, and the seven contract changes that T25 made (status/T25.result.json, contract_changes; CONTRACT.md section 14 item 10). Then read final.json entries T26 to T38 and the notes in work/relay.md and check that what T25 built is what those later tasks assume (names, signatures, the place where they plug in: the change log, retention, players, the free-text action words, conditions_on_kept_set, the replay and live-run tasks): list every assumption of a later task that the built T25 contradicts or does not provide, with the entry and the file. Also list anything in T25 that is a stub which a later task must replace and that no later task names.`,
  },
  {
    key: 'tests',
    text: `Your lens: do the tests and the plan sections earn their place, and are the sections true? Part 1, the house rules: for the test files of T18 to T25 (tests/test_harness.py, test_rules.py, test_figures.py, test_verify_figures.py, test_each_form.py, test_verify_claims.py, test_claims_b.py, test_table_72.py, test_verify_binding.py, test_verify_gates.py, test_verify_reasons.py, test_report_sections.py, test_verify.py, test_tamper.py, test_end_to_end.py, test_cli.py and the data files under tests/data), find tests that repeat another test, tests that only match prose or a constant they import from the code under test, helpers and data rows that no test reads (grep for the name), parametrized rows whose removal changes nothing (prove it: copy the project to ${OUT}/tests/copy, delete the row or the test there, and show which other test still fails when you break the code it guards by a one-line change; or show that none does), and code that nothing tests and nothing calls (KIND_RULES is known: say what else). Part 2, the sections: for each of the sections T18 to T25 compare what the prose says with the code and the real run: the counts it states (tests, rows, hand-made changes, example sentences) against pytest --collect-only -q on the files it names and against work/Tnn/mutations.json (or mutations.json under work/Tnn); the files it lists under Files against the file blocks it holds; claims such as 'refused by' a named test against the code; recorded outputs against what the command prints now (run the quoted commands that are cheap, one file at a time); a Step that cannot be replayed in the order the plan gives (a command that needs a file that a later step writes, a file quoted whole whose earlier quote is still named as current, an import of a module that a later task creates). Report each false statement with the section line and the true value.`,
  },
]

function reviewPrompt(lens) {
  return PREAMBLE + '\n\n' + lens.text + '\n\nYour lens key is: ' + lens.key + '. Create ' + OUT + '/' + lens.key + '/ for your probe files.'
}

const FINDINGS = {
  type: 'object',
  properties: {
    lens: { type: 'string' },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string' },
          severity: { type: 'string', enum: ['blocker', 'major', 'minor', 'nit'] },
          task: { type: 'string' },
          file: { type: 'string' },
          claim: { type: 'string' },
          evidence: { type: 'string' },
          fix: { type: 'string' },
        },
        required: ['id', 'severity', 'task', 'claim', 'evidence', 'fix'],
      },
    },
    checked_ok: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['lens', 'findings', 'checked_ok', 'not_checked'],
}

const VERDICTS = {
  type: 'object',
  properties: {
    verdicts: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string' },
          verdict: { type: 'string', enum: ['confirmed', 'refuted', 'unclear'] },
          severity: { type: 'string', enum: ['blocker', 'major', 'minor', 'nit'] },
          evidence: { type: 'string' },
        },
        required: ['id', 'verdict', 'evidence'],
      },
    },
  },
  required: ['verdicts'],
}

function verifyPrompt(lens, findings) {
  return PREAMBLE + '\n\nYou are the skeptic for the lens ' + lens.key + '. A reviewer reported the findings below. For EACH finding try to refute it: read the code and the contract text it names, re-run its evidence yourself (write your own probe under ' + OUT + '/' + lens.key + '-verify/ ; do not trust the quoted output), and decide: confirmed (you reproduced it and it is a real defect against the contract, the design or the house rules), refuted (you can show it is wrong, or the contract allows it, or it is covered by section 14), or unclear (you could not reproduce it either way). Give the severity you would set (it may differ) and your evidence in two or three sentences with the command you ran. A finding that you cannot reproduce is not confirmed. Return one verdict per finding id, none left out.\n\nFindings (JSON):\n' + JSON.stringify(findings, null, 1)
}

phase('Review')
const results = await pipeline(
  LENSES,
  (lens) => agent(reviewPrompt(lens), { label: 'review:' + lens.key, phase: 'Review', schema: FINDINGS }),
  (res, lens) => {
    if (!res || !res.findings || res.findings.length === 0) {
      return { lens: lens.key, findings: [], verdicts: [], checked_ok: res ? res.checked_ok : [], not_checked: res ? res.not_checked : [] }
    }
    return agent(verifyPrompt(lens, res.findings), { label: 'verify:' + lens.key, phase: 'Verify', schema: VERDICTS }).then(
      (v) => ({ lens: lens.key, findings: res.findings, verdicts: v.verdicts, checked_ok: res.checked_ok, not_checked: res.not_checked }),
      (e) => ({ lens: lens.key, findings: res.findings, verdicts: [], error: String(e && e.message), checked_ok: res.checked_ok, not_checked: res.not_checked }),
    )
  },
)

const out = results.filter(Boolean)
for (const r of out) {
  const c = (r.verdicts || []).filter((x) => x.verdict === 'confirmed').length
  log(r.lens + ': ' + r.findings.length + ' findings, ' + c + ' confirmed, ' + (r.verdicts || []).filter((x) => x.verdict === 'refuted').length + ' refuted, ' + (r.verdicts || []).filter((x) => x.verdict === 'unclear').length + ' unclear')
}
return { lenses_run: out.length, results: out }
