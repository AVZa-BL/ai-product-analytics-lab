export const meta = {
  name: 'analyst-iv-diagnose-design',
  description: "Design the slice 2 plan: three planners propose task splits inside the design's fixed build steps; three judges score them; one synthesizer merges them and writes and checks the module contract",
  phases: [
    { title: 'Outline', detail: 'three planners with different angles: steps as the spine, harness first, risk first' },
    { title: 'Judge', detail: 'three judges with different lenses score the outlines and name what must be kept, cut or reordered' },
    { title: 'Merge', detail: 'one synthesizer merges the outlines into the final task list (final.json), checked by script' },
    { title: 'Contract', detail: 'a second agent writes and checks the stub package of the interface contract from the task list' },
    { title: 'Verify', detail: 'a fresh agent tries to break the task list and the stubs: coverage by script, writer-readiness of the risky tasks' },
  ],
}

const SC = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad'
const P2 = `${SC}/plan2`
const REPO = '/home/user/ai-product-analytics-lab'
const DESIGN = `${REPO}/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-design.md`
const CONTRACT = `${REPO}/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md`
const CASE = `${REPO}/analyst-iv-diagnose/docs/design/case`
const SLICE1_PLAN = `${REPO}/analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md`
const DECISIONS = `${P2}/decisions.txt`
const TOOLS = `${P2}/tools`
const FINAL_PATH = `${P2}/final.json`
const NOTES = ['crosscheck', 'slice1-tree', 'contract-modules', 'oracle-reuse', 'conventions'].map(t => `${P2}/ground/${t}.md`)
const OWNER_ANSWERS = (args && args.ownerAnswers) ? args.ownerAnswers : 'none yet beyond decisions.txt'

const TASK = {
  type: 'object',
  properties: {
    id: { type: 'string', description: 'T00, T01, ...' },
    title: { type: 'string' },
    step: { type: 'integer', description: 'the build step of design section 12 this task belongs to (1 to 8); T00 belongs to step 1' },
    source_files: { type: 'array', items: { type: 'string' }, description: 'paths relative to the repository root (analyst-iv-diagnose/...) that this task creates' },
    test_files: { type: 'array', items: { type: 'string' }, description: 'paths relative to the repository root' },
    modifies_existing: { type: 'array', items: { type: 'string' }, description: 'files created by earlier tasks (or outside the project) that this task edits; keep short, a file edited by several tasks is re-quoted whole by each' },
    copies: {
      type: 'array',
      description: 'files taken from slice 1 (analyst-iv/...) and adapted by this task',
      items: {
        type: 'object',
        properties: {
          src: { type: 'string' },
          dest: { type: 'string' },
          form: { type: 'string', enum: ['copy', 'file'], description: 'copy = quoted as a short diff against the source; file = quoted whole with a header naming the source' },
          kept: { type: 'string', description: 'the definitions kept unchanged (the copy-drift test hashes them), or "none"' },
        },
        required: ['src', 'dest', 'form', 'kept'],
      },
    },
    depends_on: { type: 'array', items: { type: 'string' } },
    contract_refs: { type: 'array', items: { type: 'string' }, description: 'sections of the contract and the design, for example contract 4.3, contract 8.3 D13, design 9' },
    assertions: { type: 'array', items: { type: 'string' }, description: 'which "Assertions on the case" of design section 12 this task makes true, and which rows of the contract it passes' },
    behaviours_guarded: { type: 'array', items: { type: 'string' }, description: 'one line per test or parametrized family: the behaviour it guards and what would be missed without it' },
    demo: { type: 'string', description: 'what can be run or seen when this task is done' },
    risk: { type: 'string', enum: ['low', 'medium', 'high'] },
    risk_note: { type: 'string' },
    est_source_lines: { type: 'integer' },
    est_test_lines: { type: 'integer' },
  },
  required: ['id', 'title', 'step', 'source_files', 'test_files', 'modifies_existing', 'copies', 'depends_on', 'contract_refs', 'assertions', 'behaviours_guarded', 'demo', 'risk', 'risk_note', 'est_source_lines', 'est_test_lines'],
}

