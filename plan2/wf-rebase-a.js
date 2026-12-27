export const meta = {
  name: 'analyst-iv-diagnose-rebase-analysis',
  description: 'Read-only analysis of how slice 2 (T00-T38) adapts to the slice 1 that is on main: four analysts, one architect (rules), two adversarial reviewers',
  phases: [
    { title: 'Analyse', detail: 'seams, proposer, ledger, needs of T18 to T38' },
    { title: 'Decide', detail: 'architect writes RULES.md and the rev 8 amendments' },
    { title: 'Review', detail: 'two reviewers try to break the rules' },
  ],
}

const SC = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad'
const P2 = `${SC}/plan2`
const OUT = `${P2}/rebase`
const OLDSB = `${P2}/sandbox/analyst-iv-diagnose`          // T00-T17 built on the OLD heavy slice 1 (read only)
const OLDBASE = `${P2}/base/analyst-iv`                      // the old heavy slice 1 tree (read only; the "oracle" of every copy)
const NEWBASE = `${P2}/base2`                                // git repo: origin/main 07c17df + design rev 7 (read only)
const MAIN1 = `${NEWBASE}/analyst-iv`                        // slice 1 as it is on main (12 modules, 101 tests)
const OLDVENV = `${P2}/work/oldcheck/analyst-iv-diagnose/.venv/bin/python`  // runs the old sandbox
const MAINVENV = `${P2}/baseline2/venv/bin/python`           // runs main's slice 1 (pytest, ruff installed)
const FINAL = `${P2}/final.json`
const DESIGN = `${NEWBASE}/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-design.md`
const CONTRACT = `${NEWBASE}/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md`

const CONTEXT = `
## Situation (read first)
Analyst's IV slice 2 ("analyst-iv-diagnose", package analyst_iv_diagnose) is being planned as a replayable plan of 39 tasks (T00-T38; the cut line is after T25; T38 is a manual live run). Its design and contract (revision 7) were written against a HEAVY slice 1 (the tree a long slice 1 plan builds: ~70 modules). The slice 1 that is really on main is LIGHT: 12 modules, 1,100 source lines, 101 tests. The owner decided ("adapt"): slice 2 uses main's slice 1 (its ledger and its proposers) and builds, inside slice 2, whatever main lacks. Nothing in slice 1 on main may be edited.
- Main's slice 1 (read only): ${MAIN1}  (src/analyst_iv/*.py, tests/). Runs with ${MAINVENV} (pytest, ruff are installed there).
- The OLD heavy slice 1 (read only; the frozen oracle that every "copy" of the old task list came from): ${OLDBASE}.
- The old sandbox of slice 2 with T00-T17 built on the heavy base (read only): ${OLDSB} (src/, tests/, 1,145 tests pass; run it with ${OLDVENV} -m pytest, from that folder, with -p no:cacheprovider). Its 12,799 lines of tests and 6,825 lines of source import from analyst_iv: errors.InputError; fence.{fence,DATA_HANDLING}; problems.{Problem,Question,QuestionKind}; repair.{AnswerError,Attempt,AttemptLog,DEFAULT_MAX_REPAIRS,run_with_repairs}; vocab.Unit; readers.text.{read_text,clean_text,decode_text}; readers.docx.read_docx; ledger.{Entry,Fact,InputRecord,Ledger,build_ledger}; proposers.{Proposer,Request,ProposerResponse,ProposerError,ReplayCall,ReplayProposer}; __version__. Of these main has only ledger.{Entry,Ledger} (a different, much smaller shape), proposers.{Proposer,Request,ProposerError,ReplayProposer} (a different API: Request(stage, system, content, schema), Response(text, model), no feedback argument, ReplayProposer(dict of lists)) and __version__.
- The task list: ${FINAL} (JSON: tasks[] with id, title, layer, step, depends_on, source_files, test_files, copies[] {src,dest,form,kept}, writer_notes ...). T00-T17 are built; T18-T38 are not built and several of them COPY files from the heavy slice 1 that do not exist on main (figures.py, verify_claims.py, verify_evidence.py, verify.py, report.py, cli.py, draft.py, mapping.py ...).
- Design and contract revision 7 (the specification; read only): ${DESIGN} and ${CONTRACT}. Case generator: ${NEWBASE}/analyst-iv-diagnose/docs/design/case/.
- Repository rules (CLAUDE.md): before adding or keeping a test, helper, config option, CI job or document ask whether anything would break or be missed without it; if not, leave it out. A test earns its place by guarding behaviour; prefer parametrized tests. Show evidence for a cut; say what remains unverified.
- Constraints that stay: slice 2 never imports referee, numpy, scipy or yaml and never names analytics_lab; no real model call and no network in tests; Python 3.12; ruff rules E,F,I,B,UP at line length 100; the plan is REPLAYABLE (every file is a quoted block that a tool writes into a fresh copy of the repository on main, so a file that comes from the heavy tree must be quoted whole; the replay base has no heavy tree).
- Never modify anything outside ${OUT}/. Never run git in ${OLDSB}, ${OLDBASE} or ${NEWBASE}. Never write a file into them (use a temporary copy under ${OUT}/tmp-<yourname>/ if you must run an experiment). Evidence means file:line, a command you ran with its output, or a measured count. Everything you state as a fact must have been checked now; say "not checked" otherwise.
`

