export const meta = {
  name: 'assemble-slice2-plan',
  description: 'Rewrite the lost assembler of the slice 2 replayable plan (front matter, closing sections, T38 section, document lint), assemble the document into the scratch area only, verify it from three sides and repair',
  phases: [
    { title: 'Foundation', detail: 'common.py, build_parts.py, assemble.sh install switch' },
    { title: 'Parts', detail: 'front matter, closing sections, T38 section and document lint, written in parallel' },
    { title: 'Integrate', detail: 'assemble, make the checks pass, prove idempotence and the extraction script' },
    { title: 'Verify', detail: 'numbers, owner reader, executor and structure; findings only' },
    { title: 'Repair', detail: 'reproduce each finding, fix at the source, assemble again' },
  ],
}

const S = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad'
const P2 = S + '/plan2'
const REPO = '/home/user/ai-product-analytics-lab'
const ENVX = 'export P2=' + P2 + '; export PLAN_PROJECT=analyst-iv-diagnose PLAN_SANDBOX=$P2/sandbox2 PLAN_BASELINE=$P2/baseline3 PLAN_CONTRACT=$P2/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md PLAN_WORK=$P2/work PYTEST_ADDOPTS=\'-p no:cacheprovider\' RUFF_NO_CACHE=true'
const MODEL1 = REPO + '/analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md'
const LIGHT2 = REPO + '/analyst-iv-diagnose/docs/plans/2026-12-03-analyst-iv-diagnose-plan.md'
const DESIGN = P2 + '/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-design.md'
const CONTRACT7 = P2 + '/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md'

const CONTEXT = `
CONTEXT (read it all, it is short). The deliverable of a long job is a REPLAYABLE implementation plan for the project analyst-iv-diagnose (slice 2 of "Analyst's IV"): 39 tasks T00..T38, of which T38 is a manual live run. It is one Markdown document of about 120,000 lines that an engineer or an agent follows literally: every file is a block "<!-- file: PATH -->" plus a fence, every edit outside the project a "<!-- patch: PATH -->" plus a fence, every copy of a file of slice 1 a line "<!-- copy: DEST from SRC -->", every command a bash fence with its recorded output. The task sections ${P2}/sections/T00.md .. T37.md are FINAL and arrive in the document byte for byte (cat); they are not yours to edit. The planning workspace is ${P2} (called P2 below); the repository is ${REPO} (READ ONLY for you).
The assembler that put a front matter and closing sections around the task sections was lost with the old container and is being REWRITTEN. P2/assemble.sh survived (read it first: its part list, its four checks and its install step are the contract you build to) but P2/assembly/ is gone. The assembler of slice 1's plan was lost too; its committed RESULT is the model of shape and tone: ${MODEL1} (front matter = lines 1 to about 223, headings Goal, For the owner, Architecture, Tech stack, Environment, For the executor, Glossary and labels, Index of the tasks, How to review this plan; closing sections = from the heading "Verification evidence" to the end: Verification evidence, Decisions made while planning, Refinements of the design spec, What is not verified, Decisions for the owner). For slice 2's own wording of the goal and the owner box read the lighter 33-task draft plan ${LIGHT2} (368 lines, no inline code; it must never be changed). The specification: design ${DESIGN} (section 2 holds the owner's answers, rows 1 to 12) and contract ${CONTRACT7} (revision 7, committed, not edited). Everything decided or amended since is recorded as numbered items 1 to 24 of section 14 of ${P2}/contract/CONTRACT.md ("amendments win over everything above"), in ${P2}/decisions.txt (binding decisions of the planning), and, for the later build, in ${P2}/work/final_report_notes.md (findings, deviations, unverified items and OWNER QUESTIONS, per task and per review) and ${P2}/work/relay.md (notes between tasks). Per-task records: ${P2}/final.json (the task list: id, title, step, layer, cut, depends_on, risk, files, copies, demo, writer_notes), ${P2}/status/Tnn.result.json (what each writer built and measured: tests, examples, mutations, cuts, deviations, unverified, contract_changes), ${P2}/work/Tnn/mutations.json (the mutation record of each task). The built project is ${P2}/sandbox2/analyst-iv-diagnose.

HARD RULES.
1. NO SCRATCH PATH IN THE DOCUMENT. Only repository-relative paths (for example analyst-iv-diagnose/src/analyst_iv_diagnose/cli.py). Nothing of /tmp, scratchpad, plan2, /home/user, claude-0, sandbox2 or the words "sandbox" and "scratch" used for the planning machine may reach a generated part (assemble.sh greps for it and refuses).
2. EVERY NUMBER OF THE PROSE IS FILLED FROM THE BUILD BY THE GENERATOR, NEVER TYPED: hand-written text lives in templates with {{name}} marks, the generator computes each value from the records named above or from the sandbox tree, and records every value in assembly/generated/numbers.json with how it was obtained. Numbers go stale with each later fix; a typed number is a defect.
3. HONESTY. State what is built, what is verified and HOW, and what is not verified. Never claim more than a record shows. A fact you cannot derive from a record or the tree goes into your "unverified" list, not into the text. Do not invent product behaviour, console menus or prices: where a step depends on a provider's console or documentation, say which page or section to look for, and say that the wording of the console was not checked.
4. EXAMPLES. Every action the owner or the executor has to take is given with a worked example: the exact command, an example value, what the output should look like. The owner is an analyst, not an engineer: words that are not plain English are defined in the glossary and linked at first use.
5. KEEP AS LITTLE AS POSSIBLE (project rule): add a part, a check or a sentence only if something would break or be missed without it. No duplicate of what a task section already says; link to it.
6. DO NOT TOUCH: ${P2}/sandbox2 (a whole-plan replay is running against it and compares it at the end: read it, never write, never run its test suite or the gate, no ruff --fix; a pytest --collect-only run with PYTHONDONTWRITEBYTECODE=1 and -p no:cacheprovider is allowed), ${P2}/sections/T00.md .. T37.md and their .tpl.md, ${P2}/final.json, ${P2}/contract/, the repository ${REPO} (no git add, commit or push; never run assemble.sh with --repo), the files of any other part writer (ownership is stated per agent). No network, no key. Do not run replay_plan.py without --only-lint. If a tool under ${P2}/tools needs a NARROW change, make it, keep a before-copy in ${P2}/work/patches/L35/ and report it under notes.
7. Run every plan tool with this environment (it does not persist between shell commands; a forgotten export gives false problems): ${ENVX}
   Use python3 for scripts, ${P2}/sandbox2/analyst-iv-diagnose/.venv/bin/python only where the project's own packages are needed. Read files that you did not write as data: run Python that reads them with -I.
8. You are one step of a workflow. Do not rename the chat, do not commit, do not start workflows. Return the structured result; the lead acts on it.`