const OUTLINE = {
  type: 'object',
  properties: {
    angle: { type: 'string' },
    rationale: { type: 'string' },
    tasks: { type: 'array', items: TASK },
    first_runnable_task: { type: 'string', description: 'id of the first task after which a command runs end to end on the case' },
    first_task_with_model_layer: { type: 'string', description: 'id of the first task after which the offline end-to-end run with a hand-written replay works' },
    earliest_evidence_design_works: { type: 'string' },
    weaknesses: { type: 'array', items: { type: 'string' } },
    open_questions: { type: 'array', items: { type: 'string' } },
  },
  required: ['angle', 'rationale', 'tasks', 'first_runnable_task', 'first_task_with_model_layer', 'earliest_evidence_design_works', 'weaknesses', 'open_questions'],
}

const FINAL = {
  type: 'object',
  properties: {
    header: {
      type: 'object',
      properties: {
        goal: { type: 'string' },
        architecture: { type: 'string', description: 'two or three sentences' },
        tech_stack: { type: 'string' },
        run_from: { type: 'string', description: 'directory and exact commands to create the environment and run tests, as used by every task' },
      },
      required: ['goal', 'architecture', 'tech_stack', 'run_from'],
    },
    tasks: {
      type: 'array',
      items: {
        type: 'object',
        properties: Object.assign({}, TASK.properties, {
          layer: { type: 'integer', description: '0 = scaffold; tasks of one layer touch disjoint files and may be built in parallel; steps 5 to 7 are one after another' },
          cut: { type: 'string', enum: ['before', 'after'], description: 'before = a task of build steps 1 to 4 (the cut line); after = steps 5 to 8' },
          writer_notes: { type: 'string', description: 'what the section writer must know that the contract does not say' },
        }),
        required: TASK.required.concat(['layer', 'cut', 'writer_notes']),
      },
    },
    decisions: {
      type: 'array',
      items: {
        type: 'object',
        properties: { topic: { type: 'string' }, choice: { type: 'string' }, why: { type: 'string' }, rejected: { type: 'string' } },
        required: ['topic', 'choice', 'why', 'rejected'],
      },
    },
    spec_refinements: {
      type: 'array',
      description: 'places where the plan sharpens or deviates from the committed design or contract',
      items: {
        type: 'object',
        properties: { spec_text: { type: 'string' }, issue: { type: 'string' }, plan_wording: { type: 'string' }, needs_user_decision: { type: 'boolean' } },
        required: ['spec_text', 'issue', 'plan_wording', 'needs_user_decision'],
      },
    },
    user_decisions: {
      type: 'array',
      description: 'questions only the owner can answer; each ready to be put to the owner as a multiple-choice question; keep the list short and real',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string', description: 'Q1, Q2, ...' },
          question: { type: 'string', description: 'one plain question, ending with a question mark' },
          why_it_matters: { type: 'string' },
          options: {
            type: 'array',
            description: '2 to 4 mutually exclusive options',
            items: {
              type: 'object',
              properties: { label: { type: 'string' }, consequence: { type: 'string' } },
              required: ['label', 'consequence'],
            },
          },
          recommended: { type: 'string', description: 'label of the option you recommend, which the plan assumes until the owner answers' },
          reason: { type: 'string' },
          tasks_affected: { type: 'array', items: { type: 'string' } },
        },
        required: ['id', 'question', 'why_it_matters', 'options', 'recommended', 'reason', 'tasks_affected'],
      },
    },
    outline_scores: { type: 'string', description: 'how the three outlines scored against the criteria, in a few lines' },
    coverage_table: { type: 'string', description: 'path of a file that maps every contract section 2 to 10 and every design section 5 to 13 requirement to the task that builds it' },
    checker_output: { type: 'string', description: 'the last output of check_final.py on final.json (it must end with 0 errors)' },
  },
  required: ['header', 'tasks', 'decisions', 'spec_refinements', 'user_decisions', 'outline_scores', 'coverage_table', 'checker_output'],
}