const NOTE = {
  type: 'object',
  properties: {
    name: { type: 'string' },
    file: { type: 'string', description: 'absolute path of the note you wrote' },
    summary: { type: 'string', description: 'at most 12 lines' },
    decisions: {
      type: 'array',
      items: {
        type: 'object',
        properties: { topic: { type: 'string' }, decision: { type: 'string' }, evidence: { type: 'string' }, cost: { type: 'string' } },
        required: ['topic', 'decision', 'evidence', 'cost'],
      },
    },
    open_questions: { type: 'array', items: { type: 'string' }, description: 'only choices that the owner must make, each with the options and your recommendation' },
    risks: { type: 'array', items: { type: 'string' } },
  },
  required: ['name', 'file', 'summary', 'decisions', 'open_questions', 'risks'],
}

const ANALYSTS = [
  {
    key: 'seams',
    brief: `Write ${OUT}/seams.md. Find EVERY use of analyst_iv in the old sandbox (src and tests: imports, attribute access such as analyst_iv.errors.InputError in strings and docstrings, importlib or sys.modules tricks in the independence tests, the nine-imports test) and every analyst_iv file that the 'copies' entries of ${FINAL} name as a source (T00-T38). Make a table: symbol or file | where main has it (path:line) or "absent" | same signature and behaviour? (diff in one line) | decision: USE (import from main) / OWN (slice 2 gets its own module, copied from the heavy oracle and trimmed; give the module name and path in analyst_iv_diagnose) / ADAPT (slice 2 code changes) | lines to quote in the plan | tests of the heavy tree that must travel with it (file, count, lines) | modules it imports in turn inside the heavy tree (the closure that must also travel). End with the total of lines of source and tests that slice 2 newly owns, and the order in which the OWN modules should be created (they will be built in T00-T02 and the tasks that first need them). Decide each symbol on evidence, not on habit: a symbol that main has with the same meaning is USEd; where main's version differs, say exactly how.`,
  },
  {
    key: 'proposer',
    brief: `Write ${OUT}/proposer.md. Design how slice 2's model layer sits on MAIN's proposers module (${MAIN1}/src/analyst_iv/proposers.py, documents.py, mapping.py, draft.py show how slice 1 uses it). Read slice 2's users of the heavy API in the old sandbox (draft.py, premise.py, diagnose.py, report.py, cli.py and their tests: ProposerResponse, ReplayCall, ReplayProposer(calls), Feedback, Request tasks "image"/"map"/"draft", the repair loop in repair.py that passes feedback to the proposer, replay files and their format, DEFAULT_MODEL/effort, the image reading of the premise brief) and the contract/design text on the model steps (premise task, draft task, repair, replay, live run T38). Decide: how slice 2 expresses 'repair feedback' with main's Request (which has no feedback argument), which stage names it uses (main types stage as Literal["mapping","draft"]: runtime accepts any string; say whether that is acceptable and what a type check or test of main's would say), the replay file format (main's ReplayProposer takes a dict of lists per stage: how do slice 2's hand-written replays and the recorded call data map onto it, and does 'which request a response answers' need more than main offers), how images are sent (main's image_block takes a Document), how the live adapter is used by T38 without editing slice 1. For each slice 2 file and test file that changes, give the file, the symbols and an estimate of changed lines. State precisely what NEW code slice 2 must own (a small module? which functions?) and give its proposed interface as Python signatures. Check by running small experiments on a temporary copy that the design works against main's ReplayProposer.`,
  },
  {
    key: 'ledger',
    brief: `Write ${OUT}/ledger.md. Slice 2's whole pipeline rests on a ledger of cited entries: the heavy ledger (${OLDBASE}/src/analyst_iv/ledger.py, vocab.py) has Fact(label,text,file,location,trust,value,unit), Entry(id,label,text,value,unit,file,location,trust,withheld), InputRecord, an IMMUTABLE Ledger with extended(), withhold(), render(), to_json(), __contains__, and build_ledger(). Main's ledger (${MAIN1}/src/analyst_iv/ledger.py, 59 lines) has Entry(id,key,label,value,unit:str,source,trust) and a MUTABLE Ledger with add(), get(), by_key(), rows(). The owner decided that slice 2 uses main's ledger and builds what main lacks inside slice 2. Count how slice 2's old sandbox (src and tests) uses the heavy ledger: every attribute and method, with counts and files. Then evaluate at least these designs, each with the lines of slice 2 code and tests that change, what it does to the verifier checks that read entry text, file, location and withheld, to the report JSON (entries as written by to_json), to the prompt rendering, and to the independence rule: (1) slice 2 owns its Fact/Entry/Ledger (a copy of the heavy ledger, trimmed) and imports nothing from main's ledger; (2) slice 2's Entry subclasses or wraps main's Entry and its Ledger wraps or extends main's Ledger; (3) facts are mapped to main's Entry (key, label, value, unit, source, trust) with the extra fields kept in a slice 2 side table keyed by entry id; (4) any other design you find. Decide on evidence which design is the most faithful to 'use main's ledger' at an acceptable cost, and say plainly what it costs, what it leaves unverified, and whether the departure of the cheaper design from the owner's decision needs the owner's question. Where main's Ledger.add numbers entries E1.. in insertion order, check that this fits how slice 2 numbers (computed_table's fixed order, ledger.extended appends, withheld entries keep ids). Give the proposed module layout and the exact public interface as Python signatures.`,
  },
  {
    key: 'needs',
    brief: `Write ${OUT}/needs.md. For T18-T38 (not yet built) list, from ${FINAL} (copies, source_files, test_files, writer_notes, modifies_existing) and the contract, every file the tasks copy or derive from the heavy slice 1 tree that main lacks (figures.py, verify_claims.py, verify_evidence.py, verify_figures.py, verify.py, report.py, cli.py, draft.py, mapping.py, readers, ...): path in ${OLDBASE}, lines, what the task keeps/adapts/drops, the tests that travel with it, and whether main has a file of the same name with different content (diff size). Then answer: (a) which of those files can no longer use the copy marker (the replay base is main, which lacks the source, or has a different file) and therefore are quoted whole; estimate how many lines the finished plan grows compared with using the copy marker; (b) what main's own tests/conftest.py, tests/test_independence.py and .github/workflows/ci.yml (read ${NEWBASE}/.github/workflows/ci.yml) say that slice 2's scaffold task (T00), its independence test (the 'nine imports' test, the needle test, the credential/network guard) and its CI job (T37 patches the CI file) must now be built on; (c) the facts about main's slice 1 that the contract or the design or the old task list assume and that are false on main (for example the heavy readers, figures, DEFAULT_MODEL, the number of imports, the Python/dependency pins, defusedxml vs lxml/python-docx: main depends on pyyaml and defusedxml, the heavy slice 1 on python-docx and lxml; check what the Word reader of slice 2 needs and how main reads .docx, ${MAIN1}/src/analyst_iv/documents.py); list each with the place in the design or the contract that must be amended (section and sentence). (d) the size of the Word reader: slice 2's tests on Word input (case files, hardening tests) tell what behaviour the Word reader must keep; say whether the 678-line heavy reader is needed or a smaller one can keep every tested behaviour, with evidence (list the behaviours the old tests pin and what a light reader would lose).`,
  },
]

