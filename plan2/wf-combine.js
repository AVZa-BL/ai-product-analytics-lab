export const meta = {
  name: 'combine-gap-tests',
  description: 'Combine two verified halves of the gap tests of one module into a single test file, prove every designated mutant is killed by it, then verify each job independently',
  phases: [
    { title: 'Combine', detail: 'one agent per module: merge the two verified files into one minimal file, prove it with chk_merged.py' },
    { title: 'Verify', detail: 'a second agent per module re-runs chk_merged.py and judges the file' },
  ],
}

// args: { p2, jobs: [{name, file, dir, n}] }
// dir = JOBDIR made by prep_combine.py: parts/<group>/<file> (two verified files), rows.json, dispositions.json,
// designation.json ([{id,file}] for every disposition "test"), results.jsonl (mutant rows for the tools)
const P2 = args.p2
const CLS = P2 + '/work/classify/cls.py'
const CHK = P2 + '/work/classify/chk_merged.py'
const SB = P2 + '/sandbox2/analyst-iv-diagnose'
const RUFF = SB + '/.venv/bin/ruff'

const RESULT_SCHEMA = {
  type: 'object',
  properties: {
    name: { type: 'string' },
    file: { type: 'string' },
    lines: { type: 'number' },
    test_functions: { type: 'number' },
    changes: { type: 'array', items: { type: 'string' } },
    dispositions: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string' },
          disposition: { type: 'string', enum: ['test', 'evidence-only'] },
          tests: { type: 'array', items: { type: 'string' } },
          reason: { type: 'string' },
        },
        required: ['id', 'disposition', 'reason'],
      },
    },
    chk: { type: 'string' },
    issues_left: { type: 'array', items: { type: 'string' } },
    notes: { type: 'string' },
  },
  required: ['name', 'file', 'dispositions', 'changes', 'chk'],
}

const BACKGROUND = [
  'BACKGROUND',
  'The project is "analyst-iv-diagnose", a Python package (src/analyst_iv_diagnose) that reads product-analytics tables, computes a diagnosis of why a metric moved, and lets a language model write a report that a verifier checks against a ledger of computed facts. Its suite has 4,487 tests. A mutation-testing tool changed the SOURCE in small ways (one "mutant" = one small edit) and ran the tests; some mutants SURVIVED (all tests passed). Earlier agents classified every survivor; the VERIFIED GAPS (the mutant changes behaviour and no test noticed) were merged, in two halves that each cover a different set of mutants of the SAME module, into two test files with the same name. Each half is verified (it passes on the original code and fails on its own designated mutants). YOUR JOB is to COMBINE the two halves into ONE file of the smallest honest size that still kills every designated mutant of both halves.',
  '',
  'PROJECT RULES (CLAUDE.md of the repository): before adding or keeping a test ask whether anything would break, or be missed, without it; if not, leave it out. Keep as little as possible. A test earns its place by guarding behaviour (a boundary, a reference value, a security property, an output format), not by repeating another test or by matching prose. Prefer ONE PARAMETRIZED test to several copies.',
  '',
  'THE POLICY THE HALVES FOLLOWED (keep the dispositions as they are; only change one with a strong reason, and say so): disposition "test" = the mutant must be killed by a test of the combined file; "evidence-only" = no test (a record-flag row, or a minor wording-only row). No test may match a whole prose sentence of a message; a short fragment is fine when it pins a routing or meaning.',
  '',
  'TEST STYLE',
  '- The combined file is tests/<file> (the name is given below). It starts with `from __future__ import annotations` and a module docstring of one or two sentences saying what the file pins (behaviour that the rest of the suite left unpinned). Plain-word test names, a one-line docstring only where the name is not enough, parametrize with ids, reuse helpers and fixtures that already exist in the ordinary tests/ files.',
  '- One set of imports, one copy of each helper (the two halves probably both define helpers such as bound, cited, ledger, lines: keep one each, or use the ones of the ordinary tests). Merge tests of the two halves that pin the same behaviour into one parametrized test; do not keep two tests that kill the same mutants unless they pin different behaviour.',
  '- NO SIDE EFFECTS AT IMPORT on another test module: a half may add keys to another test module\'s global dict (for instance test_verify_binding.VARIANTS) when it is imported. That changes what the other module\'s tests see and makes the suite order dependent. Replace it by a local dict, a fixture or a helper of the combined file, and check that the helper still builds the same ledger.',
  '- The combined file must pass on the original code (twice), be ruff clean (ruff check and ruff format --check, see below), and run in under two minutes. It must not import anything from a tests/test_gap_* or test_pins_* file of another module.',
  '',
  'WHERE THINGS ARE',
  '- Sandbox (READ ONLY for you, never write there): ' + SB + '.',
  '- The job folder (given below) holds: parts/<group>/<file> (the two verified halves), rows.json (one object per verified gap: id, module, line, severity, record_flag, original, mutated, reason), dispositions.json (the final dispositions of both halves: id, disposition, file, tests = node ids in the half that kill it, reason, part), designation.json ([{"id","file"}] for every disposition "test" of both halves, with the name of the combined file) and results.jsonl (the mutant rows, used by the tools).',
  '- Helper to make a private scratch copy, apply mutants and run pytest: python3 -I ' + CLS + ' <command>  (prep DEST | show RESULTS ID [N] | apply DEST RESULTS ID | reset DEST | test DEST [pytest args] | run DEST SCRIPT.py). DEST must be an ABSOLUTE path.',
  '- The proof tool: python3 -I ' + CHK + ' DEST RESULTS.jsonl DESIGNATION.json [--only-file NAME]  -- DEST is your scratch copy, which must already hold your combined file in DEST/tests; it runs the file twice on the original (must pass, same count), then applies each designated mutant and runs ONLY that file (must FAIL on a test), and prints IDLE for every test case that failed for no designated mutant (such a test misses nothing: delete it or the parametrize case) and a last line `designated N not killed M idle K`. It is slow (about one minute per mutant, more when the machine is busy); run it in the background with nohup, redirect to a file in your output folder, and poll the file with sleep 60 between looks (never sleep more than 100 seconds in one command). Run ONE chk_merged.py at a time.',
  '- Lint: cd DEST && ' + RUFF + ' check --no-cache tests/<file> && ' + RUFF + ' format --check --no-cache tests/<file>.',
  '',
  'HARD RULES',
  '- Never write inside the sandbox, the repository, or any folder other than your own scratch copy and your own output folder. Never run git commands that change anything. Never use kill -9.',
  '- Never run the whole suite (about 3 CPU minutes, other jobs use the CPUs). Run only your own file or the few tests you need, always with a timeout. One pytest process at a time (except that chk_merged.py runs its own).',
  '- Keep command output short (tail). Do not print whole files you can read with the Read tool.',
].join('\n')