// What the merge agent returns: the file holds every field of every entry (FINAL); the return value holds the summary only,
// so that one tool call does not have to carry some 30,000 tokens of entries.
const FINAL_RETURN = {
  type: 'object',
  properties: {
    header: FINAL.properties.header,
    tasks: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string' },
          title: { type: 'string' },
          step: { type: 'integer' },
          layer: { type: 'integer' },
          cut: { type: 'string', enum: ['before', 'after'] },
          risk: { type: 'string', enum: ['low', 'medium', 'high'] },
          depends_on: { type: 'array', items: { type: 'string' } },
          source_files: { type: 'array', items: { type: 'string' } },
          copy_dests: { type: 'array', items: { type: 'string' }, description: 'the dest of each copy of the task' },
          est_source_lines: { type: 'integer' },
        },
        required: ['id', 'title', 'step', 'layer', 'cut', 'risk', 'depends_on', 'source_files', 'copy_dests', 'est_source_lines'],
      },
    },
    decisions: FINAL.properties.decisions,
    spec_refinements: FINAL.properties.spec_refinements,
    user_decisions: FINAL.properties.user_decisions,
    outline_scores: FINAL.properties.outline_scores,
    coverage_table: FINAL.properties.coverage_table,
    checker_output: FINAL.properties.checker_output,
  },
  required: ['header', 'tasks', 'decisions', 'spec_refinements', 'user_decisions', 'outline_scores', 'coverage_table', 'checker_output'],
}

const CONTRACTED = {
  type: 'object',
  properties: {
    contract_dir: { type: 'string', description: 'absolute path of the directory holding the checked stub package' },
    contract_checks: { type: 'string', description: 'the exact commands you ran on the stubs and their output summary' },
    modules: { type: 'array', items: { type: 'string' }, description: 'every stub module, path relative to src/analyst_iv_diagnose' },
    task_list_corrections: { type: 'array', items: { type: 'string' }, description: 'changes you made to final.json so that it agrees with the stubs (a path, a module name), each with why' },
    problems: { type: 'array', items: { type: 'string' }, description: 'anything you could not make consistent' },
  },
  required: ['contract_dir', 'contract_checks', 'modules', 'task_list_corrections', 'problems'],
}

const VERIFIED = {
  type: 'object',
  properties: {
    commands_run: { type: 'array', items: { type: 'string' } },
    coverage_gaps: { type: 'array', items: { type: 'string' }, description: 'ids, rows, families, blockers, checks or actions of the contract and assertions of design section 12 that no task names' },
    defects: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          severity: { type: 'string', enum: ['blocker', 'major', 'minor'] },
          where: { type: 'string', description: 'task id, stub module or file' },
          problem: { type: 'string' },
          fix: { type: 'string' },
        },
        required: ['severity', 'where', 'problem', 'fix'],
      },
    },
    ready_for_build: { type: 'boolean', description: 'true only when no blocker remains and the first three tasks and the three riskiest could be built from their entries' },
  },
  required: ['commands_run', 'coverage_gaps', 'defects', 'ready_for_build'],
}

