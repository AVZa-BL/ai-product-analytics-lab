export const meta = {
  name: 'analyst-iv-diagnose-build3',
  description: "Build the tasks T18 to T38 of the slice 2 plan test-first on main's light slice 1 (T00 to T17 are re-based and done), one layer per run, write each plan section from the tested code",
  phases: [
    { title: 'Load', detail: 'read the agreed task list from final.json and the results of tasks already built' },
    { title: 'Scaffold', detail: 'layer 0: project skeleton and the sandbox environment' },
    { title: 'Build', detail: 'one writer per task, layer by layer; red, green, mutation checks, section written from the real files' },
    { title: 'Integrate', detail: 'whole suite, lint, quote check, cross-task fit, offline end-to-end run on the case' },
  ],
}

const SC = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad'
const P2 = `${SC}/plan2`
const REPO = '/home/user/ai-product-analytics-lab'
const DESIGN = `${P2}/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-design.md`
const CONTRACT = `${P2}/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md`
const CASE = `${P2}/base2/analyst-iv-diagnose/docs/design/case`
const SANDBOX = `${P2}/sandbox2`
const BASELINE = `${P2}/baseline3`
const BASE = `${P2}/base2`
const HEAVY = `${P2}/base/analyst-iv/src/analyst_iv`
const RULES = `${P2}/rebase/RULES.md`
const REV8 = `${P2}/rebase/REV8.md`
const DATA = `${P2}/ground/oracle-reuse/data`
const PYB = `${P2}/baseline2/venv/bin/python`
const SLICE1_SRC = `${SANDBOX}/analyst-iv/src/analyst_iv`
const CONTRACT_MD = `${BASE}/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md`
const TOOLENV = `export PLAN_PROJECT=analyst-iv-diagnose PLAN_SANDBOX=${SANDBOX} PLAN_BASELINE=${BASELINE} PLAN_CONTRACT=${CONTRACT_MD} PLAN_WORK=${P2}/work`
const NOTES = [`${P2}/ground/state.md`, `${P2}/ground/t18-seam.md`, `${P2}/work/relay.md`, `${P2}/ground/t17-state.md`, `${P2}/ground/verify.md`, `${P2}/ground/reconcile.md`, `${P2}/ground/fixtures.md`, `${P2}/ground/lists.md`, RULES, REV8]
const DECISIONS = `${P2}/decisions.txt`
const OWNER_DECISIONS = (args && args.ownerDecisions) ? args.ownerDecisions : `read the file ${P2}/work/owner_decisions.txt (recorded assumptions Q1 to Q4, the re-base decisions, and the defaults of CONTRACT.md section 12)`
const FINAL_PATH = `${P2}/final.json`
const CONTRACT_DIR = `${P2}/contract`
const STATUS = `${P2}/status`
const SECTIONS = `${P2}/sections`
const TOOLS = `${P2}/tools`
const REDO = (args && args.redo) ? args.redo : []
const ONLY_LAYERS = (args && args.layers) ? args.layers : null

const OVERVIEW_ITEM = {
  type: 'object',
  properties: {
    id: { type: 'string' },
    title: { type: 'string' },
    layer: { type: 'integer' },
    step: { type: 'integer' },
    cut: { type: 'string' },
    depends_on: { type: 'array', items: { type: 'string' } },
    contract_refs: { type: 'array', items: { type: 'string' } },
    risk: { type: 'string' },
    source_files: { type: 'array', items: { type: 'string' } },
    test_files: { type: 'array', items: { type: 'string' } },
    modifies_existing: { type: 'array', items: { type: 'string' } },
  },
  required: ['id', 'title', 'layer', 'step', 'cut', 'depends_on', 'contract_refs', 'risk', 'source_files', 'test_files', 'modifies_existing'],
}

const SECTION = {
  type: 'object',
  properties: {
    id: { type: 'string' },
    title: { type: 'string' },
    section_file: { type: 'string', description: 'absolute path of the finished section (.md)' },
    source_files: { type: 'array', items: { type: 'string' } },
    test_files: { type: 'array', items: { type: 'string' } },
    collected_tests: { type: 'integer', description: 'items pytest collected for your test files' },
    examples_passing: { type: 'integer', description: 'how many of the contract\'s example sentences the harness passes after this task (0 if the harness does not exist yet)' },
    red_confirmed: { type: 'boolean', description: 'you saw the tests fail for the right reason before implementing' },
    green: { type: 'boolean' },
    ruff_clean: { type: 'boolean' },
    quote_check_clean: { type: 'boolean', description: 'check_sections.py reported 0 problems for your section' },
    mutations: {
      type: 'array',
      description: 'every hand-made change you tried, the same list as work/<id>/mutations.json: change, the test that caught it (or, when none did, the reason), caught',
      items: {
        type: 'object',
        properties: { change: { type: 'string' }, caught_by: { type: 'string' }, caught: { type: 'boolean' } },
        required: ['change', 'caught_by', 'caught'],
      },
    },
    cuts: { type: 'array', items: { type: 'string' }, description: 'tests or files you dropped as redundant, with why' },
    contract_changes: {
      type: 'array',
      items: {
        type: 'object',
        properties: { name: { type: 'string' }, was: { type: 'string' }, now: { type: 'string' }, why: { type: 'string' } },
        required: ['name', 'was', 'now', 'why'],
      },
    },
    deviations_from_task: { type: 'array', items: { type: 'string' } },
    notes_for_later_tasks: { type: 'array', items: { type: 'string' } },
    unverified: { type: 'array', items: { type: 'string' } },
  },
  required: ['id', 'title', 'section_file', 'source_files', 'test_files', 'collected_tests', 'examples_passing', 'red_confirmed', 'green', 'ruff_clean', 'quote_check_clean', 'mutations', 'cuts', 'contract_changes', 'deviations_from_task', 'notes_for_later_tasks', 'unverified'],
}

