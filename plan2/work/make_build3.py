"""Derive wf-build3.js (the T18-T38 build on main's light slice 1) from wf-build.js, one anchored edit at a time."""
import sys

src = open("wf-build.js").read()
n_edits = 0

def sub(old, new, count=1):
    global src, n_edits
    c = src.count(old)
    if c != count:
        sys.exit(f"anchor found {c} times, expected {count}: {old[:90]!r}")
    src = src.replace(old, new)
    n_edits += 1

# ---------------------------------------------------------------- meta and constants
sub("name: 'analyst-iv-diagnose-build',", "name: 'analyst-iv-diagnose-build3',")
sub("description: \"Build every task of the slice 2 plan test-first in a scratch sandbox, write each plan section from the tested code, and integrate the pieces\",",
    "description: \"Build the tasks T18 to T38 of the slice 2 plan test-first on main's light slice 1 (T00 to T17 are re-based and done), one layer per run, write each plan section from the tested code\",")
sub("const SLICE1_PLAN = `${REPO}/analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md`\n", "")
sub("const SANDBOX = `${P2}/sandbox`\nconst BASELINE = `${P2}/baseline`\nconst BASE = `${P2}/base`\n",
    "const SANDBOX = `${P2}/sandbox2`\nconst BASELINE = `${P2}/baseline3`\nconst BASE = `${P2}/base2`\nconst HEAVY = `${P2}/base/analyst-iv/src/analyst_iv`\nconst RULES = `${P2}/rebase/RULES.md`\nconst REV8 = `${P2}/rebase/REV8.md`\nconst DATA = `${P2}/ground/oracle-reuse/data`\nconst PYB = `${P2}/baseline2/venv/bin/python`\nconst SLICE1_SRC = `${SANDBOX}/analyst-iv/src/analyst_iv`\nconst CONTRACT_MD = `${BASE}/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md`\nconst TOOLENV = `export PLAN_PROJECT=analyst-iv-diagnose PLAN_SANDBOX=${SANDBOX} PLAN_BASELINE=${BASELINE} PLAN_CONTRACT=${CONTRACT_MD} PLAN_WORK=${P2}/work`\n")
sub("const PLAN_PATH = `${REPO}/analyst-iv-diagnose/docs/plans/2026-12-03-analyst-iv-diagnose-plan.md`\n", "")
sub("const NOTES = ['crosscheck', 'slice1-tree', 'contract-modules', 'oracle-reuse', 'conventions'].map(t => `${P2}/ground/${t}.md`)",
    "const NOTES = [`${P2}/ground/state.md`, `${P2}/ground/t17-state.md`, `${P2}/ground/reconcile.md`, `${P2}/ground/fixtures.md`, `${P2}/ground/lists.md`, RULES, REV8]")

# the contract the writers read is the revision 8 in the base, not the checkout's revision 7
sub("const DESIGN = `${REPO}/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-design.md`\nconst CONTRACT = `${REPO}/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md`\nconst CASE = `${REPO}/analyst-iv-diagnose/docs/design/case`",
    "const DESIGN = `${P2}/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-design.md`\nconst CONTRACT = `${P2}/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md`\nconst CASE = `${P2}/base2/analyst-iv-diagnose/docs/design/case`")

# ---------------------------------------------------------------- the writer prompt
sub("The form of the plan: slice 1's plan ${SLICE1_PLAN} (read its Task T05 section to see a section; the conventions note says what carries over).",
    "The form of a section: the re-based sections ${SECTIONS}/T04.md (new files, one test table, mutation paragraph) and ${SECTIONS}/T08.md (a file derived from slice 1's plan tree, with its origin header), and the rules for derived files in ${RULES} (c).")
sub("Ground notes (readers ran the real code; trust them over your memory): ${NOTES.join(', ')} (list sections with grep -n '^## ' and read the ones your task needs; the cross-check lists constraints and corrections to the design).",
    "Ground notes (readers ran the real code; trust them over your memory): ${NOTES.join(', ')} (list sections with grep -n '^## ' and read the ones your task needs). ${RULES} is BINDING (read its sections 0, (a), (c), (e) and (f) whole before you write anything; section (e) has a row for your task if it differs from the old list) and ${REV8} amends the design and contract.")
sub("Interface contract (stubs, checked): ${CONTRACT_DIR}/src/analyst_iv_diagnose/*.py and ${CONTRACT_DIR}/CONTRACT.md. Implement to it.",
    "Interface contract (stubs, checked): ${CONTRACT_DIR}/src/analyst_iv_diagnose/*.py and ${CONTRACT_DIR}/CONTRACT.md, whose last section 14 amends everything above it for the re-base onto main's slice 1 (read it first). For a module that T00 to T17 already built, the BUILT file in the sandbox wins over its stub. Implement to the contract.")