const JUDGED = {
  type: 'object',
  properties: {
    lens: { type: 'string' },
    scores: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          angle: { type: 'string' },
          coverage: { type: 'integer', description: '1 to 5: every requirement of the contract and design has a named task' },
          early_evidence: { type: 'integer', description: '1 to 5: how early the design is shown to work on the generated case' },
          risk_first: { type: 'integer', description: '1 to 5: the riskiest unknowns retired first' },
          minimalism: { type: 'integer', description: '1 to 5: fewest files and tests that still guard every behaviour' },
          reviewability: { type: 'integer', description: '1 to 5: each task reviewable alone and ends green' },
          parallel_safety: { type: 'integer', description: '1 to 5: tasks of one layer touch disjoint files; shared files edited by few tasks' },
          comment: { type: 'string' },
        },
        required: ['angle', 'coverage', 'early_evidence', 'risk_first', 'minimalism', 'reviewability', 'parallel_safety', 'comment'],
      },
    },
    must_keep: { type: 'array', items: { type: 'string' } },
    cut_or_merge: { type: 'array', items: { type: 'string' } },
    dependency_problems: { type: 'array', items: { type: 'string' } },
    missing_requirements: { type: 'array', items: { type: 'string' } },
    advice: { type: 'string', description: 'how you would order and shape the final task list, in five to ten lines' },
  },
  required: ['lens', 'scores', 'must_keep', 'cut_or_merge', 'dependency_problems', 'missing_requirements', 'advice'],
}

const JUDGES = [
  { key: 'coverage-and-risk', brief: 'Be the spec auditor. For every rule row of contract 8 (58 rows, 165 examples), every family of contract 3.4, every check of contract 6, every blocker of 9.5, every action of 9.3, each step assertion of design section 12 and each default of design section 16, find the task that covers it in each outline, and list what no outline covers. Judge how early each outline retires the biggest unknowns: the copied verifier engine on the typed sentence, the onset and relation arithmetic, the gate, the free-text action, the retention headline, the live-run unknowns.' },
  { key: 'minimalism-and-review', brief: 'Be the CLAUDE.md reviewer. Apply the repository rules: every test, helper, option, CI job and document must earn its place; one parametrized test beats copies. Judge each outline for waste (throwaway stubs, files that could be one, tasks that only carry another) and for reviewability (can the owner review each task alone in minutes, does each end green with one commit; is any task more than about 1,500 lines of quoted code). Judge the choice of form for each copy (copy plus a short diff, or a whole file) by the size of the diff. Name tasks to merge, split or cut.' },
  { key: 'dependencies-and-parallelism', brief: 'Be the build engineer. For each outline trace the dependency order of modules and files: find any task that needs something a later task creates, cycles, shared files (pyproject.toml, __init__.py files, conftest.py, computed_table.py, gates.py, report.py, cli.py, diagnose.py, README) edited by many tasks, and tasks whose tests cannot run before their dependencies exist. Remember the build runs at most two writers at a time and that steps 5 to 7 edit the same shared files and are built one after another. Judge the critical path and where an extra layer or an earlier shared-file task would remove conflicts.' },
]

const ANGLES = [
  {
    key: 'spine',
    brief: 'Steps as the spine. Design section 12 fixes eight steps in order and the cut line after step 4: keep them exactly, and inside each step split the work by module so that each task is one reviewable unit that ends green with the step\'s command still working. Say honestly where a step\'s assertions on the case can only be proved by its last task.',
  },
  {
    key: 'harness-first',
    brief: 'Harness first. Inside the fixed steps, put the acceptance harness of the verifier as early as the model layer allows: the typed sentence, the ledger of the case built by code, the fixture recipes and one parametrized test that runs the contract\'s example sentences through the six checks, so that every later rule task only adds the rows (and word lists) it implements and the harness itself is reviewed once. Name which tasks add which rows and how the count of passing examples grows task by task (66, 29, 5 and 65 sentences belong to steps 4, 5, 6 and 7 in the design).',
  },
  {
    key: 'risk-first',
    brief: 'Risk first. Inside the fixed steps, order tasks to retire the biggest uncertainties earliest: the copied verifier engine and the figure scanner on the new typed sentence (the copies are the largest block of work and the likeliest source of surprises), the onset rule and the arithmetic of the relations, the gate and the free-text action, and the retention headline. Say what the earliest evidence is that the whole design works on the generated case, and what you would run first.',
  },
]