const LOADED = {
  type: 'object',
  properties: {
    task_count: { type: 'integer', description: 'len(tasks) computed by Python from the file, not by counting your own output' },
    layers: { type: 'array', items: { type: 'integer' } },
    overview: { type: 'array', items: OVERVIEW_ITEM, description: 'one entry per task, in the file order, copied by a Python script that prints JSON, not retyped' },
    done_ids: { type: 'array', items: { type: 'string' }, description: 'the id of every task whose result file in the status folder says it is finished (copied from the script output)' },
    check: { type: 'integer', description: 'the number the script printed under "check", copied, not computed by you' },
    error: { type: 'string', description: 'the error text the script printed, or an empty string' },
  },
  required: ['task_count', 'layers', 'overview', 'done_ids', 'check', 'error'],
}

const INTEGRATED = {
  type: 'object',
  properties: {
    suite_green: { type: 'boolean' },
    tests_passed: { type: 'integer' },
    ruff_clean: { type: 'boolean' },
    suite_seconds: { type: 'string', description: 'how long the whole suite took, with its unit, for example "3 min 12 s" (one measurement)' },
    independence_test_files: { type: 'array', items: { type: 'string' }, description: 'repository-relative paths (analyst-iv-diagnose/tests/...) of the test files that guard the independence rule: the analytics_lab needle, the nine names with referee, numpy, scipy, yaml and anthropic blocked, the network and credential guard' },
    quote_check: { type: 'string', description: 'output summary of check_sections.py --latest-per-file over every section in order' },
    independence_check: { type: 'string', description: 'check_imports.py exit code and output; the nine names with referee, numpy, scipy, yaml and anthropic blocked; the analytics_lab needle; no assignment to an analyst_iv attribute: commands and results' },
    examples: { type: 'string', description: 'how many of the 165 example sentences pass, of the 9 battery rows and 487 forms' },
    end_to_end: { type: 'string', description: 'the offline end-to-end command on the generated case and the real output summary; the assertions of design section 12 that hold' },
    fixes: { type: 'array', items: { type: 'string' }, description: 'each cross-task fix: what was wrong, what you changed, which sections you regenerated' },
    unresolved: { type: 'array', items: { type: 'string' } },
    totals: { type: 'string', description: 'files, lines of source and tests, test count' },
  },
  required: ['suite_green', 'tests_passed', 'ruff_clean', 'suite_seconds', 'independence_test_files', 'quote_check', 'independence_check', 'examples', 'end_to_end', 'fixes', 'unresolved', 'totals'],
}

const isManual = (t) => /^live run/i.test(t.title)
// the same arithmetic as the Python snippet below: a checksum of the part of the overview that decides the order of work
const digest = (ts) => {
  const text = ts.map(t => `${t.id}:${t.layer}:${t.step}:${t.depends_on.join(',')}`).join('|')
  let h = 0
  for (const ch of text) h = (h * 31 + ch.codePointAt(0)) % 2147483647
  return h
}

phase('Load')
const loaded = await agent(`Run this Python snippet and return what it prints, as the structured result (copy its printed JSON; do not retype, reorder or shorten anything).

python3 - <<'PY'
import json, glob, os

def digest(tasks):
    text = "|".join(f"{t['id']}:{t['layer']}:{t['step']}:{','.join(t['depends_on'])}" for t in tasks)
    h = 0
    for ch in text:
        h = (h * 31 + ord(ch)) % 2147483647
    return h

try:
    d = json.load(open("${FINAL_PATH}"))
    keys = ["id", "title", "layer", "step", "cut", "depends_on", "contract_refs", "risk", "source_files", "test_files", "modifies_existing"]
    redo = set(${JSON.stringify(REDO)})
    done = []
    for p in sorted(glob.glob("${STATUS}/*.result.json")):
        r = json.load(open(p))
        if r.get("id") in redo:
            os.replace(p, p + ".old")
            journal = p[: -len(".result.json")] + ".log"
            if os.path.exists(journal):
                os.replace(journal, journal + ".old")
            continue
        if r.get("green") and r.get("ruff_clean") and os.path.exists(r.get("section_file", "")):
            done.append(r["id"])
    out = {
        "task_count": len(d["tasks"]),
        "layers": sorted({t["layer"] for t in d["tasks"]}),
        "overview": [{k: t[k] for k in keys} for t in d["tasks"]],
        "done_ids": done,
        "check": digest(d["tasks"]),
        "error": "",
    }
except Exception as e:
    out = {"task_count": -1, "layers": [], "overview": [], "done_ids": [], "check": 0, "error": repr(e)}
print(json.dumps(out))
PY

If the snippet itself cannot run, return task_count = -1, layers = [], overview = [], done_ids = [], check = 0 and the error text.`,
  { label: 'load-final', phase: 'Load', schema: LOADED })
