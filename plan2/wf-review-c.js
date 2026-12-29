export const meta = {
  name: 'review-retention',
  description: 'Read-only review of the built tasks T33 to T37 (retention reader and cohorts, retention in the pipeline, contrast fits and gate states, retention words and binding, the retention replay, the README) by five lenses; each lens has its findings re-checked by a second agent that tries to refute them',
  phases: [
    { title: 'Review', detail: 'five reviewers, one lens each, probing the built code with their own examples' },
    { title: 'Verify', detail: 'one skeptic per lens re-runs the evidence of every finding and tries to refute it' },
  ],
}

const P2 = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2'
const PROJ = P2 + '/sandbox2/analyst-iv-diagnose'
const OUT = P2 + '/work/review-T37'

const PREAMBLE = `You review code that was built test-first for the plan of a Python command-line tool, analyst-iv-diagnose (tasks T00 to T37 are built; T00 to T25 and T26 to T32 were reviewed before; you review what was built after them, T33 to T37). You are READ-ONLY on the project: never edit, create or delete any file under ${PROJ}, ${P2}/sections, ${P2}/contract, ${P2}/final.json, ${P2}/status or any folder ${P2}/work/partial-* (a replay of the plan may be running there), never run git, never run the whole test suite (the lead's gate does that), never call a model. You may run single test files with the project venv: cd ${PROJ} && PYTEST_ADDOPTS='-p no:cacheprovider' .venv/bin/python -m pytest tests/<file>.py -q (repeat the export in every shell command; the environment does not persist). Probe code goes under ${OUT}/<your lens>/ (create it): write a script there that imports analyst_iv_diagnose from the project venv (.venv/bin/python script.py; the package is installed in editable mode) and calls the built code with examples of YOUR OWN, not copies of the examples in tests/data. A finding without a command you ran and the output you saw is not a finding: say so under not_checked instead.

Where things are. Project: ${PROJ} (src/analyst_iv_diagnose/*.py, tests/). Slice 1 on main, read only: ${P2}/sandbox2/analyst-iv/src/analyst_iv. The contract that the code must follow: ${P2}/contract/CONTRACT.md (its section 14 at the end AMENDS everything above it for the re-base onto main's slice 1 and for what T25 to T36 built, items 10 to 22; where the two disagree section 14 wins; the numbering of CONTRACT.md differs from the committed contract after section 3, cite your section numbers as CONTRACT.md N). The design: ${P2}/base2/analyst-iv-diagnose/docs/design/ (the design document, revision 7, and the committed contract revision 7; the committed contract is outdated where CONTRACT.md section 14 says so). The plan sections that quote the code: ${P2}/sections/T33.md to T37.md (each is the text of one task of the plan: why, the files quoted whole, the commands with their real output; a file that a later task edits is quoted whole again there and the last quote wins). The task list with dependencies and what each task is to build: ${P2}/final.json (read the entries T33 to T38). Notes of the writers for later tasks: ${P2}/work/relay.md. The writers' own status: ${P2}/status/T33.result.json to T37.result.json (their deviations, unverified lists, hand-made changes). The case files (a real-size example, a two-week and a six-week retention table): ${PROJ}/tests/case_data.py shows how the tests read them.

What the tasks built: T33 the retention reader (readers/retention.py) and the cohorts module (cohorts.py: retention at an age, the Wilson and Newcombe intervals, retention_range, retention_cells, event_contrast, installs, installs_onset, segment_sum); T34 retention in the pipeline (quality.py, computed_table.py, gates.py, diagnose.py, tables.py, report.py, cli.py: the retention headline, the declared ages, the absent-age refusal, the segment split of retention, cells_not_observable, the --retention flag and the refusal of --breakdown with a retention headline); T35 the rival and the gates for retention (hypotheses.py, gates.py: the contrast fits, the segment fit, the installs fit, the premise's retention reading, the blockers new_players_not_read and contrast_not_comparable, the gate states on the two-week and the six-week table); T36 retention words and binding (verify_binding.py, verify_claims.py, draft.py: D5 metric, D10 mix and rate, D13 installs clause and the contrast frame F5, D19 definition and the age written D<N>, D19w distinguishable, the hypothesis-only forms, the looks phrase), the rules harness gap closed (tests/rules_harness.py, tests/recipes.py), the retention replay (tests/replays/retention.json, tests/test_retention_replay.py), the completeness guard and the deletion of tests/case/case_numbers.py; T37 the package README and the row in the root README.

Known and already recorded, do NOT report them again (report only a NEW defect in them, for instance an input on which the recorded behaviour crashes or contradicts itself): kind acts is not tied to action product_action; the kind != additive clause of diagnose._with_log is guarded by no test; verify_binding.py and verify_claims.py import the private _without_quotations of verify_figures; the writers' own unverified lists; ruff format is not enforced and some earlier files are unformatted; the owner questions of CONTRACT.md section 14 items 19 to 22 (the reader refuses a retained above its cohort and a table that mixes cohort grains; a declared or default retention age that the file lacks is refused, including the default ages 1, 7 and 30; the installs floor is decided on the printed percent; retention_range raises ValueError for fewer than two usable tiles; the looks phrase of D19 against D8 is allowed with looks k and m and no range entry; the harness counts 164 example sentences and the contract says 165); the D10 words behaviour and within <segment> and the D19 words install and cohort are not implemented; no real retention export has been seen, the case tables are synthetic; only seeds 44, 1 and 2 run on the two-week table and none on the six-week table; the retention replay is hand-written and no model answered it.

House rules of this project (CLAUDE.md): before adding or keeping a test, a helper, a config option, a CI job or a document, ask whether anything would break, or be missed, without it; if not it should not be there. A test earns its place by guarding behaviour (a boundary, a reference value, a security property, an output format), not by repeating another test or by matching prose. Prefer one parametrized test to several copies. Show evidence for a cut and say what remains unverified. A rule of the design: no word that a file wrote may reach the model prompt outside a fence (the fence module), and no word that a model wrote may be printed unescaped in the report.

How to report. Return the structured result: findings (each with a short id like R3-03, severity: blocker = wrong behaviour on realistic input or a security hole or a plan section that cannot replay; major = a rule of the contract broken or a guard missing that a later task relies on; minor = a weakness that is unlikely to bite; nit = wording or style), the task that owns it (T33 to T37), the file and line, the claim in one sentence, the evidence (the command you ran, trimmed, and what it printed), and the fix you suggest in one or two sentences. Also list checked_ok (what you tried that held, one line each, with how many probes) and not_checked (what you could not check and why). Be exact and stingy: ten findings that are real are worth more than forty that are not. Write the same JSON to ${OUT}/<your lens>.json as well.`