const RULES = `Fixed rules for any plan:
- Read ${DECISIONS} first: it binds you. The specification is the committed design ${DESIGN} (its section 12 fixes the eight build steps, their order and the cut line after step 4; the owner approved them, so every task belongs to exactly one step, steps keep their order, and no task moves across the cut line) and the contract ${CONTRACT}; the case generator is ${CASE}.
- Ground notes, written by readers who ran the real code (trust them over the design where they differ, and say so): ${NOTES.join(', ')}. List a note's sections with grep -n '^## ' first and read the headline sections and the sections on conflicts, gaps, owner questions, constraints and risks in full; read evidence sections only where you need an exact fact. The cross-check (crosscheck.md) is the place where the notes were reconciled and where its constraints and owner questions are listed.
- The plan has the form of slice 1's plan (${SLICE1_PLAN}; the notes conventions.md and slice1-tree.md say what to copy). A task is one reviewable unit: six steps (tests, red run, code, green run, evidence, commit); it ends with its tests green, ruff clean and one commit. T00 is the scaffold (no red run); the last task is manual (a live run needs a key that this environment does not have): its title begins with "Live run (manual)", it is the only manual task, and it has no FILE, COPY or PATCH block and no commit of its own that a machine can replay (slice 1's plan has the model: its section "Manual task T25").
- Files copied from slice 1 are quoted by the new copy marker (a short diff against the slice 1 file) or, when the adapted file is mostly new, as a whole file whose header names the slice 1 file and the definitions it keeps; the copy-drift test hashes those definitions. The tests of a copy are copied and adapted the same way.
- Tasks built in parallel touch disjoint files. A file created once and edited by later tasks (computed_table.py, gates.py, report.py, cli.py, diagnose.py, README.md) is re-quoted whole by each task that edits it (the last quote wins), so keep that list short and say for each such file which tasks edit it. Shared files that every task needs (pyproject.toml, __init__.py files, conftest.py) are created once in the scaffold.
- The model is never called for real: fakes and hand-written replays in tests; the README says which each one is. No network except installing packages; no key.
- The finished plan is replayed mechanically in a fresh copy of the base repository (${P2}/base): every quoted file written, every quoted patch applied, every quoted copy made, every quoted command run offline, outputs compared, git status clean at the end. So every task must be expressible as files, copies, patches and commands whose output is stable.
- The repository rules in CLAUDE.md apply: every test, helper, option, CI job and document must earn its place; one parametrized test beats several copies; show evidence for a cut.
- Owner answers since the decisions file: ${OWNER_ANSWERS}.`

phase('Outline')
const outlines = (await parallel(ANGLES.map(a => () =>
  agent(`You are planner "${a.key}", one of three independent planners for the slice 2 implementation plan. You produce an OUTLINE of ordered tasks, not code and not full steps.

${RULES}

Your angle: ${a.brief}

Scope: everything of design section 12, steps 1 to 8 (about 32 tasks: 6, 3, 2, 8, 5, 2, 4 and 2 per step is the design's estimate, not a rule; aim for 28 to 40). The split into tasks is yours: say for each file whether a task creates it, copies it (and in which form) or edits it. For each task list the behaviours its tests guard, one line each, with what would be missed without it; list which assertions on the case of design section 12 it makes true; estimate its source and test lines (the sum must be close to design section 13: 10,100 to 11,200 source lines, 2,750 to 3,350 collected tests). Say how many of the contract's 165 example sentences pass after each task.

You may read the repository and the base tree and use scratch under ${P2}/outline-${a.key}/ (read-only elsewhere; never write in ${REPO}, ${P2}/base or ${P2}/sandbox). Return the outline.`,
    { label: `outline:${a.key}`, phase: 'Outline', schema: OUTLINE })
))).filter(Boolean)

log(`${outlines.length}/${ANGLES.length} outlines returned: ${outlines.map(o => `${o.angle}=${o.tasks.length} tasks`).join(', ')}`)