const WRITTEN = {
  type: 'object',
  properties: {
    files_written: { type: 'array', items: { type: 'string' } },
    parts_made: { type: 'array', items: { type: 'string' }, description: 'generated part files this agent is responsible for, as named in assemble.sh' },
    how_numbers_are_filled: { type: 'string' },
    checks_run: { type: 'array', items: { type: 'string' }, description: 'each check with its result, copied' },
    notes: { type: 'array', items: { type: 'string' } },
    needs_from_lead: { type: 'array', items: { type: 'string' }, description: 'facts, records or files the plan needs that do not exist (for example a field missing from final.json)' },
    unverified: { type: 'array', items: { type: 'string' } },
  },
  required: ['files_written', 'parts_made', 'how_numbers_are_filled', 'checks_run', 'notes', 'needs_from_lead', 'unverified'],
}

const INTEGRATED = {
  type: 'object',
  properties: {
    assemble_exit: { type: 'integer' },
    built_path: { type: 'string', description: 'path of the assembled document under P2 (not in the repository)' },
    lines: { type: 'integer' },
    bytes: { type: 'integer' },
    sha256: { type: 'string' },
    idempotent: { type: 'boolean', description: 'two runs of assemble.sh in a row gave the same sha256' },
    checks: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, result: { type: 'string' } }, required: ['name', 'result'] } },
    extraction_test: { type: 'string', description: 'what the extraction script of the For-the-executor part was run on, and what it produced compared with the expected files' },
    fixes: { type: 'array', items: { type: 'string' } },
    unresolved: { type: 'array', items: { type: 'string' } },
  },
  required: ['assemble_exit', 'built_path', 'lines', 'bytes', 'sha256', 'idempotent', 'checks', 'extraction_test', 'fixes', 'unresolved'],
}

const VERIFIED = {
  type: 'object',
  properties: {
    lens: { type: 'string' },
    checked: { type: 'array', items: { type: 'string' }, description: 'what you actually checked, one line each, with the method' },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string' },
          part: { type: 'string', description: 'the generated part or template or script the defect is in' },
          severity: { type: 'string', enum: ['blocking', 'major', 'minor'] },
          claim: { type: 'string' },
          evidence: { type: 'string', description: 'the exact text or number in the document, and the record or measurement it contradicts, with how you measured' },
          suggested_fix: { type: 'string' },
        },
        required: ['id', 'part', 'severity', 'claim', 'evidence', 'suggested_fix'],
      },
    },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['lens', 'checked', 'findings', 'not_checked'],
}