const LENSES = [
  {
    key: 'rules',
    text: `Your lens: do the checks that T36 added do what the contract says? Read CONTRACT.md sections 7, 8 and 9.4 and section 14 items 11 to 22 (the rules D5 metric, D10 mix and rate, D13 installs clause and the contrast frame F5, D18 premise words, D19 retention words and definition, D19w distinguishable from sampling noise, the looks phrase of D8, the hypothesis-only forms, the closed word lists, the tables of passing and failing example sentences). Then probe verify_binding, verify_claims, verify_figures, verify_gates and verify_reasons (and verify.verify) with at least 80 sentences of your own that sit just on each side of a rule: a sentence about a retention figure that omits the age, writes it as 7-day, 7 day, day 7 or D 7, names two ages, or cites no definition entry; a mix or rate sentence that says purely, only, entirely, no mix effect, shifted toward a segment whose share fell, audience, mix shift, with the dimension missing or marginal missing; the reversal form with one rate term uncited or the direction word on the wrong side; a sentence that says distinguishable from sampling noise beside an event contrast, without the interval entries, without binomial noise only; a contrast sentence with the date one day off, the wrong series, days and day swapped, the wrong age; an event sentence whose installs clause says the daily installs were read when the ledger holds none, or the reverse; the phrase K of M looks exceeded with and without the range entry and with looks m alone; cohort quality and the release hit everyone in a hypothesis and in a describes sentence. Use tests/rules_harness.py (fixture, run the checks) and the tests of T36 (tests/test_retention_words.py, tests/test_each_form.py, tests/test_completeness.py) to see how a ledger, gates and closed sets are built, and type each sentence as a model would answer. Report (a) a sentence that a rule must refuse and the checks accept (a false pass: the dangerous direction), (b) a sentence that is plainly fine and a check refuses (a false fail), and (c) a rule of CONTRACT.md section 8 or 9.4 or section 14 items 19 to 22 for which you find no code and no test (the not implemented words above are recorded already). Order your findings by the danger of the false pass.`,
  },
  {
    key: 'fence',
    text: `Your lens: hostile input, escaping and the fence, for what T33 to T36 added: the retention file (readers/retention.py: the header, a BOM, a NUL, a lone surrogate, a very long cell, a cell that holds a prompt-injection sentence, markdown, a table bar, a backtick, a line feed, a formula, cohort dates that are not ISO or are in the future, a segment value that looks like a figure, an age column named like another one, retained above the cohort size, negative counts, a hundred thousand rows, two rows with the same cohort and segment, a cohort grain that changes inside the file, a column of segment values that holds a word that the closed sets use) and the new words that the retention table puts into the ledger and into the prompt (segment names in the retention split, the installs entries, the contrast entry, the definition entry, the gate lines of the events). Follow each hostile word from the reader through the ledger and the gates into (a) the model requests that diagnose.py and verify.py build (every word a file wrote must stand inside a fence block; read repair.py, fence.py, gates.py, tables.py, draft.py and find any path where retention-file text reaches the prompt or the repair feedback outside a fence, in particular the new retention paragraph of the prompt and the refusal words that statement() or the repair feedback print), (b) the report in Markdown and in JSON (the retention table, the segment split, cells_not_observable, the gate lines, the notice; tables.py and report.py escape), (c) the status line and the messages that cli.py prints to stderr (a word of the file in an error message; --retention with a missing file, a directory, a file over the limit; --breakdown with a retention headline). Also the saved answers of a model for the retention replay: a sentence that holds a gate line, a notice or a markdown table of its own, and whether a model sentence can stand for a line that code prints. Report only what you reproduced.`,
  },
  {
    key: 'pipeline',
    text: `Your lens: the composed pipeline with the retention table and its fit to the tasks that come next. Read CONTRACT.md sections 1, 4, 5, 9 and 14 (items 19 to 22 above all) and the design, then read diagnose.py, quality.py, computed_table.py, gates.py, hypotheses.py, tables.py, report.py, cli.py, premise.py and the tests test_retention_pipeline.py, test_gate_states_retention.py, test_gate_seeds_retention.py, test_retention_replay.py, test_end_to_end.py, test_cli.py, and run the command offline on the replays in tests/replays (retention.json among them) and on variants that you write under ${OUT}/pipeline/ with the case files of tests/case_data.py (file sets A, B and C, the two-week and the six-week retention table): a retention headline at one age, at two declared ages and at the default ages on a file that holds fewer; a retention table with a segment that has no installs; a table of 7-day cohorts; a table where one cohort is not yet observable at the older age; a change log with an event inside the window, one at the edge and one whose scope is a segment; a players file together with a retention table; --no-model with and without --replay; --breakdown with a retention headline. Check: the gate states and the order in which the conditions are read against CONTRACT.md 9.4, the blockers new_players_not_read and contrast_not_comparable against item 21, what each ending prints and its exit status, that the report holds every line the code owes (gate lines, notice, data-needs lines, Not shown, the retention table and the segment split) and no sentence a model could use to stand for one, and that the numbers printed agree with an independent recomputation you write from the case files (retention at each age, the change in pp, the counts withheld, the contrast around an event, the installs change and onset). Then read final.json entries T37 and T38 and work/relay.md and list every assumption of a later task that the built T33 to T37 contradict or do not provide (names, signatures, flags, the README's claims about flags, exit codes and the imported names, the live-run task), with the entry and the file. Also list anything in T33 to T37 that is a stub which a later task must replace and that no later task names.`,
  },
  {
    key: 'numbers',
    text: `Your lens: are the numbers right? T33 computes figures from the retention file (cohorts.py and readers/retention.py: retention at an age as retained over cohort size, the pooled and the per-cohort reading, the 97.5 percent Wilson interval of a proportion and the Newcombe hybrid interval of a difference of two proportions, retention_range and the rank of the change among earlier changes, retention_cells with W0 and W1 windows, event_contrast, installs and installs_onset, segment_sum and the withholding of small cells) and T34 to T36 print them. Read the formulas in CONTRACT.md (sections 2, 3, 4, 6, 9 and 14 items 19 to 22) and the design, then write your OWN independent implementation under ${OUT}/numbers/ (plain python with the csv module, datetime, fractions or decimal, not importing analyst_iv_diagnose for the computation) and compare it with the built code on (a) the case files of tests/case_data.py (the two-week and the six-week table), (b) at least 40 small hand-made retention tables that you generate (one cohort; cohorts that are not yet observable at the older age; retained equal to 0 and equal to the cohort size; cohort sizes of 1, 5 and 10000; two segments with identical rates; a segment with no installs; a window edge on the first and on the last cohort day; a leap day; 7-day cohorts; ties in the rank), and (c) the figures that the report prints (run the command offline and read the printed tables). Check the Wilson and the Newcombe interval against published reference values: the worked examples of Newcombe (1998) Interval estimation for the difference between independent proportions: comparison of eleven methods, Statistics in Medicine 17, 873 to 890, and the Wilson (1927) interval; look them up by web search or fetch if a tool allows it, and say under not_checked if no source could be read; never quote a reference value from memory without saying that it is from memory. The literals in the tests were computed by a script and not taken from a published table, so this check matters. Report every difference with the input, the two values and the contract line you read. Also look for rounding that changes a decision (a change at the move floor, an installs fall at the floor, a share at a withholding limit, an interval end at 0 or at 1, a count at n_min, the printed percent against the exact value) and for an off-by-one at a window or a cohort edge.`,
  },
  {
    key: 'tests',
    text: `Your lens: do the tests and the plan sections earn their place, and are the sections true? Part 1, the house rules: for the test files of T33 to T36 (tests/test_retention_reader.py, tests/test_cohorts.py, tests/test_retention_pipeline.py, tests/test_gate_states_retention.py, tests/test_gate_seeds_retention.py, tests/test_retention_words.py, tests/test_retention_replay.py, tests/test_completeness.py, the edited test_each_form.py, test_rules.py, test_computed_table.py, test_report_sections.py, test_event_frames.py, test_harness.py, test_table_72.py, test_verify_binding.py, test_verify_claims.py, and the data files under tests/data that these tasks added: rules/retention_figures.json, rules/contrast.json, rules/retention_words.json, forms/retention_words.json, replays/retention.json), find tests that repeat another test, tests that only match prose or a constant they import from the code under test, helpers and data rows that no test reads (grep for the name), parametrized rows whose removal changes nothing (prove it: copy the project to ${OUT}/tests/copy, delete the row or the test there, and show which other test still fails when you break the code it guards by a one-line change; or show that none does), and code that nothing tests and nothing calls. Part 2, the sections: for each of the sections T33 to T37 compare what the prose says with the code and the real run: the counts it states (tests, rows, hand-made changes, example sentences) against pytest --collect-only -q on the files it names and against the mutation record of the task (work/Tnn/mutations.json); the files it lists under Files against the file blocks it holds; claims such as refused by a named test against the code; recorded outputs against what the command prints now (run the quoted commands that are cheap, one file at a time); a Step that cannot be replayed in the order the plan gives (a command that needs a file that a later step writes, a file quoted whole whose earlier quote is still named as current, an import of a module that a later task creates, the deletion of tests/case/case_numbers.py in T36 against the file that T01 creates and the later tasks that mention it). For T37 compare every claim of analyst-iv-diagnose/README.md and of the patch of the root README.md with the code (flags, exit codes, the imported names against an ast scan of src, the named-not-computed list against CONTRACT.md 9.6, the counts of tests and examples against pytest --collect-only). Part 3: take twelve of the hand-made changes that the writers say are refused (pick them from the mutation records of T33 to T36, three from each task, favouring the ones that look weakest), apply each one to a COPY of the project under ${OUT}/tests/copy2, run the test the record names and show that it fails. Report each false statement with the section line and the true value.`,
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