sub("(which source wins, and the rules for every committed text), sections 10.2 and 10.3 (the sixteen imports of the stubs that a creator cannot write because the imported module is created by a later task, and what a creator writes: your task entry says which concern you), section 11.2 (where a stub differs from the writers' notes: the stub wins) and the sections your task's contract_refs name.",
    "(which source wins, and the rules for every committed text), sections 10.2 and 10.3 (imports of the stubs that a creator cannot write because the imported module is created by a later task: your task entry says which concern you), section 11.2 (where a stub differs from the writers' notes: the stub wins), section 14 (the re-base amendments: they win) and the sections your task's contract_refs name.")

# sandbox description
old_sb_start = "${SANDBOX}/ mirrors the repository: analyst-iv-diagnose/ (the project, built task by task) next to analyst-iv/ (slice 1 as its plan builds it: READ ONLY for you, it is the source of every copy and is installed in editable mode in the project's venv; never edit it). The project venv is ${SANDBOX}/analyst-iv-diagnose/.venv (Python 3.12), created by the layer-0 task."
assert src.count(old_sb_start) == 1
sub(old_sb_start,
    "${SANDBOX}/ mirrors the repository as the plan leaves it after T17: analyst-iv-diagnose/ (the project; T00 to T17 are built and replay-checked; you add your task's files) next to analyst-iv/ (main's slice 1: READ ONLY, installed in editable mode in the project's venv; never edit it). The heavy tree ${HEAVY} is slice 1's plan tree, READ ONLY: the origin of every file your task derives (RULES (c)); never import it, never edit it. The project venv is ${SANDBOX}/analyst-iv-diagnose/.venv (Python 3.12; ruff 0.17.8 and pytest 8.4.2, the versions of the gate).")
sub("Run tools as: export PYTEST_ADDOPTS='-p no:cacheprovider' RUFF_NO_CACHE=true; cd ${SANDBOX}/analyst-iv-diagnose && .venv/bin/python -m pytest tests/test_x.py -q   (the environment does not persist between your shell commands, so repeat the export).",
    "Run tools as: export PYTEST_ADDOPTS='-p no:cacheprovider' RUFF_NO_CACHE=true; cd ${SANDBOX}/analyst-iv-diagnose && .venv/bin/python -m pytest tests/test_x.py -q   (the environment does not persist between your shell commands, so repeat the export). Call ruff as .venv/bin/python -m ruff. Every plan tool of ${TOOLS} needs: ${TOOLENV}  (repeat it in each shell command that runs one).")
sub("Besides the two projects, the sandbox root holds copies of the repository files that tasks edit by patch: .github/workflows/ci.yml and README.md (the project's own .gitignore is a new file of the project, quoted by FILE); their pristine versions are in ${BASELINE} (never edit those).",
    "Besides the two projects, the sandbox root holds the repository files that tasks edit by patch: .github/workflows/ci.yml (patched by T00 already) and README.md (patched by T37 only); their pristine versions are in ${BASELINE} (never edit those).")

# scaffold block: T00 is done; remove the venv-creation instructions
i = src.index("${t.layer === 0 ? `")
j = src.index("` : ''}", i) + len("` : ''}")
src = src[:i] + "${t.layer === 0 ? `\n## Layer 0\nT00 is built and replay-checked on main's slice 1; this run must not rebuild it.\n` : ''}" + src[j:]
n_edits += 1

# manual task: slice 1's plan is not the form any more
sub("Read slice 1's section \"Manual task T25\" (grep -n '^## Manual task' ${SLICE1_PLAN}) and follow its form: the heading is",
    "There is no model for it on main: follow the form of RULES (e) row T38 and the old task text: the heading is")

# method step 1 and 2: copies become derived whole files
sub("Tests that are copies of slice 1's tests are made with the COPY marker (below): copy the slice 1 test file into the project and adapt it; keep only the cases that guard behaviour of the copy and say what you dropped. Data a test needs (the contract's example sentences, the ledger of the case, the word lists, the fixture recipes) comes from the exports of the oracle reader under ${P2}/ground/oracle-reuse/data/ and ${P2}/ground/oracle-reuse/oracle/: read ${P2}/ground/oracle-reuse.md first; copy what the task needs into the PROJECT (tests/data/..., a normal file, quoted by FILE); never reference a scratch path from code, tests or the plan.",
    "A test file derived from slice 1's plan tree is produced as RULES (c) 7 says (heavy file, then the old section's diff if the task had one, then repoint.py, then adapt what RULES (e) lists), is quoted WHOLE by FILE, and carries no header (a test file of a derived module has none; its section says how many rows stay, adapt and go); keep only the cases that guard behaviour and say what you dropped. Data a test needs (the contract's example sentences, the ledger of the case, the word lists, the fixture recipes) comes from the exports rebuilt from the contract text under ${DATA}/ (examples.json, each_form_lists.json, battery.json, known_passes.json, words.py, fixtures.json, case_ledger.json, case_files.md5; notes ${P2}/ground/reconcile.md, lists.md, fixtures.md): read the notes first; copy what the task needs into the PROJECT (tests/data/..., a normal file, quoted by FILE, with ids and cites exactly as the export has them); never reference a scratch path from code, tests or the plan. Where the export and the contract text disagree, the contract wins: say so in your result.")