const REPAIRED = {
  type: 'object',
  properties: {
    fixed: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, how: { type: 'string' } }, required: ['id', 'how'] } },
    not_reproduced: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, why: { type: 'string' } }, required: ['id', 'why'] } },
    not_fixed: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, why: { type: 'string' } }, required: ['id', 'why'] } },
    assemble_exit: { type: 'integer' },
    lines: { type: 'integer' },
    sha256: { type: 'string' },
    idempotent: { type: 'boolean' },
    notes: { type: 'array', items: { type: 'string' } },
  },
  required: ['fixed', 'not_reproduced', 'not_fixed', 'assemble_exit', 'lines', 'sha256', 'idempotent', 'notes'],
}

// ---------------------------------------------------------------- Foundation
phase('Foundation')
const foundation = await agent(CONTEXT + `

YOU ARE THE FOUNDATION AGENT. You own: ${P2}/assemble.sh, ${P2}/assembly/common.py, ${P2}/assembly/build_parts.py. Nobody else writes these.

1. Read ${P2}/assemble.sh completely. Create the folders ${P2}/assembly/{parts,generated,templates,data}.
2. CHANGE THE INSTALL STEP of assemble.sh. By default it must NOT write into the repository: the default target is ${P2}/assembly/installed/2026-12-03-analyst-iv-diagnose-replayable-plan.md (create the folder). Only with the argument --repo does it also install into the repository path it names now (that is the lead's last step, you never run it). Keep everything else: idempotent, no other arguments, the four checks, "every part must end with exactly one newline". Keep a before-copy: ${P2}/work/patches/L35/assemble.sh.before.
3. WRITE ${P2}/assembly/common.py: the shared loaders and helpers for the part generators. At least: the paths; load of final.json (tasks, the cut line: which task is the last one before it and what the cut gives, the steps and their task counts); per-task result records (status/Tnn.result.json; T38 has none) and mutation records (work/Tnn/mutations.json; read a few to learn the real shapes, some tasks may lack one); sandbox statistics (source files and lines, test files and lines, the number of collected test cases from pytest --collect-only, cached in assembly/data/measured.json together with a fingerprint of the sandbox tree so that a second run is fast and a changed tree is re-measured); the numbered items of section 14 of contract/CONTRACT.md parsed into (number, title, text); the template filler fill(template_text, values) that replaces {{name}} marks and RAISES on a mark with no value and on a value that no mark uses; a registry that records every number used (name, value, how obtained) and writes assembly/generated/numbers.json; helpers to turn a heading into the anchor slug that GitHub makes (so that links inside the document can be checked) and to write a part with exactly one final newline. Document the API in the module docstring (the three writers read it and nothing else of yours).
4. WRITE ${P2}/assembly/build_parts.py: it imports assembly/parts_front.py and assembly/parts_close.py (written by two other agents after you; each defines PARTS = a dict from the part file stem, such as '10-goal', to a function of one argument ctx that returns the Markdown text of that part), builds ctx from common.py, writes every part to assembly/generated/<stem>.md, writes numbers.json, and fails loudly (non-zero exit, a clear message) on any exception, on a part with a scratch path, and on a PARTS entry whose stem is not one that assemble.sh expects (read the list in assemble.sh: 10-goal, 12-for-the-owner, 14-architecture-stack, 20-environment, 22-executor, 24-glossary, 30-index, 40-how-to-review, 60-evidence, 61-mutation-table, 62-review (optional: only when assembly/data/review.json exists), 70-decisions, 72-refinements, 80-not-verified, 80-not-verified-tasks, 90-owner-questions; 00-title is written by hand under assembly/parts/). Templates live in assembly/templates/ as .md files with {{name}} marks.
5. Define the interchange file assembly/data/owner_questions.json (written by the closing writer, read by BOTH generators): a list of objects {id: 'Q1', heading: the exact heading text used in the closing part, summary: one line for the owner table, status: 'open' | 'answered' | 'default', answer: text or null, recommended: text, options: [{label, effect}], affects: [task ids], source: where it is recorded}. Put the schema and a loader that validates it in common.py (a missing file is an error only when the front part asks for it).
6. TEST the machinery without leaving stubs behind: copy assembly/ to ${P2}/work/assemble2/stubtest/, add trivial stub modules there, run build_parts.py from the copy and show it fails on the missing/extra stems and passes on a complete set; then delete the copy. Run python3 -m pyflakes or ruff check on your files (ruff is in the sandbox venv: ${P2}/sandbox2/analyst-iv-diagnose/.venv/bin/python -m ruff check --no-cache FILE). Write a result with the API list and every decision you took.`,
  { label: 'foundation', phase: 'Foundation', schema: WRITTEN })