const results = {}
phase('Analyse')
const notes = (await parallel(ANALYSTS.map(a => () =>
  agent(`You are the analyst "${a.key}" of the re-base of slice 2 onto the slice 1 that is on main.\n${CONTEXT}\n## Your note\n${a.brief}\n\nBe concrete and short: tables, signatures, counts. Return the structured result (the note itself is the file).`,
    { label: `analyse:${a.key}`, phase: 'Analyse', schema: NOTE })
))).filter(Boolean)
log(`${notes.length}/${ANALYSTS.length} analysts returned: ${notes.map(n => n.name).join(', ')}`)
if (notes.length < ANALYSTS.length) throw new Error('an analyst failed: run again')

phase('Decide')
const ARCH = {
  type: 'object',
  properties: {
    rules_file: { type: 'string' },
    rev8_file: { type: 'string' },
    modules_owned: { type: 'array', items: { type: 'string' }, description: 'every module slice 2 newly owns, as paths in analyst_iv_diagnose, in creation order' },
    imports_from_slice1: { type: 'array', items: { type: 'string' }, description: 'every symbol slice 2 imports from analyst_iv after the re-base' },
    owner_questions: { type: 'array', items: { type: 'string' }, description: 'only real owner choices, each with options and your recommendation' },
    summary: { type: 'string' },
  },
  required: ['rules_file', 'rev8_file', 'modules_owned', 'imports_from_slice1', 'owner_questions', 'summary'],
}
const arch = await agent(`You are the architect of the re-base. Four analysts wrote notes: ${notes.map(n => n.file).join(', ')} (read all four in full, and check any claim that your decision rests on against the code yourself).\n${CONTEXT}\n
Write two files.
1. ${OUT}/RULES.md: the binding rules for the writers who will re-base T00-T17 onto main and build T18-T38. Sections: (a) the module map after the re-base: every analyst_iv symbol slice 2 imports (the complete list; target: as few as the owner's decision allows, each must exist on main) and every module slice 2 newly owns, with source in the heavy tree, trimmed or not, target path, creation task (the first task that needs it), size; (b) the ledger design and the model-layer design (from the notes; one decision each, with the reason in one sentence); (c) how a file derived from the heavy tree is quoted in the plan (whole file block; the first lines of the file name the origin and say what is kept; no copy marker unless the source is on main in a compatible form) and how its tests travel; (d) what every task of T00-T17 must change in its tests and its section (list per task id: files and symbols; derive it by grepping the old sandbox, do not guess); (e) what T18-T38 writers must know (per task where it differs from the old task list); (f) the gate: the exact commands a re-based tree must pass (suite, ruff, the independence tests, a check that lists every import of analyst_iv in src and tests and refuses any symbol outside the allowed list; give its specification and the allowed list); (g) the order of work and what can run in parallel; (h) the list of what is NOT verified by this analysis and how each item is retired.
2. ${OUT}/REV8.md: the exact amendments of the design and the contract (section number or heading, the sentence as it stands now, the sentence as it must read) that follow from the re-base. Keep amendments minimal: only what becomes false or misleading.
Decide; do not hedge. Where an owner choice is real (the owner's earlier decision cannot be met at an acceptable cost, or two designs differ in what the owner gets), list it under owner_questions with the options and your recommendation, and write the rules for your recommendation. Return the structured result.`,
  { label: 'architect', phase: 'Decide', schema: ARCH })

