export const meta = {
  name: 'merge-gap-tests',
  description: 'Merge the verified gap tests of each module group into one minimal, parametrized test file per module, prove every designated mutant is killed by it, then verify each group independently',
  phases: [
    { title: 'Merge', detail: 'one agent per group: apply the merge policy, write test_pins_<module>.py files in a private scratch copy, prove them with chk_merged.py' },
    { title: 'Verify', detail: 'a second agent per group re-runs chk_merged.py, judges policy and quality, removes idle tests' },
  ],
}

// args: { dir, p2, groups: [{name, modules: [..], n, n_record}] }
const D = args.dir
const P2 = args.p2
const CLS = P2 + '/work/classify/cls.py'
const CHK = P2 + '/work/classify/chk_merged.py'
const SB = P2 + '/sandbox2/analyst-iv-diagnose'
const RUFF = SB + '/.venv/bin/ruff'

const DISPOSITIONS = ['test', 'evidence-only']
const MERGE_SCHEMA = {
  type: 'object',
  properties: {
    group: { type: 'string' },
    files: { type: 'array', items: { type: 'string' } },
    dispositions: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string' },
          disposition: { type: 'string', enum: DISPOSITIONS },
          file: { type: 'string' },
          tests: { type: 'array', items: { type: 'string' } },
          reason: { type: 'string' },
        },
        required: ['id', 'disposition', 'reason'],
      },
    },
    chk: { type: 'string' },
    notes: { type: 'string' },
  },
  required: ['group', 'files', 'dispositions', 'chk'],
}
const VERIFY_SCHEMA = {
  type: 'object',
  properties: {
    group: { type: 'string' },
    files: { type: 'array', items: { type: 'string' } },
    dispositions: MERGE_SCHEMA.properties.dispositions,
    changes: { type: 'array', items: { type: 'string' } },
    issues_left: { type: 'array', items: { type: 'string' } },
    chk: { type: 'string' },
    notes: { type: 'string' },
  },
  required: ['group', 'files', 'dispositions', 'changes', 'chk'],
}