phase('Judge')
const judged = (await parallel(JUDGES.map(j => () =>
  agent(`You are judge "${j.key}" on a panel of three. Three independent planners produced outlines for the slice 2 implementation plan (below). Score each outline from 1 to 5 on the six criteria, from your lens only, and say what the final plan must keep, cut or reorder. Be specific and cite task ids. Do not average the outlines into mush and do not pick a winner for the sake of it: a weak outline can contain the one task the others miss.

${RULES}

Your lens: ${j.brief}

You may read the repository, the base tree and the notes; scratch work under ${P2}/judge-${j.key}/.

The three outlines:
${JSON.stringify(outlines, null, 1)}`,
    { label: `judge:${j.key}`, phase: 'Judge', schema: JUDGED })
))).filter(Boolean)
log(`${judged.length}/${JUDGES.length} judges returned`)

phase('Merge')
const final = await agent(`You are the synthesizer. Three planners produced outlines for the slice 2 plan (below). Score them, then produce the FINAL task list.

${RULES}

Scoring criteria, in this order: (1) every requirement of the contract (sections 2 to 10) and of the design (sections 5 to 13) is covered by a named task: write ${P2}/coverage.md as a table that maps each contract section and each rule row, family, check, blocker and action to its task, and each step assertion of design section 12 to the task that makes it true, and check it by script (a Python script that parses the headings and rule ids from the contract and fails on an unmapped one); (2) the earliest evidence that the design works on the generated case; (3) the riskiest unknowns are retired first; (4) minimalism: fewest files and tests that still guard every behaviour; (5) each task is reviewable alone and ends green; (6) tasks of one layer touch disjoint files. Take the best ordering and graft in the strongest tasks of the others.

Where the ground notes show that the design or contract is wrong, vague or unenforceable, write it under spec_refinements with the exact plan wording, and mark needs_user_decision true only if the change alters what the owner was promised. Put every question that only the owner can answer under user_decisions as a structured multiple-choice question with a recommended option; the plan is written assuming the recommended option. The cross-check's three owner questions are settled in decisions.txt (the section on the cross-check): the first is no question any more (it follows the owner's answer in slice 1); the other two stay as questions whose recommended option is the assumed one. Add a question only when it is the owner's to answer and nothing in the notes or the decisions settles it. Keep the list short; engineering choices are decisions, not questions.

Every task entry is the brief of one section writer who sees nothing else but this entry, the contract and the notes: make source_files, test_files, copies (with the form and the kept definitions), modifies_existing, depends_on, contract_refs, assertions, behaviours_guarded and writer_notes complete and exact (paths, module names, which rows and word lists the task adds, how many of the 165 example sentences pass after it). Module names must match the layout of the note contract-modules.md, corrected where the notes disagree; a writer-notes line says where a decision of yours departs from a note. A later agent writes the stub package from your list, so every module has to be named in source_files.

Write the FULL final plan structure as one JSON object to ${FINAL_PATH} with Python's json module (its shape, which every task entry must follow field by field: ${JSON.stringify(FINAL)}; contract_dir and contract_checks are added later by another agent), read it back, and run the checker until it reports no error: python3 ${TOOLS}/check_final.py ${FINAL_PATH} (its docstring says what it checks: unique ids T00, T01, ..., dependencies that point to lower layers, files created once, edits of files created in a lower layer by a dependency, disjoint files within a layer, the cut line between layers, steps 5 to 8 one after another, sizes). Fix the task list, not the checker. Layers: a task's layer is its order of construction: layer 0 the scaffold T00; tasks of one layer touch disjoint files; steps 5, 6, 7 and 8 are each their own layers one after another; every task of steps 1 to 4 is in a lower layer than every task of steps 5 to 8. What you return is the summary of that file: header, decisions, spec_refinements, user_decisions, outline_scores, coverage_table and checker_output exactly as in the file, and for each task only id, title, step, layer, cut, risk, depends_on, source_files, copy_dests (the dest of each of its copies) and est_source_lines; the full entries stay in the file, where the next agents read them. The text of decisions, spec_refinements and user_decisions is printed in the plan for the owner: write it in plain words, with no label of decisions.txt or of the cross-check (such as KN3, CX5, CR2, OQ1, RK6).

The three outlines:
${JSON.stringify(outlines, null, 1)}

The judges' reports (use them, but you decide, and where you overrule a judge say why in outline_scores):
${JSON.stringify(judged, null, 1)}`,
  { label: 'merge', phase: 'Merge', schema: FINAL_RETURN })