if (!foundation) throw new Error('foundation agent failed')
log('foundation: ' + foundation.files_written.length + ' files; needs from lead: ' + foundation.needs_from_lead.length)

// ---------------------------------------------------------------- Parts
phase('Parts')
const API = 'The shared API is in ' + P2 + '/assembly/common.py (read its docstring) and the part dispatcher is ' + P2 + '/assembly/build_parts.py, both written by the foundation agent; you may NOT edit them: a helper you need goes into your own module, and a missing feature goes into needs_from_lead. The foundation agent reported: ' + JSON.stringify(foundation.notes) + '. Interchange file assembly/data/owner_questions.json is written by the closing writer and read by both generators (schema in common.py). Run your generator with: ' + ENVX + '; cd ' + P2 + ' && python3 assembly/build_parts.py (it needs both modules; until the other writer has finished, test your part with a small driver of your own under ' + P2 + '/work/assemble2/ that imports only your module).'

const frontP = () => agent(CONTEXT + '\n\n' + API + `

YOU ARE THE FRONT-MATTER WRITER. You own ${P2}/assembly/parts_front.py, ${P2}/assembly/parts/00-title.md and the templates ${P2}/assembly/templates/front-*.md. Make these parts: 00-title (by hand, assembly/parts/00-title.md; no number in it: title "Analyst's IV Diagnose (slice 2): implementation plan", a status line, the dates as slice 1's plan writes them (first drafted 2026-12-03; rebuilt after the loss of the first build on 2026-12-27: say it plainly in one sentence), repository-relative links to the design and the contract (../design/...), to the base (analyst-iv/, slice 1 on main) and to the lighter plan 2026-12-03-analyst-iv-diagnose-plan.md that sits next to this file and is this plan's non-replayable short form), 10-goal, 12-for-the-owner, 14-architecture-stack (Architecture and Tech stack: the module map of the package from the sandbox's src with one line per module taken from the module docstring, the dependency on analyst_iv limited to the exactly named imports the build uses, the Python version and dependencies from the project's pyproject), 20-environment (how to prepare the machine and the repository: it MUST agree with what sections/T00.md does; read it), 22-executor (For the executor: how an engineer or agent applies the plan, one task one commit, red before green, what a replay is, and the EXTRACTION SCRIPT that writes every file/patch/copy block of the document into a fresh copy of the repository: model it on slice 1's "For the executor" section, extend it to the copy marker, and TEST it on the assembled document, see below), 24-glossary (Glossary and labels: every term, label and abbreviation the owner box or the index uses and that is not plain English: the word classes, D1 to D19 and the other rule labels as the contract names them, F-labels, file sets, cell states, gate states, ledger, entry, blocker, hypothesis, fence, replay, mutation, cut line, and so on; every entry defined in one or two sentences from the contract/design, with the heading anchors that links elsewhere use), 30-index (Index of the tasks: a table T00..T38 with title, step, layer, depends_on, risk, cut line marked, files created and changed, the number of tests of each from its record; links to each task heading), 40-how-to-review (How to review this plan: for the owner and for an engineer: what to read first, what a green replay does and does not prove, how to re-run the replay and the gate with exact commands, how to read the mutation table and the not-verified list).
The For-the-owner box (12) follows slice 1's box: what is built (counts from the build: files, lines, tests, example sentences of the contract that the harness passes, rule rows), the owner's answers (design section 2, rows 1 to 12, in the owner's words as far as the design records them), a table of the OPEN questions read from assembly/data/owner_questions.json with each question's recommended option and a link to its heading in the closing part (the writer of the closing part owns that file and the headings; build the anchor with the helper from common.py so the links cannot drift; a lint will check every link), what is NOT in the plan (the semantic layer, SQL, anything after step 8), the cut line and what the first part alone gives (the first part is a verified diagnosis for an additive metric), the biggest unverified items (taken from the closing part's data, not retyped), and WHAT THE LIVE RUN NEEDS FROM THE OWNER with a worked example: an API key supplied through the environment and never written to a file or the repository, a spend limit set in the provider's console (name the console section to look for and say that the wording of the console was not checked), the exact command line of T38 with example file names, what the owner records afterwards and where. State the base (slice 1 as merged on main) and that the copies of slice 1 files may need re-basing if slice 1 changes.
EXTRACTION SCRIPT TEST (do it once an assembled document exists; if none exists yet, build a throw-away document from the finished sections only, into ${P2}/work/assemble2/, with cat of sections/T00.md .. T37.md in order, no front matter): run the script from your part on it in a FRESH EMPTY directory, then compare the files it wrote with what ${P2}/tools/replay_plan.py's parser would write (the parse() function of that tool lists the file/patch/copy blocks; the latest block of a path wins) and with ${P2}/sandbox2/analyst-iv-diagnose for the project files; they must be byte-identical; report the numbers (files, patches, copies). The script must be plain bash or python3 with only the standard library and must say what it did. Include in the part the exact command to run it, with an example.
Keep numbers out of the templates ({{name}} marks). Return the result.`,
  { label: 'front', phase: 'Parts', schema: WRITTEN })