sub("2. Write the minimal implementation (for a copy: copy the slice 1 file and adapt it as the task's copies entry and the slice1-tree note say). Run until green. Then ruff check on your files (line length 100; rules E, F, I, B, UP).",
    "2. Write the minimal implementation (for a derived file: ${HEAVY}/<file>, then python ${P2}/tools/repoint.py --siblings, the adaptations RULES (e) names for your task, then the origin header of RULES (c) 2 as the first lines of the file). Run until green. Then ruff check on your files (line length 100; rules E, F, I, B, UP) and, for the imports and derived files: python ${P2}/tools/check_imports.py . ${SLICE1_SRC} from the project folder (exit 0) and, for each derived src file, python ${P2}/tools/check_headers.py ${HEAVY}/<heavy name> src/analyst_iv_diagnose/<name> (0 problems; the gate list is ${P2}/tools/gate.sh: tell the lead the pair if it is not there). Import from analyst_iv ONLY the nine names of RULES (a1).")

# template: COPY marker out
sub("@@COPY <source path> <destination path>@@   a file taken from slice 1 and adapted: quotes <!-- copy: DEST from SRC --> and the unified diff from the slice 1 file to your adapted file (both paths relative to the sandbox root: analyst-iv/src/analyst_iv/verify.py and analyst-iv-diagnose/src/analyst_iv_diagnose/verify.py). Use it when the diff is much shorter than the file; use FILE when the adapted file is mostly new, and then the file's first lines (a comment) name the slice 1 file and the definitions it keeps unchanged\n",
    "There is NO @@COPY marker any more: a file derived from slice 1's plan tree is quoted whole with @@FILE, its first lines being the origin header of RULES (c) (`# Origin: ...`, then `# Kept whole.` or `# Kept as written there: ...`, `# Adapted here: ...`, `# Left out here: ...`, `# New here: ...`), and the section never contains the text \"<!-- copy:\".\n")
sub("**Files.** Create, Copy and Modify lists with repository-relative paths (analyst-iv-diagnose/...).", "**Files.** Create and Modify lists with repository-relative paths (analyst-iv-diagnose/...); a derived file is listed under Create with the words \"derived from slice 1's plan tree\".")
sub("A table \"Test | Guards | Missed without it\". Then a FILE (or COPY) marker for each test file.", "A table \"Test | Guards | Missed without it\". Then a FILE marker for each test file.")
sub("then a FILE or COPY marker for each source file (and PATCH markers for edits to existing repository files).", "then a FILE marker for each source file (and PATCH markers for edits to existing repository files).")
sub("The replay: In a fresh copy of the base repository it writes every FILE block, makes every COPY, applies every PATCH", "The replay: In a fresh copy of the base repository it writes every FILE block, applies every PATCH", count=0) if False else None
sub("it writes every FILE block, makes every COPY, applies every PATCH with git apply,", "it writes every FILE block, applies every PATCH with git apply,")
sub("- Every file your task creates (an empty __init__.py included) has a FILE or COPY block;", "- Every file your task creates (an empty __init__.py included) has a FILE block;")

# template commands that need the tool environment
sub("5. Write the section as a TEMPLATE at ${SECTIONS}/${t.id}.tpl.md and expand it: PLAN_PROJECT=analyst-iv-diagnose python3 ${TOOLS}/embed.py ${SECTIONS}/${t.id}.tpl.md > ${SECTIONS}/${t.id}.md . Never retype code or command output into the section: the markers insert it from the real files and real runs, so the plan quotes exactly what was tested. Then run PLAN_PROJECT=analyst-iv-diagnose python3 ${TOOLS}/check_sections.py ${SECTIONS}/${t.id}.md and fix any problem.",
    "5. Write the section as a TEMPLATE at ${SECTIONS}/${t.id}.tpl.md and expand it: ${TOOLENV}; python3 ${TOOLS}/embed.py ${SECTIONS}/${t.id}.tpl.md > ${SECTIONS}/${t.id}.md . Never retype code or command output into the section: the markers insert it from the real files and real runs, so the plan quotes exactly what was tested. Then run ${TOOLENV}; python3 ${TOOLS}/check_sections.py --latest-per-file ${SECTIONS}/${t.id}.md and fix any problem (the checker compares every FILE block with the sandbox, so a file changed after the expansion is a difference).")

