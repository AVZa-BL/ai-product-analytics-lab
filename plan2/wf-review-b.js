export const meta = {
  name: 'review-log-and-lifecycle',
  description: 'Read-only review of the built tasks T26 to T32 (change log, events, gates, reasons, event frames, players and lifecycle) by five lenses; each lens has its findings re-checked by a second agent that tries to refute them',
  phases: [
    { title: 'Review', detail: 'five reviewers, one lens each, probing the built code with their own examples' },
    { title: 'Verify', detail: 'one skeptic per lens re-runs the evidence of every finding and tries to refute it' },
  ],
}

const P2 = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2'
const PROJ = P2 + '/sandbox2/analyst-iv-diagnose'
const OUT = P2 + '/work/review-T32'

const PREAMBLE = `You review code that was built test-first for the plan of a Python command-line tool, analyst-iv-diagnose (tasks T00 to T32 are built; the cut line T25 was reviewed before; you review what was built after it, T26 to T32). You are READ-ONLY on the project: never edit, create or delete any file under ${PROJ}, ${P2}/sections, ${P2}/contract, ${P2}/final.json or ${P2}/work/partial-f (a replay of the plan is running there), never run git, never run the whole test suite (the lead's gate does that), never call a network or a model. You may run single test files with the project venv: cd ${PROJ} && PYTEST_ADDOPTS='-p no:cacheprovider' .venv/bin/python -m pytest tests/<file>.py -q (repeat the export in every shell command; the environment does not persist). Probe code goes under ${OUT}/<your lens>/ (create it): write a script there that imports analyst_iv_diagnose from the project venv (.venv/bin/python script.py; the package is installed in editable mode) and calls the built code with examples of YOUR OWN, not copies of the examples in tests/data. A finding without a command you ran and the output you saw is not a finding: say so under not_checked instead.

Where things are. Project: ${PROJ} (src/analyst_iv_diagnose/*.py, tests/). Slice 1 on main, read only: ${P2}/sandbox2/analyst-iv/src/analyst_iv. The contract that the code must follow: ${P2}/contract/CONTRACT.md (its section 14 at the end AMENDS everything above it for the re-base onto main's slice 1 and for what T25 to T32 built, items 10 to 17; where the two disagree section 14 wins; the numbering of CONTRACT.md differs from the committed contract after section 3, cite your section numbers as CONTRACT.md N). The design: ${P2}/base2/analyst-iv-diagnose/docs/design/ (the design document, revision 7, and the committed contract revision 7). The plan sections that quote the code: ${P2}/sections/T26.md to T32.md (each is the text of one task of the plan: why, the files quoted whole, the commands with their real output). The task list with dependencies and what each task is to build: ${P2}/final.json (read the entries T26 to T38). Notes of the writers for later tasks: ${P2}/work/relay.md. The writers' own status: ${P2}/status/T26.result.json to T32.result.json (their deviations, unverified lists, hand-made changes). The case files (a real-size example): ${PROJ}/tests/case_data.py shows how the tests read them.

What the tasks built: T26 the change-log reader (readers/changelog.py), the relations of an event to the onset of the change (events.py: relations, candidates, the chance count, the coverage of the log); T27 the log in the pipeline (quality.py, computed_table.py, gates.py, diagnose.py, tables.py, report.py, cli.py: one unread EventGate per logged event, the events table, the --changelog flag); T28 the rival, the gate and the six event gate states (hypotheses.py, gates.py, tables.py: fits of the rival, EventGate.line, the printed gate line, the notice beside a free-text action); T29 reasons, free-text actions and the order rule (verify_reasons.py: conditions 5, 6 and 7, the typed run_check and the free-text product_action with its 32 markers, the installs statement; draft.ACT_MARKERS; tables.data_needs_line; verify_gates.py); T30 event frames D13 (verify_binding.py, verify_claims.py, verify_figures.py: a sentence about an event is read frame by frame F1 to F6, the singling-out words, the absence forms); T31 the players reader and the lifecycle flows (readers/players.py, lifecycle.py); T32 the lifecycle in the pipeline (the players tie-out, the Lifecycle section, the blockers lifecycle_basis and identities_failed, the fit of new_players_move_with_movement, the class of D19 words).

Known and already recorded, do NOT report them again: kind acts is not tied to action product_action (nothing reads KIND_RULES); the kind != additive clause of diagnose._with_log is guarded by no test; verify_binding.py and verify_claims.py import the private _without_quotations of verify_figures; the harness fixture() recipes keep the base gates; the writers' own unverified lists; ruff format is not enforced and three earlier files are unformatted; the examples count 99 of 165 is a sum, not a recount by a program; one example row of T29 is added by T34 or T35.

House rules of this project (CLAUDE.md): before adding or keeping a test, a helper, a config option, a CI job or a document, ask whether anything would break, or be missed, without it; if not it should not be there. A test earns its place by guarding behaviour (a boundary, a reference value, a security property, an output format), not by repeating another test or by matching prose. Prefer one parametrized test to several copies. Show evidence for a cut and say what remains unverified. A rule of the design: no word that a file wrote may reach the model prompt outside a fence (the fence module), and no word that a model wrote may be printed unescaped in the report.

How to report. Return the structured result: findings (each with a short id like R2-03, severity: blocker = wrong behaviour on realistic input or a security hole or a plan section that cannot replay; major = a rule of the contract broken or a guard missing that a later task relies on; minor = a weakness that is unlikely to bite; nit = wording or style), the task that owns it (T26 to T32), the file and line, the claim in one sentence, the evidence (the command you ran, trimmed, and what it printed), and the fix you suggest in one or two sentences. Also list checked_ok (what you tried that held, one line each, with how many probes) and not_checked (what you could not check and why). Be exact and stingy: ten findings that are real are worth more than forty that are not. Write the same JSON to ${OUT}/<your lens>.json as well.`