const closeP = () => agent(CONTEXT + '\n\n' + API + `

YOU ARE THE CLOSING-SECTIONS WRITER. You own ${P2}/assembly/parts_close.py, the templates ${P2}/assembly/templates/close-*.md and the data files ${P2}/assembly/data/owner_questions.json and ${P2}/assembly/data/*.schema notes. Make these parts, following the closing sections of slice 1's plan: 60-evidence (Verification evidence: what was run to establish the plan, with the number each produced: the gate (its pytest count and its checks), the per-task red runs and green runs, the example sentences passed, the mutation runs, the replays; the numbers come from the records and from an optional assembly/data/replay.json that the lead writes after each whole-plan replay ({date, tasks, blocks, files, patches, commands, fatal, soft_differences, suite_passed}); when that file is absent the part says in plain words that no whole-plan replay is recorded for this text), 61-mutation-table (per task: the changes tried, how many were refused by a test, which were not and why; from work/Tnn/mutations.json and the results; include totals computed by the generator), 62-review (only when assembly/data/review.json exists: the critique's findings, their triage and what was done; the file is written later by the lead; read ${P2}/wf-critique.js to learn the shape of a finding and define the schema you read in the module docstring; the part must say which findings were fixed, left on purpose, or refuted), 70-decisions (Decisions made while planning: the defaults the plan took where the design and contract are silent, from decisions.txt, the numbered items of section 14 and the deviations in the results; each with its reason and where it shows), 72-refinements (Refinements of the design spec: where the design or contract contradicted the real code of slice 1 or the build, and every amendment of section 14 that changes a committed sentence, one entry each, stating the committed text, the plan's text and the task that builds it), 80-not-verified (What is not verified: the global list: what no test or replay can show, harvested from the 'unverified' fields of the results, the review notes and work/final_report_notes.md; group, deduplicate, rank), 80-not-verified-tasks (per task: its own unverified items from its result record), 90-owner-questions (Decisions for the owner: EVERY open question for the owner recorded anywhere in work/final_report_notes.md (search for 'owner question' in any case), work/relay.md, the results' contract_changes and unverified fields and section 14: deduplicate them, give each a heading 'Q<n>. <question in plain words>', the options with what each costs or changes, the RECOMMENDED option with the reason, what the plan does meanwhile (the default it took and the task that builds it), and the tasks it affects. The questions the owner has already answered (design section 2, rows 1 to 12, and the choices recorded as decided in the notes) are listed as answered, not as open). Write the same questions to assembly/data/owner_questions.json in the schema of common.py, so that the owner box of the front part can link to them. Known owner questions you must find and cover (the list is NOT complete; harvest the rest): the contract's example count 164 versus 165; the looks phrase D19 versus D8; the D10 and D19 words not implemented (behaviour, within <segment>, install, cohort); the reader limits (60 segment values together; what the Word reader limits); the defaults for retention ages 1, 7 and 30 on a file with fewer ages; the installs floor decided on the printed percent; the new D19/D10 rule readings of the fix run (age written exactly once, a contrast entry makes a retention sentence, installs slots, provisional cells refuse 'distinguishable', wording must agree with the interval sign, D10 text trigger, looks slots); a segment column named (crossed) or (total); synonyms of 'distinguishable' that escape by design; lifecycle words free in retention-only sentences; the unbounded echo of a hostile cell in reader errors; the kind 'acts' not tied to action 'product_action'; the T29 marker rule; the players-file refusals; the cut-line product listing D1 to D19 as verified. Where a record gives a recommended answer use it; where none exists give yours with a reason, and mark it as the planner's recommendation.
Facts that must be stated plainly in 80-not-verified (derive each from the records and quote its source): no model was ever run against the plan's prompts and rules (T38 is the first live run); no real retention export was seen; the plan was replayed in parts on the scratch machine only; the number of whole-plan replays recorded for this text is read from assembly/data/replay.json.
Keep numbers out of the templates ({{name}} marks) and keep every part short enough to read: rank, group and link rather than dump. Return the result.`,
  { label: 'close', phase: 'Parts', schema: WRITTEN })