phase('Contract')
const contracted = await agent(`You are the contract writer. The task list is final: read ${FINAL_PATH} (python3 -c "import json; d=json.load(open('${FINAL_PATH}')); print(len(d['tasks'])); [print(t['id'], t['layer'], t['step'], t['title'], t['source_files']) for t in d['tasks']]"), the decisions in ${DECISIONS}, the design ${DESIGN}, the contract ${CONTRACT} and the notes ${NOTES.join(', ')} (contract-modules.md first).

Do not start from nothing: the contract-modules reader wrote and checked a typed skeleton of the whole package, ${P2}/ground/contract-modules/exhibits/skeleton/analyst_iv_diagnose/ (37 files; its check is ${P2}/ground/contract-modules/exhibits/check_skeleton.py; read the part of the note contract-modules.md that describes it first). Copy it into the stub package, apply the two corrections of the cross-check (compute_gates takes no typed checks and reads the check entries; quotes.py keeps quote_in, _normalise, object_schema, TEXT_SCHEMA and MIN_QUOTE_CHARS and not scrubbed or sentences_holding), then make it agree with the task list (a module name or a path that differs, a module the list adds or drops) and with decisions.txt, keeping its signatures wherever they agree with the contract.

The package at ${P2}/contract/src/analyst_iv_diagnose/ has, for every module named in the tasks' source_files under analyst-iv-diagnose/src/analyst_iv_diagnose/ (and every package __init__.py): public classes (frozen dataclasses with every field and type), public function signatures with one-line docstrings, exception classes, constants such as rule ids, closed lists as tuples, and bodies that raise NotImplementedError. Also write ${P2}/contract/CONTRACT.md covering what code cannot say: the command line and exit codes, the JSON schemas the model is asked for, the typed sentence (contract 7.1: fourteen fields), the report layout, file formats, the replay file format, the exact refusal messages. Every name that the contract or the design fixes keeps its exact spelling. Imports from analyst_iv (the nine modules of the design) are real imports, checked by mypy; the copies are stubbed with the signatures they will have (read the slice 1 originals in ${P2}/sandbox/analyst-iv/src/analyst_iv/ for what a copy keeps).

Use slice 1's checks as the model (${SC}/plan/contract/check_contract.py, flow_check.py, mypy.ini, pyproject.toml, CONTRACT.md: copy and adapt them to analyst_iv_diagnose into ${P2}/contract/) and CHECK the stubs as running code in ${P2}/contract-venv (analyst_iv is installed there; Referee is not): python -m compileall, ruff check and ruff format --check (line length 100, rules E, F, I, B, UP), importing every module with referee, numpy, scipy, yaml and anthropic set to None in sys.modules, resolving every annotation of every public name, mypy --strict on the stubs together with a typed sketch of the pipeline built only from the stubs (so that the output of each stage is proven to be accepted by the next one), and a cycle check of the imports. Fix the stubs until all pass.

Then put the result into the task list: with Python, load ${FINAL_PATH}, set "contract_dir" and "contract_checks" (the exact commands you ran and a summary of their output), correct a path or a module name where the stubs and the list disagree (and say which in task_list_corrections; do not change layers, dependencies or the scope of a task), write it back and run: python3 ${TOOLS}/check_final.py ${FINAL_PATH} --contract (it must report no error). If the task list itself is wrong (a module that no task creates, a dependency cycle between modules), do not patch around it: put it under problems.

The final task list, for orientation: ${JSON.stringify(final.tasks.map(t => ({ id: t.id, title: t.title, step: t.step, layer: t.layer, source_files: t.source_files, copies: t.copy_dests })))}`,
  { label: 'contract', phase: 'Contract', schema: CONTRACTED })