phase('Review')
const REVIEW = {
  type: 'object',
  properties: {
    verdicts: {
      type: 'array',
      items: {
        type: 'object',
        properties: { claim: { type: 'string' }, verdict: { type: 'string', enum: ['holds', 'wrong', 'unverified'] }, evidence: { type: 'string' }, fix: { type: 'string' } },
        required: ['claim', 'verdict', 'evidence', 'fix'],
      },
    },
    missing: { type: 'array', items: { type: 'string' }, description: 'things the rules do not cover that a writer will hit' },
    file: { type: 'string' },
  },
  required: ['verdicts', 'missing', 'file'],
}
const lenses = [
  { key: 'imports', brief: `Attack the module map and the import list. Take every analyst_iv symbol the old sandbox (src and tests) uses and every symbol the T18-T38 task entries of ${FINAL} need from slice 1; prove with commands that the new rules give every one of them a home (main's symbol with the named behaviour, or an owned module), and that no owned module needs another heavy module that the rules forgot (compute the import closure of each heavy file you can find named in the rules). Check each allowed import exists on main with the name and signature the rules state (read ${MAIN1}/src/analyst_iv/*.py).` },
  { key: 'designs', brief: `Attack the ledger design and the model-layer design. Build a throwaway prototype under ${OUT}/tmp-review/ (never in the sandbox or the base): a minimal version of the owned types against main's ledger/proposers exactly as the rules say, and run the cases that matter (an immutable extended() appended after withhold(); ids stable; a replayed response consumed through main's ReplayProposer for the premise and the draft stage with a repair round that carries feedback; an image block; the report JSON of a ledger) and report what does not work as the rules say. Also check the rules against the owner's decision text in the context and against CLAUDE.md (did the architect add anything that nothing would miss?).` },
]
const reviews = (await parallel(lenses.map(l => () =>
  agent(`You review the architect's rules for the re-base. Files: ${arch ? arch.rules_file : OUT + '/RULES.md'} and ${arch ? arch.rev8_file : OUT + '/REV8.md'} (read both in full), and the four notes in ${OUT}/.\n${CONTEXT}\n## Your lens: ${l.key}\n${l.brief}\nFor every claim of the rules you check, give a verdict with evidence. Write your findings to ${OUT}/review-${l.key}.md and return the structured result (verdicts only for claims you actually checked; 'missing' for gaps).`,
    { label: `review:${l.key}`, phase: 'Review', schema: REVIEW })
))).filter(Boolean)
return { notes: notes.map(n => ({ name: n.name, file: n.file, summary: n.summary, decisions: n.decisions.length, open_questions: n.open_questions, risks: n.risks })), arch, reviews: reviews.map(r => ({ file: r.file, wrong: r.verdicts.filter(v => v.verdict === 'wrong'), unverified: r.verdicts.filter(v => v.verdict === 'unverified').length, holds: r.verdicts.filter(v => v.verdict === 'holds').length, missing: r.missing })) }