const BACKGROUND = [
  'BACKGROUND',
  'The project is "analyst-iv-diagnose", a Python package (src/analyst_iv_diagnose) that reads product-analytics tables, computes a diagnosis of why a metric moved, and lets a language model write a report that a verifier checks against a ledger of computed facts. Its suite has 4,487 tests. A mutation-testing tool changed the SOURCE in small ways (one "mutant" = one small edit) and ran the tests; some mutants SURVIVED (all tests passed). Earlier agents classified every survivor. The ones below are the VERIFIED GAPS: the mutant changes behaviour and no test noticed. Each has a first test that was written to kill it (in an earlier tranche file; it passes on the original and fails on the mutant). Those first tests are many, overlapping and written one batch at a time. YOUR JOB is to MERGE them into the smallest honest set of tests that still kills every mutant that deserves a test.',
  '',
  'PROJECT RULES (CLAUDE.md of the repository): before adding or keeping a test ask whether anything would break, or be missed, without it; if not, leave it out. Keep as little as possible. A test earns its place by guarding behaviour (a boundary, a reference value, a security property, an output format), not by repeating another test or by matching prose. Prefer ONE PARAMETRIZED test to several copies.',
  '',
  'MERGE POLICY (decided by the owner of the work; follow it, and record your decision per mutant):',
  '- disposition "test": the mutant must be killed by a test of the merged file. Use it for every mutant of severity result or format, and for a severity minor mutant only when it changes a boundary or limit, a reference value, a security or fence property, an error category, an order that is written out, or a name or key that other code or a file reads.',
  '- disposition "evidence-only": no test is written. Use it for every row whose record_flag is true (a frozen=/kw_only=/slots= change of a dataclass line) and for a minor mutant that changes only the WORDING of a message, help text or prose that the contract and design do not fix and that a test could only match as prose. Give the reason in one sentence. A minor row that the first agent killed by matching a whole sentence is evidence-only unless a fragment can pin a real routing or meaning honestly.',
  '- Prompt wording sent to the model is a gap only where the code routes different text to different cases (pin the routing by a short fragment, not the whole sentence).',
  '',
  'TEST STYLE',
  '- One new file per module: tests/test_pins_<module>.py where <module> is the module path without the package and with / replaced by _ (readers/docx.py -> test_pins_readers_docx.py). Start it with `from __future__ import annotations` and a module docstring of one or two sentences saying what the file pins (behaviour that the rest of the suite left unpinned). Follow the style of the neighbouring tests: plain-word test names, a one-line docstring only where the name is not enough, parametrize with ids, reuse helpers and fixtures that already exist in tests/ (import them the way the first tests did).',
  '- Merge tests that pin the same behaviour into one parametrized test; drop a test whose mutants are all evidence-only; do not keep two tests that kill the same mutants unless they pin different behaviour. No test may match a whole prose sentence of a message; a short fragment is fine when it is the routing or meaning that is pinned.',
  '- The merged files must pass on the original code (run twice) and be ruff clean (ruff check, see below). A whole merged file should run in under two minutes.',
  '- Do not write tests that import anything from a tests/test_gap_* file: the merged files must stand alone (helpers from the ordinary tests/ files are fine).',
  '',
  'WHERE THINGS ARE',
  '- Sandbox (READ ONLY for you, never write there): ' + SB + '.',
  '- Group folder: ' + D + '/<group>/ holds rows.json (one object per verified gap: id, module, line, severity, record_flag, original, mutated, test = the first test node id, tests_dir = the folder with the first tranche test file, reason = what the verifier found) and results.jsonl (the mutant rows, used by the tools).',
  '- The first tests are in the test_gap_*.py files of each row\'s tests_dir (the node id in `test` names the file).',
  '- Helper to make a private scratch copy, apply mutants and run pytest: python3 -I ' + CLS + ' <command>  (prep DEST | show RESULTS ID [N] | apply DEST RESULTS ID | reset DEST | test DEST [pytest args] | run DEST SCRIPT.py). DEST must be an ABSOLUTE path.',
  '- The proof tool: python3 -I ' + CHK + ' DEST RESULTS.jsonl DESIGNATION.json [--only-file NAME]  -- DEST is your scratch copy, which must already hold your merged files in DEST/tests; DESIGNATION.json = [{"id": mutant id, "file": "test_pins_x.py"}] for every disposition "test"; it runs each merged file twice on the original (must pass, same count), then applies each designated mutant and runs ONLY its file (must FAIL on a test), and prints IDLE for every test case that failed for no designated mutant (such a test misses nothing: delete it or the parametrize case) and a last line `designated N not killed M idle K`. It is slow (about one minute per mutant); run it in the background with nohup, redirect to a file in your output folder, and poll the file with sleep 60 between looks (never sleep more than 100 seconds in one command). Run ONE chk_merged.py at a time.',
  '- Lint: cd DEST && ' + RUFF + ' check --no-cache tests/test_pins_*.py (from your scratch copy root).',
  '',
  'HARD RULES',
  '- Never write inside the sandbox, the repository, or any folder other than your own scratch copy and your own output folder. Never run git commands that change anything. Never use kill -9.',
  '- Never run the whole suite (about 3 CPU minutes, other jobs use the CPUs). Run only your own files or the few tests you need, always with a timeout. One pytest process at a time (except that chk_merged.py runs its own).',
  '- Keep command output short (tail). Do not print whole files you can read with the Read tool.',
].join('\n')