phase('Verify')
const verified = await agent(`You are the verifier. You did not write the task list ${FINAL_PATH}, the coverage table ${P2}/coverage.md or the stub package ${P2}/contract/; your job is to find what is wrong with them before sixty writer-hours are spent building from them. Do not trust a claim of theirs that you have not re-run.

1. Re-run every check yourself: python3 ${TOOLS}/check_final.py ${FINAL_PATH} --contract ; and on the stubs in ${P2}/contract with ${P2}/contract-venv: compileall, ruff check, ruff format --check, the import check with referee, numpy, scipy, yaml and anthropic blocked, mypy --strict (their scripts are in ${P2}/contract/).
2. Coverage, by a script of your own that parses the committed contract ${CONTRACT} and design ${DESIGN} (not coverage.md): list every rule id of contract 8 (the 58 rows with their 165 example sentences), every entry family of 3.4 (18), every check of contract 6 (six), every blocker of 9.5 (23), every action of 9.3, every D-rule (D1 to D19), every "Assertions on the case" item of design section 12 and every default of design section 16, and look each up in final.json (contract_refs, assertions, behaviours_guarded, writer_notes, source_files) and in coverage.md; report what no task names. Also check that the number of example sentences the tasks say pass after each task is consistent (they must add up to 165 by the last task of step 7; design section 12 splits them 66, 29, 5 and 65 for steps 4 to 7, and the ground note contract-modules (H02) and the cross-check may record a correction of that split, which the task list then follows and states).
3. Writer-readiness: take T00, T01, the first task that copies a file and the three tasks with risk high; read each entry as a writer who sees only the entry, the contract and the notes. Could you start? Is the scope exact (which rows, which word lists, which files), is a hidden dependency missing (a function the task needs from a module that a later task creates), are two tasks told to edit the same function?
4. Look for the mistakes that cost most when found late: a copied file whose slice 1 source is not what the entry says (open the file and its imports), a module that would import from a module of a later layer, a test file that two tasks create, a CI or README edit that no task owns, the cut line (after step 4) in the wrong place, the copy-drift test that no task owns, the independence test that no task owns, the case files' move to tests/ (design step 1) that no task owns, and any of the 37 files of the layout in the cross-check (its constraint on the layout) that no task creates or that two tasks create.
Write nothing in ${REPO}. You may write scratch under ${P2}/verify/. Return the defects with a fix for each; ready_for_build is true only if there is no blocker.`,
  { label: 'verify', phase: 'Verify', schema: VERIFIED })

return { judges: judged.map(j => ({ lens: j.lens, scores: j.scores, missing_requirements: j.missing_requirements, dependency_problems: j.dependency_problems })), outlines: outlines.map(o => ({ angle: o.angle, tasks: o.tasks.length, first_runnable_task: o.first_runnable_task, first_task_with_model_layer: o.first_task_with_model_layer, weaknesses: o.weaknesses, open_questions: o.open_questions })), final: { header: final.header, tasks: final.tasks.map(t => ({ id: t.id, title: t.title, step: t.step, layer: t.layer, cut: t.cut, risk: t.risk, depends_on: t.depends_on, est_source_lines: t.est_source_lines, copies: t.copy_dests.length })), decisions: final.decisions, spec_refinements: final.spec_refinements, user_decisions: final.user_decisions, outline_scores: final.outline_scores, checker_output: final.checker_output }, contracted, verified }