const LENSES = [
  {
    key: 'rules',
    text: `Your lens: do the checks of T29 and T30 do what the contract says? Read CONTRACT.md sections 7, 8 and 9.4 (the rules D8, D13, D15, D16, D17, the conditions 1 to 7 of a product action, the frames F1 to F6, the tables of passing and failing example sentences, the closed word lists) and section 14 items 11 to 17. Then probe verify_binding, verify_claims, verify_figures, verify_gates and verify_reasons (and verify.verify) with at least 80 sentences of your own that sit just on each side of a rule: a sentence about an event that says only, sole, unique or no other; a frame with the lag one day off, the wrong sign, the wrong series, the wrong date; an apposition that smuggles a story; a free-text action with a marker (that, which, so that, in order to, to win back, whose) in a later clause, in capitals, inside another word; a free-text action for a closed event, for an event whose rival has not been investigated, whose investigate sentence was dropped after two repairs; a typed run_check with the share, days or check off by one; a hypothesis that cites an event with no relation entry; a sentence about a lifecycle flow that says hazard, survival, quit, lost for good, churn without citing the late-arriving data check. Use tests/rules_harness.py (fixture, run the checks) and the tests of T29 and T30 (tests/test_reasons_step5.py, tests/test_event_frames.py) to see how a ledger, gates and closed sets are built, and type each sentence as a model would answer. Report (a) a sentence that a rule must refuse and the checks accept (a false pass: the dangerous direction), (b) a sentence that is plainly fine and a check refuses (a false fail), and (c) a rule of CONTRACT.md section 8 or 9.4 for which you find no code and no test. Order your findings by the danger of the false pass.`,
  },
  {
    key: 'fence',
    text: `Your lens: hostile input, escaping and the fence, for the files that T26 to T32 added: the change log (readers/changelog.py: event names, kinds, scopes, free text, dates, the header, a BOM, a NUL, a lone surrogate, a very long cell, a cell that holds a prompt-injection sentence, markdown, a table bar, a backtick, a line feed, a formula, a name that looks like a figure or like another event's name, a hundred thousand rows, two events with the same name) and the players file (readers/players.py: player ids that hold the same, a date that is not ISO, a first_seen after the active day, an empty id). Follow each hostile word from the reader through the ledger and the gates into (a) the model requests that diagnose.py and verify.py build (every word a file wrote must stand inside a fence block: EventGate.line, the gate statement, the rival text, the notice and every line that statement() puts into the draft request; read repair.py, fence.py, gates.py, tables.py and find any path where log text reaches the prompt or the repair feedback outside a fence), (b) the report in Markdown and in JSON (the events table, the gate line, the lifecycle table, the notice; tables.py and report.py escape), (c) the status line and the messages that cli.py prints to stderr (a word of a file in an error message; --changelog and --players with a missing file, a directory, a file over the limit). Also the saved answers of a model: a free-text action that holds a blocker line, a notice, a gate line or a markdown table of its own; whether a model sentence can stand for a line that code prints (the final check of run_diagnosis). Report only what you reproduced.`,
  },
  {
    key: 'pipeline',
    text: `Your lens: the composed pipeline with the change log and the players file, and its fit to the tasks that come next. Read CONTRACT.md sections 1, 4, 5, 9 and 14 and the design, then read diagnose.py (including _with_log), gates.py (the six event gate states, the order of the conditions, the blockers, the day pair), hypotheses.py, quality.py (the checks, players_tie_out), computed_table.py, tables.py, report.py, cli.py and the tests test_log_pipeline.py, test_gate_states.py, test_lifecycle_pipeline.py, test_end_to_end.py, test_cli.py, and run the command offline on the replays in tests/replays and on variants that you write under ${OUT}/pipeline/ with the case files of tests/case_data.py (file sets A, B, C and the day pair): a change log with no event in the window, with one event, with a campaign, a holiday, a release that the data refutes; a log whose scope never moved; an event on the onset day; a players file that does not tie out, one with a day missing inside a window, one on a basis that offers no lifecycle; both files at once; --no-model with and without --replay. Check: the six gate states and the order in which the conditions are read against CONTRACT.md 9.4, the blockers against 9.5, what each ending prints and its exit status, that the report holds every line the code owes (gate lines, notice, data-needs lines, Not shown) and no sentence a model could use to stand for one, and that the numbers printed for relations, candidates, the chance count and the lifecycle flows agree with an independent recomputation you write from the case files (onset, lag, scope share, the number of events within L days, new, retained, resurrected and churned, the identities, the tie-out) - report any difference. Then read final.json entries T33 to T38 and work/relay.md and list every assumption of a later task that the built T26 to T32 contradict or do not provide (names, signatures, the place where they plug in: installs, retention, the contrast, the installs statement, the looks phrase, the replay and live-run tasks), with the entry and the file. Also list anything in T26 to T32 that is a stub which a later task must replace and that no later task names.`,
  },
  {
    key: 'numbers',
    text: `Your lens: are the numbers right? The tasks T26 and T31 compute figures from files, and T27 to T32 print them: the relations of an event to the onset of the change (events.py: the lag in days, in_window, scope_moved, scope_share, scope_share_base, overlaps, overlaps_in_scope, onset_series), the candidates of the window and their count in L days, the chance count, the coverage of the log (events_listed, the days without an entry), the share floors and the withheld entries, and the lifecycle flows (lifecycle.py: active before and after, new, retained, resurrected, churned, the identities, quick ratio, new_change_pct) and the players tie-out. Read the formulas in CONTRACT.md (sections 2, 3, 6, 9 and 14) and the design, then write your OWN independent implementation under ${OUT}/numbers/ (plain python with the csv module and datetime, not importing analyst_iv_diagnose for the computation) and compare it with the built code on (a) the case files of tests/case_data.py, (b) at least 40 small hand-made change logs and players files that you generate (events before, inside and after the window; point events and events with an end date; scopes of one and of two dimensions; a rollout share; events on the first and the last day; two events on one day; a leap day; a window of one day and of seven days; a player first seen on the later window's first day; a player active on one day only; empty files; one player in every day; ties in the onset), and (c) the figures that the report prints (run the command offline and read the printed tables). Report every difference with the input, the two values and the contract line you read. Also look for rounding that changes a decision (a share at the floor, a lag at 0, a count at n_min, a change at the move floor) and for an off-by-one at a window edge.`,
  },
  {
    key: 'tests',
    text: `Your lens: do the tests and the plan sections earn their place, and are the sections true? Part 1, the house rules: for the test files of T26 to T32 (tests/test_changelog.py or the file that T26 added, test_events*.py, test_log_pipeline.py, test_gate_states.py, test_reasons_step5.py, test_gate_seeds.py, test_event_frames.py, test_players.py, test_lifecycle.py, test_lifecycle_pipeline.py, the edited test_each_form.py, test_rules.py, test_end_to_end.py, test_report_sections.py, test_verify.py, test_verify_reasons.py, test_table_72.py and the data files under tests/data that these tasks added), find tests that repeat another test, tests that only match prose or a constant they import from the code under test, helpers and data rows that no test reads (grep for the name), parametrized rows whose removal changes nothing (prove it: copy the project to ${OUT}/tests/copy, delete the row or the test there, and show which other test still fails when you break the code it guards by a one-line change; or show that none does), and code that nothing tests and nothing calls. Part 2, the sections: for each of the sections T26 to T32 compare what the prose says with the code and the real run: the counts it states (tests, rows, hand-made changes, example sentences) against pytest --collect-only -q on the files it names and against the mutation record of the task (work/Tnn/mutations.json); the files it lists under Files against the file blocks it holds; claims such as 'refused by' a named test against the code; recorded outputs against what the command prints now (run the quoted commands that are cheap, one file at a time); a Step that cannot be replayed in the order the plan gives (a command that needs a file that a later step writes, a file quoted whole whose earlier quote is still named as current, an import of a module that a later task creates). Part 3: take twelve of the hand-made changes that the writers say are refused (pick them from the mutation records of T28 to T32, three from each of four tasks, favouring the ones that look weakest), apply each one to a COPY of the project under ${OUT}/tests/copy2, run the test the record names and show that it fails. Report each false statement with the section line and the true value.`,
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