# data rules
sub("- Data rules: all example data synthetic; nothing taken from analytics-lab; nothing imported from referee, numpy, scipy or yaml; the case's input files are written by the case generator (tests/case/ once T00 or its successor has moved it; until then use ${CASE} in your scratch work) into a temporary folder, never committed.",
    "- Data rules: all example data synthetic; nothing taken from analytics-lab; nothing imported from referee, numpy, scipy or yaml; the only imports from analyst_iv are the nine names of RULES (a1); the case's input files are written by the case generator (tests/case/ in the project) into a temporary folder, never committed.")
sub("- Write nowhere except ${P2}/ (status, sections, work) and ${SANDBOX}/analyst-iv-diagnose/. Work files go under ${P2}/work/${t.id}/.",
    "- Write nowhere except ${P2}/ (status, sections, work) and ${SANDBOX}/analyst-iv-diagnose/. Work files go under ${P2}/work/${t.id}/. A task that needs a change in a module that an earlier task built (T00 to T17 or a lower layer) edits it through a PATCH-free whole-file re-quote as the existing sections do (the last quote of a file wins) and says so under deviations_from_task; a change to the reference tree or to the rules is not yours: report it.")

# ---------------------------------------------------------------- the integrator
sub("independence_test_files: { type: 'array', items: { type: 'string' }, description: 'repository-relative paths (analyst-iv-diagnose/tests/...) of the test files that guard the independence rule: the analytics_lab needle, the nine imports with referee, numpy, scipy, yaml and anthropic blocked, the network and credential guard' },",
    "independence_test_files: { type: 'array', items: { type: 'string' }, description: 'repository-relative paths (analyst-iv-diagnose/tests/...) of the test files that guard the independence rule: the analytics_lab needle, the nine names with referee, numpy, scipy, yaml and anthropic blocked, the network and credential guard' },")
sub("independence_check: { type: 'string', description: 'the nine imports with referee, numpy, scipy, yaml and anthropic blocked; the analytics_lab needle; no assignment to an analyst_iv attribute: commands and results' },",
    "independence_check: { type: 'string', description: 'check_imports.py exit code and output; the nine names with referee, numpy, scipy, yaml and anthropic blocked; the analytics_lab needle; no assignment to an analyst_iv attribute: commands and results' },")
sub("1. Run the whole suite and lint as CI will: cd ${SANDBOX}/analyst-iv-diagnose && .venv/bin/python -m pytest -q -p no:cacheprovider ; .venv/bin/ruff check src tests .",
    "1. Run the gate of RULES (f): ${TOOLENV}; bash ${TOOLS}/gate.sh ${SANDBOX}/analyst-iv-diagnose ${SECTIONS} (pytest, ruff, check_imports, check_headers for each derived pair, no copy marker); and the whole suite as CI will: cd ${SANDBOX}/analyst-iv-diagnose && .venv/bin/python -m pytest -q -p no:cacheprovider ; .venv/bin/python -m ruff check src tests .")
sub("(edit the section's .tpl.md if needed, rerun PLAN_PROJECT=analyst-iv-diagnose python3 ${TOOLS}/embed.py <tpl> > <section>, rerun PLAN_PROJECT=analyst-iv-diagnose python3 ${TOOLS}/check_sections.py <section>)",
    "(edit the section's .tpl.md if needed, rerun ${TOOLENV}; python3 ${TOOLS}/embed.py <tpl> > <section>, rerun python3 ${TOOLS}/check_sections.py <section>)")
sub("3. Run PLAN_PROJECT=analyst-iv-diagnose python3 ${TOOLS}/check_sections.py --latest-per-file ${sectionFiles.join(' ')} and fix anything it reports.",
    "3. Run ${TOOLENV}; python3 ${TOOLS}/check_sections.py --latest-per-file ${sectionFiles.join(' ')} and fix anything it reports.")
sub("4. Independence and imports, as the design says they are enforced in tests: the nine imports from analyst_iv load with referee, numpy, scipy, yaml and anthropic set to None in sys.modules;",
    "4. Independence and imports, as the design says they are enforced in tests: the nine names of RULES (a1) import from analyst_iv with referee, numpy, scipy, yaml and anthropic set to None in sys.modules (the package analyst_iv.proposers does load without the SDK);")
src = src.replace("loaded.layers.slice().sort((a, b) => a - b)", "loaded.layers.slice().sort((a, b) => a - b)")
open("wf-build3.js", "w").write(src)
print("edits:", n_edits)