function combinePrompt(j) {
  const out = j.dir + '/out'
  return [
    BACKGROUND,
    '',
    'YOUR JOB: ' + j.name + ' (combined file tests/' + j.file + '; ' + j.n + ' verified gap mutants in the job folder ' + j.dir + ').',
    'Your scratch copy: ' + j.dir + '/w/c (make it with prep; remove it with rm -rf at the very end). Your output folder: ' + out + ' (create it with mkdir -p).',
    '',
    'STEPS',
    '1. Read the two halves (' + j.dir + '/parts/*/' + j.file + ') and dispositions.json. Note the helpers, imports and any import-time side effect on another test module.',
    '2. Write the combined file in your scratch copy DEST/tests/' + j.file + ': one set of imports and helpers, tests merged where they pin the same behaviour, side effects at import removed.',
    '3. Lint it; run it twice on the original; fix until clean and green.',
    '4. Run chk_merged.py (background, polling) with ' + j.dir + '/results.jsonl and ' + j.dir + '/designation.json; every designated mutant must print KILLS and no IDLE may remain. For a NOKILL or an IDLE: read the mutant (`show`), repair or remove the test (an idle test case goes), and re-run.',
    '5. Copy the final file to ' + out + '/' + j.file + '. Write ' + out + '/combined.json = the object you return: name, file, lines, test_functions, changes (one line each: what you merged, dropped or rewrote), dispositions (every id of dispositions.json with exactly one disposition, tests = the node ids of the COMBINED file that kill it, reason), chk = the last line of the final chk_merged.py run, issues_left, notes.',
    '',
    'Return the same object as structured output.',
  ].join('\n')
}

function verifyPrompt(j, first) {
  const out = j.dir + '/out'
  return [
    BACKGROUND,
    '',
    'YOU ARE THE VERIFIER of the job ' + j.name + ' (combined file tests/' + j.file + '). A first agent combined the halves. Its result is below; do not trust it. Your scratch copy: ' + j.dir + '/w/v (make it with prep, copy ' + out + '/' + j.file + ' into its tests/; rm -rf it at the very end).',
    '',
    'FIRST AGENT RESULT:',
    JSON.stringify(first),
    '',
    'WHAT TO DO',
    '1. Every id of ' + j.dir + '/rows.json must have exactly one disposition in the result, and the dispositions must equal those of dispositions.json unless the result gives a reason. Check the lists yourself.',
    '2. Read the combined file: no whole-sentence prose matching, no copies, one set of imports and helpers, no import-time side effect on another test module (grep for assignments to names imported from other test modules), no import from test_gap_*/test_pins_* files of other modules, plain names. Fix what is wrong by editing the file in ' + out + '/ (and in your scratch copy).',
    '3. RE-PROVE: run chk_merged.py yourself (background with nohup, poll) on the final file with ' + j.dir + '/results.jsonl and a designation file that you write from the final dispositions. Every designated mutant must print KILLS, the file must pass twice on the original, no IDLE may remain, ruff check and ruff format --check clean. Run the file together with the ordinary test file it borrows helpers from (pytest of both in one process) to confirm that the two do not interfere.',
    '4. Write ' + out + '/verify.json = the object you return (same fields as the first result; changes = what YOU changed, one line each; chk = the last line of your own final chk_merged.py run). The file in ' + out + '/ must be the one you proved.',
    '',
    'Return the same object as structured output.',
  ].join('\n')
}

const results = await pipeline(
  args.jobs,
  (j) => agent(combinePrompt(j), { label: 'combine:' + j.name, phase: 'Combine', schema: RESULT_SCHEMA }),
  (first, j) =>
    first
      ? agent(verifyPrompt(j, first), { label: 'verify:' + j.name, phase: 'Verify', schema: RESULT_SCHEMA }).then(
          (v) => ({ job: j.name, first, verify: v }),
          (e) => ({ job: j.name, first, error: e.message }),
        )
      : { job: j.name, first: null },
)
return results.filter(Boolean).map((r) => ({
  job: r.job,
  file: r.verify ? r.verify.file : r.first ? r.first.file : null,
  lines: r.verify ? r.verify.lines : null,
  chk_first: r.first ? r.first.chk : null,
  chk_verify: r.verify ? r.verify.chk : null,
  changes: r.verify ? r.verify.changes : null,
  issues_left: r.verify ? r.verify.issues_left : null,
  error: r.error || null,
}))