if (!loaded || loaded.task_count < 1) throw new Error(`final.json did not load${loaded && loaded.error ? ': ' + loaded.error : ''}`)
if (loaded.overview.length !== loaded.task_count) throw new Error(`overview has ${loaded.overview.length} entries, file has ${loaded.task_count} tasks`)
const tasks = loaded.overview
if (digest(tasks) !== loaded.check) throw new Error('the overview the loader returned does not match final.json (checksum differs): run the workflow again')
const layerNumbers = Array.from(new Set(tasks.map(t => t.layer))).sort((a, b) => a - b)
if (layerNumbers.join(',') !== loaded.layers.slice().sort((a, b) => a - b).join(',')) throw new Error('layer list does not match the overview')
const byId = new Map(tasks.map(t => [t.id, t]))
if (byId.size !== tasks.length) throw new Error('duplicate task ids in final.json')
for (const t of tasks) {
  for (const d of t.depends_on) {
    const u = byId.get(d)
    if (!u) throw new Error(`${t.id} depends on unknown task ${d}`)
    if (u.layer >= t.layer) throw new Error(`${t.id} (layer ${t.layer}) depends on ${d} (layer ${u.layer}): a dependency must be in a lower layer`)
  }
}
const manualTasks = tasks.filter(isManual)
if (manualTasks.length !== 1) throw new Error(`the plan needs exactly one task whose title begins with "Live run", found ${manualTasks.length}`)
if (tasks.some(t => t.depends_on.includes(manualTasks[0].id))) throw new Error(`a task depends on the manual task ${manualTasks[0].id}`)
const doneIds = new Set(loaded.done_ids)
log(`${tasks.length} tasks in layers ${layerNumbers.join(', ')}; manual task ${manualTasks[0].id}; already built: ${Array.from(doneIds).join(', ') || 'none'}`)

const overview = JSON.stringify(tasks.map(x => ({ id: x.id, title: x.title, layer: x.layer, step: x.step, depends_on: x.depends_on, source_files: x.source_files, test_files: x.test_files, modifies_existing: x.modifies_existing })))

const FINAL_HELP = `${FINAL_PATH} is the agreed plan structure (JSON written by the design stage). Read parts of it with Python, for example: python3 -c "import json; d=json.load(open('${FINAL_PATH}')); print(json.dumps(d['header'], indent=1))" . Its keys: header (goal, architecture, tech_stack, run_from), tasks (one entry per task, with writer_notes, behaviours_guarded, assertions, copies, demo, risk_note), decisions, spec_refinements, user_decisions, contract_dir, contract_checks, outline_scores, coverage_table.`