const t38P = () => agent(CONTEXT + '\n\n' + API + `

YOU ARE THE T38-AND-LINT WRITER. You own ${P2}/sections/T38.tpl.md, ${P2}/sections/T38.md and ${P2}/assembly/lint_document.py.
(1) THE T38 SECTION. T38 is the one manual task: the live run on the owner's machine with the owner's key. It has no section yet. Write it from its entry in ${P2}/final.json (read all its fields, writer_notes included) and from the 'Manual task T25' section of slice 1's plan (${MODEL1}, search for "Manual task T25") as the model of form. Heading: '## Manual task T38 — ...' (NOT '## Task T38': the replay tool's lint demands a commit block in every '## Task' section and T38 has none; read tools/replay_plan.py to see what it treats as a task, a step, a command and what it ignores, and make sure the section passes (with the environment of rule 7) python3 ${P2}/tools/replay_plan.py --only-lint on a document made of this section after the T37 section, and tools/check_sections.py). The commands the owner runs must be in fences that the replay does NOT execute (a bash fence is executed; a text fence whose first line starts with '$ ' is executed; use a fence form that is neither, and say so in a comment of the template). Content: what the run is for (the false-reject rates of the word classes and the drop rates per problem code are unmeasured until it is made), what the owner needs (a key in the environment, a spend limit in the provider's console: say which section of the console to look for and that its wording was not checked; the key is never written to a file or the repository, no key is ever in the cloud session), the bound (at most 6 calls of propose()), the exact command with example file names (analyst-iv-diagnose diagnose --header header.md --brief brief.md --breakdown breakdown.csv --changelog changelog.csv --players players.csv --retention retention.csv --model <name> --out out/, check it against the CLI of the sandbox: ${P2}/sandbox2/analyst-iv-diagnose/src/analyst_iv_diagnose/cli.py, and against the README), where the synthetic inputs come from (the case generators: tests/case/make_files.py and gen_retention.py: read how they are called), what to record (the exit status, the repair rounds, the sentences kept and dropped by problem code, the cost, the date and model name), how to write the result into the README by hand under the heading that the README really has ('What is not verified': check the file), what to do if the key or the limit is missing (stop and ask), what a bad result means (a new task with its own test, not an edit by hand), and the closing step named in final.json. Template or not: if the section has no embedded file, it can be plain text, then T38.tpl.md and T38.md are the same bytes, which is fine; say so in a comment only if embed.py needs it. Mark what the section cannot show: it was never run.
(2) THE DOCUMENT LINT ${P2}/assembly/lint_document.py (usage: python3 lint_document.py DOCUMENT.md; exit 0 or 1 with one line per problem). assemble.sh calls it as its fourth check. It must check, and ONLY this (the other checks exist): the front matter headings exist once each and in the order of the parts of assemble.sh (Goal, For the owner, Architecture, Tech stack, Environment, For the executor, Glossary and labels, Index of the tasks, How to review this plan) and the closing headings (Verification evidence, the mutation table, optionally the review, Decisions made while planning, Refinements of the design spec, What is not verified, Decisions for the owner); every task of final.json has exactly one section heading in task order, with the right id and title, and the index table row of each task links to a heading that exists; the step headings inside each task section follow the structure that the sections really have (learn it from the sections: do not invent one; report in your notes what it is); EVERY internal link '](#anchor)' resolves to a heading anchor (GitHub's slug rules, the helper is in common.py) and every relative file link resolves in the repository tree ${REPO} (links are relative to analyst-iv-diagnose/docs/plans/); no heading anchor is duplicated in a way that makes a link ambiguous; wording: no 'TODO', 'TBD', 'FIXME', 'XXX', no placeholder like <fill in>, no first-person singular outside quotations, no scratch or machine wording (the words sandbox, scratch, workspace, container, session as the planning machine's), and the plain-text patterns of ${P2}/tools/stale_terms.sh run over the prose parts (not the sections: they have their own check); every '{{' left over from a template is an error. Test it against: a document built from the finished sections plus hand-made stub parts (under ${P2}/work/assemble2/lint/), expecting PASS; and against five deliberate corruptions of that document (a missing heading, a duplicated task, a broken anchor, a broken relative link, a 'TODO'), expecting FAIL for each with a line that names it; show the outputs. Return the result.`,
  { label: 't38-lint', phase: 'Parts', schema: WRITTEN })

