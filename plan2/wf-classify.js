export const meta = {
  name: 'classify-survivors',
  description: 'Classify confirmed surviving mutants (equivalent, test gap, unpinned text, unreachable) with a reproducing test in a scratch copy, then verify each batch independently',
  phases: [
    { title: 'Classify', detail: 'one agent per batch of survivors, in a private scratch copy of the sandbox' },
    { title: 'Verify', detail: 'a second agent per batch tries to refute every non-gap verdict and re-runs every gap test' },
  ],
}

// args: { dir, p2, tranche, batches: [{name, module, n}] }
const D = args.dir
const P2 = args.p2
const CLS = P2 + '/work/classify/cls.py'
const SB = P2 + '/sandbox2/analyst-iv-diagnose'
const RESULTS = D + '/results.jsonl'
const VERDICTS = ['equivalent', 'gap', 'unpinned-text', 'unreachable', 'unclear']
const SEVERITIES = ['result', 'format', 'minor', 'none']

const VERDICT_ITEM = {
  type: 'object',
  properties: {
    id: { type: 'string' },
    verdict: { type: 'string', enum: VERDICTS },
    severity: { type: 'string', enum: SEVERITIES },
    why: { type: 'string' },
    evidence: { type: 'string' },
    test: { type: 'string' },
  },
  required: ['id', 'verdict', 'why'],
}
const CLASSIFY_SCHEMA = {
  type: 'object',
  properties: {
    batch: { type: 'string' },
    verdicts: { type: 'array', items: VERDICT_ITEM },
    test_file: { type: 'string' },
    notes: { type: 'string' },
  },
  required: ['batch', 'verdicts', 'test_file'],
}
const VERIFY_SCHEMA = {
  type: 'object',
  properties: {
    batch: { type: 'string' },
    results: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string' },
          final_verdict: { type: 'string', enum: VERDICTS },
          severity: { type: 'string', enum: SEVERITIES },
          changed: { type: 'boolean' },
          reason: { type: 'string' },
          evidence: { type: 'string' },
          test: { type: 'string' },
        },
        required: ['id', 'final_verdict', 'changed', 'reason'],
      },
    },
    test_file: { type: 'string' },
    notes: { type: 'string' },
  },
  required: ['batch', 'results', 'test_file'],
}

const BACKGROUND = [
  'BACKGROUND',
  'The project is "analyst-iv-diagnose", a Python package (src/analyst_iv_diagnose) that reads product-analytics tables, computes a diagnosis of why a metric moved, and lets a language model write a report that a verifier checks against a ledger of computed facts. Its test suite has 4,487 tests. A mutation-testing tool changed the SOURCE in small ways (one "mutant" = one small edit, for example a flipped comparison, a deleted tuple element, a changed constant) and ran the tests. These mutants are SURVIVORS: with the mutant applied, every test of the whole suite passed (one whole-suite run per mutant, already done). Your job is to decide, for each survivor, why no test notices it.',
  '',
  'Verdicts (pick exactly one per mutant):',
  '- equivalent: the mutant cannot change any observable behaviour (outputs, ledger entries, written files, exit codes, raised errors and their messages, ordering, types) for ANY input the code can receive. You must give the argument, grounded in the code, not a guess.',
  '- gap: the mutant changes behaviour that matters (a number, a boundary, a sign, an order, a verdict, a refusal, a security or fence property, an output format, a contract rule) and no test pins it. You must write a test that PASSES on the original and FAILS on the mutant (see the protocol).',
  '- unpinned-text: the mutant changes only wording of human-readable text (message, help text, report prose, a label) that the contract and design do not fix, so that a test could only match prose. NOTE: wording that goes to the model prompt, wording the contract or design fixes, and keys or labels that other code or files read are NOT unpinned text; they are gaps.',
  '- unreachable: the changed code cannot be executed from any public entry point or by any input that the code can receive (dead or purely defensive code). Show why, naming the guard that makes it unreachable.',
  '- unclear: you could not decide; say exactly what is missing.',
  'For a gap give a severity: result (changes a number, a verdict, a refusal, a checked property or an exit code), format (changes layout, order, an optional field, a name that is written out), minor (cosmetic or rarely visible). Use none for the other verdicts.',
  '',
  'PROJECT RULES FOR TESTS (CLAUDE.md of the repository): before adding a test ask whether anything would break, or be missed, without it; if not, leave it out. A test earns its place by guarding behaviour (a boundary, a reference value, a security property, an output format), not by repeating another test or by matching prose. Prefer one parametrized test to several copies. So: write the SMALLEST test that pins the behaviour, reuse the existing helpers and fixtures, and let one test kill several mutants when it honestly pins one behaviour.',
  '',
  'WHERE THINGS ARE',
  '- Sandbox (READ ONLY for you, never write there): ' + SB + ' (src/analyst_iv_diagnose, tests/, docs/design/*contract.md and *design.md: read them to judge whether a behaviour is specified).',
  '- Mutant rows: ' + RESULTS + ' (one JSON line per survivor; id, module, function, line, edits).',
  '- Batches: ' + D + '/batches.json (name, module, functions, ids).',
  '- Helper: python3 -I ' + CLS + ' <command> (all commands work on a PRIVATE scratch copy that you make):',
  '    prep DEST                      make the scratch copy (src, tests, docs, pyproject, README)',
  '    show ' + RESULTS + ' ID [N]   print the mutant as a diff with N lines of context from the sandbox text',
  '    apply DEST ' + RESULTS + ' ID write the mutant into DEST/src',
  '    reset DEST                     put DEST/src back to the sandbox text (do this after every mutant)',
  '    test DEST [pytest args]        run pytest in DEST with the tool environment (package imported from DEST/src)',
  '    run DEST SCRIPT.py [args]      run a Python script in the same environment (for differential experiments)',
  '',
  'HARD RULES',
  '- Never write inside the sandbox, the repository, or any folder other than your own scratch copy and your own output folder. Never run git commands that change anything. Never use kill -9.',
  '- Never run the whole suite (about 3 CPU minutes, and other jobs are using the CPUs). Run only the test files or test ids you need, always with a timeout, for example: timeout 900 python3 -I ' + CLS + ' test DEST tests/test_x.py -k name -x -q 2>&1 | tail -40. Run one pytest at a time. Some tests build case files once per process (20 to 30 s): that is normal.',
  '- Keep command output short (use tail). Do not print whole files you can read with the Read tool.',
  '- Do not change src files except through the helper (apply/reset). Do not suggest source changes as part of a verdict; if you think code is dead, say so under the verdict unreachable.',
].join('\n')