const writerPrompt = (t, attempt = 1, alone = false) => `You are the section writer for task ${t.id} ("${t.title}", build step ${t.step}) of the implementation plan for Analyst's IV slice 2 (analyst-iv-diagnose). You do two things: (1) build the task test-first in the shared scratch sandbox, running every command for real; (2) write the plan section from what you actually ran, so that someone else can repeat it exactly.

## Restart safety (read first)
The machine restarts without warning; a restart kills you and loses what you hold in mind, but not files. Keep state in files: ${STATUS}/${t.id}.log is your journal (append one line when you finish each of: tests written, red run saved, code written, green, mutations, section expanded). FIRST ACTION: read ${STATUS}/${t.id}.result.json; if it exists and its "green" and "ruff_clean" are true and its section file exists, verify quickly (the section checks clean with check_sections.py; your tests pass) and return that result unchanged. If only the journal exists, continue from the last step it records after checking the files in the sandbox (never redo what is done and verified; never leave a half-edited file). LAST ACTION: write your structured result as JSON to ${STATUS}/${t.id}.result.json.

${attempt > 1 ? `ATTEMPT ${attempt}: an earlier attempt of this task ended without a green result (it was cut off, or it reported a failure). The journal and the files show where it stopped: check them and continue; start a file over only when it is unusable.
` : ''}
## Context
- Binding decisions: ${DECISIONS}. Specification: the design ${DESIGN} and the contract ${CONTRACT} (read the contract sections of your task: ${t.contract_refs.join(', ')}, and the design's sections 3, 9 to 13 and 15); the case generator: ${CASE}. Ground notes (readers ran the real code; trust them over your memory): ${NOTES.join(', ')} (list sections with grep -n '^## ' and read the ones your task needs). ${P2}/ground/t18-seam.md is a table of 156 rows, one per name that T18 to T38 need from a module that exists: every row with verdict differs or missing says what the built tree has and what you do; read the rows of your task before you write a line, and where a writer note of final.json, a stub or an old heavy file disagrees with the built tree, the built tree wins (CONTRACT.md 14). ${P2}/ground/verify.md is the independent recount of the rebuilt exports against the contract text. ${P2}/work/relay.md holds what the writers of the finished tasks T18 onward say that later tasks must know (harness use, rows that wait for an entry, fixtures that cannot be built yet): read every block that names your task, your module or a file you touch. ${RULES} is BINDING (read its sections 0, (a), (c), (e) and (f) whole before you write anything; section (e) has a row for your task if it differs from the old list) and ${REV8} amends the design and contract. The form of a section: the re-based sections ${SECTIONS}/T04.md (new files, one test table, mutation paragraph) and ${SECTIONS}/T08.md (a file derived from slice 1's plan tree, with its origin header), and the rules for derived files in ${RULES} (c).
- ${FINAL_HELP} Read header, decisions and spec_refinements before you start; they bind you.
- Owner's answers to open questions: ${OWNER_DECISIONS}
- Interface contract (stubs, checked): ${CONTRACT_DIR}/src/analyst_iv_diagnose/*.py and ${CONTRACT_DIR}/CONTRACT.md, whose last section 14 amends everything above it for the re-base onto main's slice 1 (read it first). For a module that T00 to T17 already built, the BUILT file in the sandbox wins over its stub. Implement to the contract. Before you write a line read CONTRACT.md section 0 (which source wins, and the rules for every committed text), sections 10.2 and 10.3 (imports of the stubs that a creator cannot write because the imported module is created by a later task: your task entry says which concern you), section 11.2 (where a stub differs from the writers' notes: the stub wins), section 14 (the re-base amendments: they win) and the sections your task's contract_refs name. If you must change a public name, signature, field, message or file format, do it and record it under contract_changes with the reason (and update the stub file and CONTRACT.md); never diverge silently.
- All tasks, for orientation: ${overview}
- YOUR TASK: the entry with id "${t.id}" in tasks of final.json (read it in full: behaviours_guarded, assertions, copies and writer_notes are instructions to you). Its summary: ${JSON.stringify(t)}

## Sandbox (scratch; never touch ${REPO} or ${BASE})
${SANDBOX}/ mirrors the repository as the plan leaves it after T17: analyst-iv-diagnose/ (the project; T00 to T17 are built and replay-checked; you add your task's files) next to analyst-iv/ (main's slice 1: READ ONLY, installed in editable mode in the project's venv; never edit it). The heavy tree ${HEAVY} is slice 1's plan tree, READ ONLY: the origin of every file your task derives (RULES (c)); never import it, never edit it. The project venv is ${SANDBOX}/analyst-iv-diagnose/.venv (Python 3.12; ruff 0.17.8 and pytest 8.4.2, the versions of the gate). Run tools as: export PYTEST_ADDOPTS='-p no:cacheprovider' RUFF_NO_CACHE=true; cd ${SANDBOX}/analyst-iv-diagnose && .venv/bin/python -m pytest tests/test_x.py -q   (the environment does not persist between your shell commands, so repeat the export). Call ruff as .venv/bin/python -m ruff. Every plan tool of ${TOOLS} needs: ${TOOLENV}  (repeat it in each shell command that runs one). Besides the two projects, the sandbox root holds the repository files that tasks edit by patch: .github/workflows/ci.yml (patched by T00 already) and README.md (patched by T37 only); their pristine versions are in ${BASELINE} (never edit those).
${alone ? `You are the only writer in this sandbox. Create or edit only the files your task owns (source_files, test_files, copies and the modifies_existing list); never reformat other files, never run git in the sandbox. Before you hand in, run the whole suite once (cd ${SANDBOX}/analyst-iv-diagnose && .venv/bin/python -m pytest -q, after the export above) and ruff over the project (.venv/bin/python -m ruff check src tests): a test of an earlier task that your change breaks is yours to repair (edit it, re-quote it whole in your section, list it in modifies_existing and say so in your deviations), because the gate that follows runs everything and a layer with a failing test is not finished.` : `Another writer works in this sandbox at the same time on other files. Therefore: create or edit only the files your task owns (source_files, test_files, copies and the modifies_existing list); run ruff only on your own files (ruff check <your files>); never run the whole suite, never reformat other files, never run git in the sandbox. Run your own tests and, once before you hand in, every test file of an earlier task that imports a module you changed or reads a rule file you changed (find them with grep -l on the module's name in tests/), and repair what your change breaks as above. The integration step runs everything later.`}
${t.layer === 0 ? `
## Layer 0
T00 is built and replay-checked on main's slice 1; this run must not rebuild it.
` : ''}
${isManual(t) ? `
## You are the MANUAL task
Nothing here can be run end to end: it needs an API key and a spend limit that only the owner holds. There is no model for it on main: follow the form of RULES (e) row T38 and the old task text: the heading is "## Manual task ${t.id} - ${t.title}" (a hyphen; the title exactly as the task list writes it), because the replay tool runs only the sections headed "## Task" and skips every other one; the section has no FILE, COPY or PATCH block (the runner types the edits and the commit by hand; say exactly what text goes where), no red run and no Step 5 paragraph of changes. Write: Why; Files (created by the run, edited by hand); Depends on; Before you start (who runs it, what the owner decides, the machine, the key and the spend limit, time unknown); Not replayed (one paragraph); then numbered steps: what needs no key (run it here for real and quote it with RUN markers, they are not replayed either), the key, the runs with the expected shape of each result (never invented numbers: say what to look at and what stops the run), the stop rule, what to record in the README, the commit; and Limits. Everything that needs the key is written and not run: say so, and list it under unverified. Use the stop value, the ceiling on requests and tokens and the word-class review of design section 12 step 8, and the live-run unknowns of design section 13. Skip steps 1 to 3 of the method below (there are no tests to write); keep step 5 (expand the template with embed.py, which needs no FILE marker here; check it with check_sections.py) and fill the structured result honestly (red_confirmed false, collected_tests 0, mutations []; green and ruff_clean are true when everything you could run here passed, which is what the loader checks).
` : ''}
## Method (strict test-first)
1. Write the test file(s). Keep to the behaviours listed in your task. One parametrized test beats copies; a test must guard a boundary, a reference value, a security property or an output format, and nothing else. A test file derived from slice 1's plan tree is produced as RULES (c) 7 says (heavy file, then the old section's diff if the task had one, then repoint.py, then adapt what RULES (e) lists), is quoted WHOLE by FILE, and carries no header (a test file of a derived module has none; its section says how many rows stay, adapt and go); keep only the cases that guard behaviour and say what you dropped. Data a test needs (the contract's example sentences, the ledger of the case, the word lists, the fixture recipes) comes from the exports rebuilt from the contract text under ${DATA}/ (examples.json, each_form_lists.json, battery.json, known_passes.json, words.py, fixtures.json, case_ledger.json, case_files.md5; notes ${P2}/ground/reconcile.md, lists.md, fixtures.md): read the notes first; copy what the task needs into the PROJECT (tests/data/..., a normal file, quoted by FILE, with ids and cites exactly as the export has them); never reference a scratch path from code, tests or the plan. Where the export and the contract text disagree, the contract wins: say so in your result. Run the tests and save the failing output: .venv/bin/python -m pytest <files> -q 2>&1 | tee ${SECTIONS}/${t.id}.red.txt . It must fail for the right reason (a missing module or a wrong result), not a typo.
2. Write the minimal implementation (for a derived file: ${HEAVY}/<file>, then python ${P2}/tools/repoint.py --siblings, the adaptations RULES (e) names for your task, then the origin header of RULES (c) 2 as the first lines of the file). Run until green. Then ruff check on your files (line length 100; rules E, F, I, B, UP) and, for the imports and derived files: python ${P2}/tools/check_imports.py . ${SLICE1_SRC} from the project folder (exit 0) and, for each derived src file, python ${P2}/tools/check_headers.py ${HEAVY}/<heavy name> src/analyst_iv_diagnose/<name> (0 problems; the gate list is ${P2}/tools/gate.sh: tell the lead the pair if it is not there). Import from analyst_iv ONLY the nine names of RULES (a1).
3. Mutation check: for each rule or boundary your tests claim to guard, change the code so the behaviour is wrong (flip a comparison, drop a check, change a constant), rerun, and confirm a test fails; restore the code and confirm green again. Record each mutation and the test that caught it. A mutation nothing catches means a missing test or a useless line: fix it. Write the list of every change you tried as JSON to ${P2}/work/${t.id}/mutations.json (create the folder): a list of objects {change, caught_by, caught}, where change says in one sentence what you changed and where, caught is true and caught_by is the id of the first test that failed; for a change that no test refuses and that you could not or should not fix (an equivalent change, a line only a later task reaches) caught is false and caught_by gives the reason in one sentence. The same list is the mutations of your result, and the Step 5 of your section is made from the file, so the number that the plan states is never typed.
4. Re-read your tests for duplicates; cut any that another test already covers, and say what you cut and why.
5. Write the section as a TEMPLATE at ${SECTIONS}/${t.id}.tpl.md and expand it: ${TOOLENV}; python3 ${TOOLS}/embed.py ${SECTIONS}/${t.id}.tpl.md > ${SECTIONS}/${t.id}.md . Never retype code or command output into the section: the markers insert it from the real files and real runs, so the plan quotes exactly what was tested. Then run ${TOOLENV}; python3 ${TOOLS}/check_sections.py --latest-per-file ${SECTIONS}/${t.id}.md and fix any problem (the checker compares every FILE block with the sandbox, so a file changed after the expansion is a difference).

## Section template (plain Markdown; each marker stands alone on its line)
@@FILE <path relative to the sandbox root, e.g. analyst-iv-diagnose/src/analyst_iv_diagnose/rank.py>@@   quotes the file as a fenced block (an empty file is quoted empty)
There is NO @@COPY marker any more: a file derived from slice 1's plan tree is quoted whole with @@FILE, its first lines being the origin header of RULES (c) (\`# Origin: ...\`, then \`# Kept whole.\` or \`# Kept as written there: ...\`, \`# Adapted here: ...\`, \`# Left out here: ...\`, \`# New here: ...\`), and the section never contains the text "<!-- copy:".
@@CMD <command> [expect-fail]@@        shows a command as a bash block WITHOUT running it; with expect-fail the block starts with the line "# expect: fail" (the command must exit non-zero when typed)
@@RUN <command> [expect-fail]@@        runs the command now, from analyst-iv-diagnose/ with the venv first on PATH, and quotes "$ command" plus its real output (add " expect-fail" when a non-zero exit is expected; the quote then ends with "(exit code N)")
@@INCLUDE <absolute path> [lines=A-B]@@  quotes a saved text file (use it for the red output; trim with lines=A-B to the decisive lines when it is long)
@@MUTATIONS@@                           (Step 5 only, no argument) the paragraph that states the number of your hand-made changes and how many a test refused, made from ${P2}/work/${t.id}/mutations.json
@@PATCH <path relative to the sandbox root>@@  quotes the unified diff between the pristine repository file in ${BASELINE} and your edited copy in the sandbox root, for files that already exist outside the new project (the CI workflow and the root README). Say in a sentence that the diff is applied with git apply
The heading carries the title of the task list exactly as written there, character for character: ${JSON.stringify(t.title)}. The assembler stops on any other title, and your structured result's title field is the same string.
Use exactly this structure:

## Task ${t.id} — ${t.title}
**Why.** One or two sentences: the behaviour this task adds and the rule it serves (${t.contract_refs.join(', ')}).
**Files.** Create and Modify lists with repository-relative paths (analyst-iv-diagnose/...); a derived file is listed under Create with the words "derived from slice 1's plan tree".
**Depends on.** ${t.depends_on.join(', ') || 'nothing'}.
### Step 1 — write the failing tests
A table "Test | Guards | Missed without it". Then a FILE marker for each test file.
### Step 2 — run them and watch them fail
A CMD marker with expect-fail (the pytest command on your test files), then an INCLUDE marker for ${SECTIONS}/${t.id}.red.txt, and one sentence on why this failure is the right one.
### Step 3 — write the implementation
Two or three sentences on the design (what a reader needs that the code does not say), then a FILE marker for each source file (and PATCH markers for edits to existing repository files).
### Step 4 — run the tests and lint and watch them pass
RUN markers for pytest on your own test files and ruff check on your own files; and, where the task makes example sentences of the contract pass, the RUN of the harness for them. Then one CMD marker (shown, not run, never quoted) with exactly: python -m pytest -q && ruff check src tests . The replay runs it at this point of the plan and requires exit status 0, which shows that the task broke no earlier task; you do not run it yourself (the sandbox holds another writer's unfinished files; the integrator runs the whole suite on the finished tree).
### Step 5, evidence (a record, not a step)
One line holding only the marker @@MUTATIONS@@ (the tool turns it into the paragraph that states the number of your hand-made changes and how many a test refused, from your mutations.json); then one or two sentences naming the kinds of change you tried (which rules, boundaries and lists), so that a reviewer sees what was and was not tried; if you cut a test or a file as redundant, say what and why in one more sentence (the evidence of a cut). No table and no list of the changes.
### Step 6 — commit
A bash code fence of exactly this shape, a subshell, so that the next command is still typed from analyst-iv-diagnose/ (the four inner lines are indented by two spaces):
    (
      cd "$(git rev-parse --show-toplevel)" &&
      git add <every file the task created or changed, repository-relative paths analyst-iv-diagnose/..., all on this one line> &&
      git commit -m "<type>(analyst-iv-diagnose): <summary>"
    )
with the commit message in the repository's style (see the conventions note) and no attribution trailers. The document lint refuses any other shape.
**Limits.** What this task deliberately does not do; known gaps; what is unverified.

Commands in the plan are typed from analyst-iv-diagnose/ with the project venv active unless the block says otherwise (a cd line).

## How the finished plan is checked (design every command and block for it)
A tool replays the finished plan mechanically, with no person or model in the loop. In a fresh copy of the base repository it writes every FILE block, applies every PATCH with git apply, and runs every bash block and every "$ " block in document order from analyst-iv-diagnose/ (the project venv is first on PATH once it exists), comparing exit statuses and recorded output; then git status must be clean and the files must equal the sandbox's. Therefore:
- Anything the reader must do is a FILE, PATCH, bash or "$ " block. A step described only in prose does not happen in the replay.
- Quoted output must be what the same command prints at that point of the plan: name explicit test files or test ids of your own task in pytest commands; never RUN or quote the whole suite or ruff over the whole tree in your section (its output changes with every task; the only whole-tree command is the unquoted CMD of Step 4); never depend on files that tasks after yours create.
- The failing run of Step 2 really fails at that point: the replay has written your test files and none of your implementation.
- Every file your task creates (an empty __init__.py included) has a FILE block; every existing repository file you edit has a PATCH block, and one path is patched by one task only; a file that earlier tasks created and you edit is quoted again whole by FILE (the last quote wins); the commit's git add lists exactly those files.
- No placeholders anywhere (TBD, TODO, "similar to Task N", "add error handling", "..." standing for code), and no scratch, sandbox or absolute paths in prose, code blocks or commands. Paths are repository-relative.
- Do not put PYTEST_ADDOPTS or RUFF_NO_CACHE in the plan; the tools set them.
- Every file you create ends with exactly one newline (an empty file is allowed): the checks refuse a file that ends with none or with a blank line, because the plan can only write one newline back.
- Never print a label of decisions.txt (A1 to G7) in a section, a file or a command; the contract's own ids (D1 to D19, A1, F1 to F6) are the contract's and may be printed as such.

## Hard rules
- Everything you report must have been run. If something cannot be run here (for example a real model call: there is no API key), do not fake it: list it under unverified and make the section say so.
- Model answers in tests are recorded replays or in-test fakes, never network calls. No test may need network access or an API key.
- Data rules: all example data synthetic; nothing taken from analytics-lab; nothing imported from referee, numpy, scipy or yaml; the only imports from analyst_iv are the nine names of RULES (a1); the case's input files are written by the case generator (tests/case/ in the project) into a temporary folder, never committed.
- Nothing you create in the project (src, tests, README, examples) cites a section number of the design, the contract or the plan (no "contract 8.4" in a comment, a docstring or a message); rule ids such as D7 as data are fine. The plan's own prose may cite them.
- Write nowhere except ${P2}/ (status, sections, work) and ${SANDBOX}/analyst-iv-diagnose/. Work files go under ${P2}/work/${t.id}/. A task that needs a change in a module that an earlier task built (T00 to T17 or a lower layer) edits it through a PATCH-free whole-file re-quote as the existing sections do (the last quote of a file wins) and says so under deviations_from_task; a change to the reference tree or to the rules is not yours: report it.

Return the structured result.`

const sections = [] // results of the writers that ran in this run; earlier results are in the status folder
const skipped = [] // tasks not started because a dependency has no section
const retried = [] // tasks that needed a second attempt

const runLayer = async (layer, label) => {
  const open = tasks.filter(t => t.layer === layer && !doneIds.has(t.id))
  const blocked = open.filter(t => t.depends_on.some(d => !doneIds.has(d)))
  blocked.forEach(t => {
    log(`SKIPPED ${t.id}: it depends on ${t.depends_on.filter(d => !doneIds.has(d)).join(', ')}, which has no section`)
    skipped.push(t.id)
  })
  let group = open.filter(t => !blocked.includes(t))
  if (!group.length) { log(`layer ${layer}: nothing to build`); return }
  for (let attempt = 1; attempt <= 2 && group.length; attempt++) {
    log(`layer ${layer}, attempt ${attempt}: ${group.map(t => t.id).join(', ')}`)
    const results = await parallel(group.map(t => () => agent(writerPrompt(t, attempt, group.length === 1), { label: attempt === 1 ? `build:${t.id}` : `build:${t.id}:retry`, phase: label, schema: SECTION })))
    const again = []
    results.forEach((r, i) => {
      const t = group[i]
      if (!r) { log(`WRITER FAILED (attempt ${attempt}): ${t.id} returned nothing`); again.push(t); return }
      if (r.id !== t.id) log(`NOTE: the writer of ${t.id} returned the id ${r.id}`)
      if (!r.green || !r.ruff_clean) { log(`WRITER NOT GREEN (attempt ${attempt}): ${t.id}: green ${r.green}, ruff_clean ${r.ruff_clean}`); again.push(t); return }
      if (!r.quote_check_clean) log(`NOTE: ${t.id} reports quote-check problems; the integrator checks every section again`)
      if (attempt > 1) retried.push(t.id)
      sections.push(r)
      doneIds.add(t.id)
    })
    group = again
  }
}

phase('Scaffold')
const first = layerNumbers[0]
if (!ONLY_LAYERS || ONLY_LAYERS.includes(first)) {
  await runLayer(first, 'Scaffold')
  if (tasks.filter(t => t.layer === first).some(t => !doneIds.has(t.id))) throw new Error('a scaffold task failed; later layers cannot run')
}

phase('Build')
for (const layer of layerNumbers.slice(1)) {
  if (ONLY_LAYERS && !ONLY_LAYERS.includes(layer)) continue
  await runLayer(layer, 'Build')
}

const failedIds = tasks.map(t => t.id).filter(id => !doneIds.has(id))
if (failedIds.length) log(`NO SECTION FOR: ${failedIds.join(', ')}`)
if (ONLY_LAYERS || failedIds.length) {
  return { stopped_before_integration: true, only_layers: ONLY_LAYERS, failedIds, skipped, retried, done_before_this_run: loaded.done_ids, built: sections.map(s => ({ id: s.id, tests: s.collected_tests, examples: s.examples_passing, green: s.green, ruff_clean: s.ruff_clean, quote_check_clean: s.quote_check_clean, mutations_uncaught: s.mutations.filter(m => !m.caught).length, contract_changes: s.contract_changes.length, unverified: s.unverified.length })) }
}
const orderedIds = tasks.slice().sort((a, b) => a.layer - b.layer || a.id.localeCompare(b.id)).map(t => t.id)
const sectionFiles = orderedIds.filter(id => doneIds.has(id)).map(id => `${SECTIONS}/${id}.md`)
const REPORTS = `the writers' reports are the files ${STATUS}/<id>.result.json, one per task (ids in task order: ${orderedIds.join(', ')}); read them with Python (keys: collected_tests, examples_passing, mutations, cuts, contract_changes, deviations_from_task, notes_for_later_tasks, unverified)`

phase('Integrate')
const integrated = await agent(`You are the integrator. Task sections were built by different writers in ${SANDBOX} (the sections are listed below, in task order, as files under ${SECTIONS}/; their writers' reports follow). Prove the pieces fit.

1. Run the gate of RULES (f): ${TOOLENV}; bash ${TOOLS}/gate.sh ${SANDBOX}/analyst-iv-diagnose ${SECTIONS} (pytest, ruff, check_imports, check_headers for each derived pair, no copy marker); and the whole suite as CI will: cd ${SANDBOX}/analyst-iv-diagnose && .venv/bin/python -m pytest -q -p no:cacheprovider ; .venv/bin/python -m ruff check src tests .
2. Fix failures at the cause: edit the sandbox files AND regenerate the affected sections (edit the section's .tpl.md if needed, rerun ${TOOLENV}; python3 ${TOOLS}/embed.py <tpl> > <section>, rerun python3 ${TOOLS}/check_sections.py <section>). Record each fix. A writer's code that contradicts the contract or another writer's code is fixed in the way that keeps the contract; if the contract itself must change, change the contract file too and say so.
3. Run ${TOOLENV}; python3 ${TOOLS}/check_sections.py --latest-per-file ${sectionFiles.join(' ')} and fix anything it reports.
4. Independence and imports, as the design says they are enforced in tests: the nine names of RULES (a1) import from analyst_iv with referee, numpy, scipy, yaml and anthropic set to None in sys.modules (the package analyst_iv.proposers does load without the SDK); nothing in src, tests, README or examples names analytics_lab; nothing imports referee, numpy, scipy or yaml; no code assigns to an attribute of an analyst_iv module. Grep to prove it, and say what the in-suite tests do. Also grep src, tests, README and examples for a cited section number of the design, the contract or the plan (patterns such as 'contract [0-9]', 'design [0-9]', 'section [0-9]', 'plan T[0-9]') and fix each hit in the file and in the sections that quote it; step 3 also reports every quoted file that does not end with exactly one newline.
5. The contract's examples: the harness must pass all 165 example sentences (the split by steps is the one in final.json; design section 12 says 66, 29, 5 and 65 for steps 4 to 7, and a recorded correction may differ), the 9 battery rows and the 487 forms; say how many pass and why any does not.
6. The offline end-to-end path from the command line exactly as the plan's tasks document it, with a hand-written replay of the model's answers, on the case that the generator writes into a temporary folder; capture the real output (trim long output) and check the "Assertions on the case" of design section 12 one by one: which hold, which do not.
7. Cross-task coherence: contract changes the writers reported (below) must be consistent with each other and with the code; any two sections that state the same fact (a command, a count, a name, a path) must agree. Fix mismatches.
8. Totals: number of files, lines of source and of tests, test count (compare with design section 13: 10,100 to 11,200 source lines, 2,750 to 3,350 collected tests).

${FINAL_HELP}
Writers' reports: ${REPORTS}. Contract changes they reported must be checked in step 7; what they list as unverified goes to the assembler through the same files.
Tasks with no section (writer failed): ${JSON.stringify(failedIds)}
Write nowhere except ${P2}/ and ${SANDBOX}/analyst-iv-diagnose/. Never touch ${REPO}. Last of all, write your structured result as JSON to ${P2}/integration.json (the assembler reads it there).`,
  { label: 'integrate', phase: 'Integrate', schema: INTEGRATED })

return { loaded: { task_count: loaded.task_count, layers: layerNumbers, done_before_this_run: loaded.done_ids }, built_in_this_run: sections.map(s => ({ id: s.id, title: s.title, tests: s.collected_tests, examples: s.examples_passing, green: s.green, ruff_clean: s.ruff_clean, quote_check_clean: s.quote_check_clean, red_confirmed: s.red_confirmed, mutations_total: s.mutations.length, mutations_uncaught: s.mutations.filter(m => !m.caught).length, cuts: s.cuts.length, contract_changes: s.contract_changes.length, deviations: s.deviations_from_task.length, unverified: s.unverified.length })), failedIds, skipped, retried, integrated }