const parts = await parallel([frontP, closeP, t38P])
const [front, close, t38] = parts
if (!front || !close || !t38) throw new Error('a part writer failed: front=' + !!front + ' close=' + !!close + ' t38=' + !!t38)
log('parts written: front ' + front.parts_made.length + ', close ' + close.parts_made.length + ', t38/lint ' + t38.files_written.length)

// ---------------------------------------------------------------- Integrate
phase('Integrate')
const integrated = await agent(CONTEXT + `

YOU ARE THE INTEGRATOR. All parts are written: front ${JSON.stringify(front.files_written)}, closing ${JSON.stringify(close.files_written)}, T38 and lint ${JSON.stringify(t38.files_written)}. Their reports (read them): needs_from_lead front ${JSON.stringify(front.needs_from_lead)}; close ${JSON.stringify(close.needs_from_lead)}; t38/lint ${JSON.stringify(t38.needs_from_lead)}; notes front ${JSON.stringify(front.notes)}; close ${JSON.stringify(close.notes)}; t38/lint ${JSON.stringify(t38.notes)}.
You may now edit ANY file of ${P2}/assembly and ${P2}/assemble.sh and sections/T38.* (the part writers are done). Do this:
1. Set the environment of rule 7, then cd ${P2} && bash assemble.sh (it writes ONLY under ${P2}/assembly; never pass --repo). It takes several minutes (check_sections reads about 120,000 lines): run it in the background if your tool times out. Read every failure: fix it at the SOURCE (a template, a generator, lint_document.py, a part) and run it again until it exits 0. A failure caused by a task section (T00..T37) is NOT yours to fix: report it in unresolved with the exact line, and, if it blocks, stop.
2. Prove IDEMPOTENCE: run assemble.sh twice in a row; the sha256 of the built document must be equal (sort out any dependence on time, order or the cache of measured.json).
3. Prove the EXTRACTION SCRIPT of the For-the-executor part on the assembled document: copy the document to a scratch folder under ${P2}/work/assemble2/, run the script in a fresh empty directory, and check that every file/patch/copy block was written and that the project files equal ${P2}/sandbox2/analyst-iv-diagnose byte for byte (latest block of a path wins). Report the counts.
4. Run these on the built document: python3 tools/check_sections.py --latest-per-file <built>; python3 tools/replay_plan.py --only-lint <built>; python3 assembly/lint_document.py <built>; grep for scratch paths; the link check of the lint. Report each result.
5. READ the front matter and the closing sections of the built document from top to bottom (not the task sections) and fix what is wrong at the source: contradictions between parts, a number that disagrees with another part, a link that points at the wrong place, text that repeats a task section instead of linking it, a statement the records do not support.
Return the result; built_path is the document under ${P2}/assembly/installed/.`,
  { label: 'integrate', phase: 'Integrate', schema: INTEGRATED })
if (!integrated) throw new Error('integrator failed')
log('integrated: exit ' + integrated.assemble_exit + ', ' + integrated.lines + ' lines, idempotent ' + integrated.idempotent + ', unresolved ' + integrated.unresolved.length)

// ---------------------------------------------------------------- Verify
phase('Verify')
const READONLY = `
YOU ARE A VERIFIER: you change NOTHING under ${P2} except files in ${P2}/work/assemble2/verify/ (create it). You read the assembled document ${integrated.built_path} (its front matter and closing sections; the task sections are checked elsewhere), the generated parts ${P2}/assembly/generated/, the templates and generators under ${P2}/assembly/, and the records. The integrator reported: ${JSON.stringify(integrated)}. Be adversarial: try to show that a sentence is false, a number is not the one the records give, a link or command does not work, something the owner or executor needs is missing. Report only what you reproduced; give the exact text and the measurement. If you find nothing in an area, say what you checked. A finding that is wrong costs the repair agent time: check twice. Return findings (not fixes applied).`