function classifyPrompt(b, cands) {
  const out = D + '/out/' + b.name
  return [
    BACKGROUND,
    '',
    'YOUR BATCH: ' + b.name + ' (module ' + b.module + '; ' + b.n + ' survivors). Read your entry in ' + D + '/batches.json for the ids, and use "show" for each mutant.',
    'Your scratch copy: ' + D + '/w/' + b.name + ' (make it with prep; remove it with rm -rf at the very end). Your output folder: ' + out + ' (create it with mkdir -p).',
    cands.length ? 'EARLIER CANDIDATE TESTS for this module (already verified to pass on the original code): ' + cands.join(', ') + '. After prep, copy them into DEST/tests/ and run them first against each mutant: a mutant they kill needs no new test (verdict gap, test = their node id, evidence says it was an earlier candidate).' : '',
    '',
    'PROTOCOL for every mutant of the batch:',
    '1. show the mutant. Read the function around it in the sandbox source, the callers, and the tests that exercise it (the mutant row has tests_selected; grep tests/ for the function name and for the changed constant or message). Read the contract/design where the behaviour is specified.',
    '2. Decide the verdict. Think about it the way a skeptical reviewer would: what does the original compute, what does the mutant compute instead, for which inputs do they differ, can such an input reach this line?',
    '3. equivalent / unreachable / unpinned-text: write the reasoning. If a quick differential run could refute you (call the function with a distinguishing input on the original and on the mutant), do it with "run". Do not give an equivalence argument that you have not tried to break.',
    '4. gap: write a test in DEST/tests/test_gap_' + b.name.replace(/-/g, '_') + '.py (one file per batch; add to it as you go; parametrize; clear name and a one-line docstring; follow the style and helpers of the neighbouring test files). Then PROVE it: (a) with the original (reset), the new test passes; run it twice; (b) apply the mutant, the new test fails, and it fails with an ASSERTION about the behaviour (not an import error, a typo or a fixture problem); (c) reset. A test that you did not run on both sides does not count; then the verdict is unclear.',
    '5. One test may kill several mutants of the batch: list the killed ids in the evidence of each.',
    '6. At the end copy your test file to ' + out + '/ (same file name) if you wrote one, write the whole classification as JSON to ' + out + '/classify.json, and return the same object. Every id of the batch must have exactly one verdict. test_file = the path of the file in your output folder, or an empty string when you wrote no test.',
    '',
    'Field guide: why = at most three sentences with the decisive fact; evidence = for gap: the pytest node id and the outcome on the original and on the mutant (for example "original: 2 passed; mutant: 1 failed, assert 3 == 4"); for equivalent/unreachable: the line or guard that proves it, or the differential run you tried; test = the node id (gap only).',
  ].filter((x) => x !== '').join('\n')
}