function mergePrompt(g) {
  const out = D + '/out/' + g.name
  return [
    BACKGROUND,
    '',
    'YOUR GROUP: ' + g.name + ' (modules ' + g.modules.join(', ') + '; ' + g.n + ' verified gap mutants, ' + g.n_record + ' of them with record_flag). Rows: ' + D + '/' + g.name + '/rows.json; mutant rows for the tools: ' + D + '/' + g.name + '/results.jsonl.',
    'Your scratch copy: ' + D + '/w/' + g.name + ' (make it with prep; remove it with rm -rf at the very end). Your output folder: ' + out + ' (create it with mkdir -p).',
    '',
    'STEPS',
    '1. Read rows.json. Read the first test files (the files named by the `test` field, in each row\'s tests_dir). For each row decide the disposition by the policy, and write the reason.',
    '2. Look at the existing tests of each module (grep tests/ in the sandbox for the module\'s functions) so that a merged test follows their helpers and style.',
    '3. Write the merged files in your scratch copy DEST/tests/ (one per module of the group that has at least one disposition "test"). Group mutants that pin one behaviour into one parametrized test; choose ids that say what the case pins.',
    '4. Lint them; run each file twice on the original; fix until clean and green.',
    '5. Write DESIGNATION.json = ' + out + '/designation.json with one {"id","file"} per disposition "test", then run chk_merged.py (background, polling) with --only-file per file or on all, and read the result. Every designated mutant must print KILLS. For a NOKILL: find out why (read the mutant with `show`), repair the test or, if it is right to do so under the policy, change that mutant to evidence-only with the reason. Remove every IDLE test case (and re-run chk_merged.py for the changed file).',
    '6. Copy the final merged files to ' + out + '/ (same names). Write ' + out + '/merged.json = the object you return (group, files, dispositions [{id, disposition, file, tests (node ids of the merged file that kill it), reason}], chk = the last line of the final chk_merged.py run, notes). EVERY id of rows.json must have exactly one disposition.',
    '',
    'Return the same object as structured output.',
  ].join('\n')
}

function verifyPrompt(g, first) {
  const out = D + '/out/' + g.name
  return [
    BACKGROUND,
    '',
    'YOU ARE THE VERIFIER of group ' + g.name + ' (modules ' + g.modules.join(', ') + '; ' + g.n + ' verified gap mutants). A first agent merged the tests. Its result is below; do not trust it. Your scratch copy: ' + D + '/w/' + g.name + '-v (make it with prep, copy the merged files from ' + out + '/ into its tests/; rm -rf it at the very end).',
    '',
    'FIRST AGENT RESULT:',
    JSON.stringify(first),
    '',
    'WHAT TO DO',
    '1. Every id of ' + D + '/' + g.name + '/rows.json must have exactly one disposition. Check the list against rows.json (the ids) yourself.',
    '2. Judge each disposition by the policy, independently: a result or format row left as evidence-only needs a strong reason, and a "test" row of minor severity needs a boundary, reference value, security/fence property, error category, written-out order, or a name or key that other code reads. Look at each evidence-only row whose record_flag is false: read the mutant (`show`) and the code, and decide whether a reviewer would call it a behaviour that should be pinned. Change a disposition when you can justify it (and then write or remove the test and re-prove it).',
    '3. Judge the test files: plain names, parametrized where tests pin the same behaviour, no prose matching of whole sentences, no copies, helpers reused, no import from test_gap_* files, ruff clean. Fix what is wrong by editing the files in ' + out + '/ (and in your scratch copy).',
    '4. RE-PROVE: run chk_merged.py yourself on the final files (background with nohup, poll; see the tool description) with a designation file that you write from the final dispositions. Every designated mutant must print KILLS, every merged file must pass on the original, and no IDLE may remain (delete idle tests or cases and re-prove the file). If a group is large, run the files one at a time with --only-file.',
    '5. Write ' + out + '/verify.json = the object you return: group, files, dispositions (the final list), changes (what you changed, one line each), issues_left (what you could not fix), chk (the last line of your final chk_merged.py run, with its file name), notes. The final merged files in ' + out + '/ must be the ones you proved.',
    '',
    'Return the same object as structured output.',
  ].join('\n')
}

const results = await pipeline(
  args.groups,
  (g) => agent(mergePrompt(g), { label: 'merge:' + g.name, phase: 'Merge', schema: MERGE_SCHEMA }),
  (first, g) =>
    first
      ? agent(verifyPrompt(g, first), { label: 'verify:' + g.name, phase: 'Verify', schema: VERIFY_SCHEMA }).then(
          (v) => ({ group: g.name, first, verify: v }),
          (e) => ({ group: g.name, first, error: e.message }),
        )
      : { group: g.name, first: null },
)
return results.filter(Boolean).map((r) => ({
  group: r.group,
  files: r.verify ? r.verify.files : r.first ? r.first.files : null,
  chk_first: r.first ? r.first.chk : null,
  chk_verify: r.verify ? r.verify.chk : null,
  changes: r.verify ? r.verify.changes : null,
  issues_left: r.verify ? r.verify.issues_left : null,
  dispositions: r.verify ? r.verify.dispositions : r.first ? r.first.dispositions : null,
  error: r.error || null,
}))