const verifiers = await parallel([
  () => agent(CONTEXT + READONLY + `
LENS: NUMBERS AND CLAIMS. For EVERY number and every factual claim in the front matter (Goal, For the owner, Architecture, Tech stack, Index, How to review) and the closing sections: re-derive it yourself from the primary records (final.json, status/Tnn.result.json, work/Tnn/mutations.json, the sandbox tree, pytest --collect-only with PYTHONDONTWRITEBYTECODE=1, work/gate-L33.out for the last gate, the contract and design) and compare. Also: is every claim of 'verified' backed by a record that says so, and does each 'not verified' item still hold? Check the mutation table totals against the per-task files, the per-task test counts against a per-file collect, the example-sentence count against the rules data (tests/test_completeness.py pins it), the cut line and step counts against final.json.`,
    { label: 'verify:numbers', phase: 'Verify', schema: VERIFIED }),
  () => agent(CONTEXT + READONLY + `
LENS: THE OWNER READS IT. Read the front matter and the closing 'Decisions for the owner' as the owner would: a product analyst, fluent in data but not an engineer, who has to decide what to build, answer open questions and run the live task. Is it clear what is built and what is not, what the cut line gives, what each open question asks and what the recommended option costs? Is every unfamiliar word defined and linked at first use? Is every action the owner has to take given with a worked example that works as written (the T38 command, the key in the environment, the spend limit)? Check each example command against the real CLI (python -m analyst_iv_diagnose --help style checks through the sandbox venv are allowed when read-only; or read the code). Are the open questions consistent with the records (final_report_notes.md, relay.md, section 14)? Is any question the records raise missing? Is anything contradictory between the owner box, the glossary, the questions and the not-verified list? Are recommendations justified and honest about uncertainty?`,
    { label: 'verify:owner', phase: 'Verify', schema: VERIFIED }),
  () => agent(CONTEXT + READONLY + `
LENS: THE EXECUTOR AND THE STRUCTURE. Follow 'For the executor' and 'Environment' as an engineer who has only the document and a clone of the repository: could they start, extract, apply T00 and know what to do next, what to do when a red run is not red, a commit fails or the replay differs? Run the extraction script yourself on the built document in a fresh empty directory under ${P2}/work/assemble2/verify/ and compare with the sandbox (project files) and with the parse of tools/replay_plan.py; run it twice (idempotent?); run it with a missing argument and with a directory that is not empty (does it refuse?). Check the index table against final.json (every column), the links of the index to headings, the heading order, the T38 section as a manual task (is nothing of it executable by the replay? does it match the CLI and the README?), the lint's blind spots (write two or three corruptions of the built document into a copy and see whether lint_document.py and assemble.sh's checks catch them), and that assemble.sh refuses a part with a scratch path, a missing final newline and a missing part. Check that nothing was written to the repository ${REPO} (git status there must be clean and HEAD 0f35ba6).`,
    { label: 'verify:executor', phase: 'Verify', schema: VERIFIED }),
])
const allFindings = []
verifiers.forEach((v, i) => {
  if (!v) { log('verifier ' + i + ' failed'); return }
  v.findings.forEach(f => allFindings.push(Object.assign({ lens: v.lens }, f)))
})
log('verify: ' + allFindings.length + ' findings (' + allFindings.filter(f => f.severity === 'blocking').length + ' blocking)')

// ---------------------------------------------------------------- Repair
phase('Repair')
let repaired = null
if (allFindings.length) {
  repaired = await agent(CONTEXT + `

YOU ARE THE REPAIR AGENT. You may edit any file of ${P2}/assembly, ${P2}/assemble.sh and sections/T38.* (not T00..T37, not the sandbox, not final.json: a finding that needs those goes to not_fixed with the exact change the lead must make). Three verifiers reported these findings about the built document ${integrated.built_path}:
${JSON.stringify(allFindings)}
For each finding: REPRODUCE it first (run the measurement or read the text yourself); if you cannot reproduce it, put it in not_reproduced with what you saw. Fix the rest at the SOURCE (template, generator, lint, script) and never in the built document or the generated parts by hand. Where a finding reveals a class of defect (a number typed in a template, a link built by hand), search for the other members of the class and fix them too, and add the check to lint_document.py only if the check is cheap and would have caught it. After the fixes: ${ENVX} ; cd ${P2} && bash assemble.sh (twice, same sha256 required; never --repo), then check_sections --latest-per-file, replay_plan.py --only-lint and lint_document.py on the built document. Return the result.`,
    { label: 'repair', phase: 'Repair', schema: REPAIRED })
}

return {
  foundation: { files: foundation.files_written, notes: foundation.notes, unverified: foundation.unverified },
  front: { files: front.files_written, notes: front.notes, needs: front.needs_from_lead, unverified: front.unverified, checks: front.checks_run },
  close: { files: close.files_written, notes: close.notes, needs: close.needs_from_lead, unverified: close.unverified, checks: close.checks_run },
  t38: { files: t38.files_written, notes: t38.notes, needs: t38.needs_from_lead, unverified: t38.unverified, checks: t38.checks_run },
  integrated,
  findings: allFindings,
  verifier_not_checked: verifiers.map(v => v ? { lens: v.lens, not_checked: v.not_checked, checked: v.checked } : null),
  repaired,
}