function verifyPrompt(b, first) {
  const out = D + '/out/' + b.name
  return [
    BACKGROUND,
    '',
    'YOU ARE THE VERIFIER of batch ' + b.name + ' (module ' + b.module + '; ' + b.n + ' survivors). A first agent classified the batch. Its result (JSON) is below. Do not trust it. Your scratch copy: ' + D + '/w/' + b.name + '-v (make it with prep; rm -rf it at the very end). Your output folder: ' + out + ' (it exists; the first agent wrote classify.json and test_gap_*.py there).',
    '',
    'FIRST AGENT RESULT:',
    JSON.stringify(first),
    '',
    'WHAT TO DO',
    '1. Every id of the batch (list them from ' + D + '/batches.json) must end with a final verdict. Ids that the first agent left out, and verdicts unclear: classify them yourself with the same protocol (read, decide, test).',
    '2. For every gap: copy the first agent test file (' + out + '/test_gap_*.py) into your scratch copy tests/. On the ORIGINAL run the test file twice: it must pass both times. For each mutant claimed killed: apply it, run the test node, confirm it FAILS with an assertion about the behaviour (not an error caused by the test itself), reset. If the test passes on the mutant, or fails for a wrong reason, or is flaky, the gap is not proven: fix the test (and re-prove it) or change the verdict. Also judge whether the test is minimal and honest (the project rule: no test that only repeats another test or matches prose).',
    '3. For every equivalent, unreachable and unpinned-text verdict: try hard to REFUTE it. Look for an input that makes original and mutant differ (including error messages, ordering, types, None versus empty, floating point or Fraction exactness, locale or date edge cases) and a path from a public entry point (cli, diagnose.run_diagnosis, the readers, the verifier) that reaches the line. Use "run" for differential experiments. If you refute it, the final verdict is gap and you must write and prove a test as in step 2 (put new tests in ' + out + '/test_gap_' + b.name.replace(/-/g, '_') + '_v.py; do not edit the first agent file). If you cannot refute it after a real attempt, keep the verdict and say what you tried.',
    '4. unpinned-text is only right if the text is NOT fixed by the contract or design, is not part of a model prompt, and is not read by other code. Check that.',
    '5. Write the final classification as JSON to ' + out + '/verify.json and return the same object: results has one entry per id of the batch, changed = true when your final verdict differs from the first agent, reason = what you did and found (at most four sentences), evidence as for the first agent, test = the node id for a gap. test_file = the path of your own test file in the output folder or an empty string.',
  ].join('\n')
}

phase('Classify')
const candidatesByModule = args.candidates || {}
const batches = args.batches
log(batches.length + ' batches, ' + batches.reduce((s, b) => s + b.n, 0) + ' survivors')

const results = await pipeline(
  batches,
  (b) => agent(classifyPrompt(b, candidatesByModule[b.module] || []), {
    label: 'classify ' + b.name, phase: 'Classify', schema: CLASSIFY_SCHEMA,
  }),
  (first, b) => {
    if (!first) return null
    if (first.verdicts.length !== b.n) log('batch ' + b.name + ': ' + first.verdicts.length + ' verdicts for ' + b.n + ' survivors; the verifier completes it')
    return agent(verifyPrompt(b, first), {
      label: 'verify ' + b.name, phase: 'Verify', schema: VERIFY_SCHEMA,
    }).then((v) => ({ first, verify: v }), (e) => ({ first, error: String(e && e.message || e) }))
  },
)

const summary = results.map((r, i) => {
  const b = batches[i]
  if (!r) return { batch: b.name, n: b.n, state: 'classify failed' }
  const count = (list, key, val) => (list || []).filter((x) => x[key] === val).length
  const v = r.verify
  const fin = {}
  for (const x of (v ? v.results : [])) fin[x.final_verdict] = (fin[x.final_verdict] || 0) + 1
  const was = {}
  for (const x of r.first.verdicts) was[x.verdict] = (was[x.verdict] || 0) + 1
  return {
    batch: b.name, n: b.n, first: was, final: v ? fin : 'verify failed',
    changed: v ? count(v.results, 'changed', true) : null,
    tests: [r.first.test_file, v ? v.test_file : ''].filter(Boolean),
    verify_results: v ? v.results : null,
  }
})
return summary
