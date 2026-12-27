export const meta = {
  name: 'step5-prose',
  description: 'Rewrite the history wording in the Step 5 evidence text of finished plan tasks as present-tense evidence (template and section together), then verify each task with two independent agents and repair once',
  phases: [
    { title: 'Edit', detail: 'one editor per task takes out the story of how the list of changes and the tests came to be and keeps the evidence' },
    { title: 'Verify', detail: 'two independent verifiers per task: fidelity (nothing lost, nothing invented) and reader (no history left, nothing dangling)' },
    { title: 'Repair', detail: 'a repairer for each task that a verifier found issues with, then both verifiers again' },
  ],
}

const SC = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad'
const P2 = `${SC}/plan2`
const TOOL = `${P2}/work/step5/tool.py`
const BACKUP = `${P2}/work/patches/step5-backup`
const DEFAULT_TASKS = ['T04', 'T05', 'T06', 'T07', 'T08', 'T10', 'T11', 'T13', 'T00', 'T02', 'T03', 'T09', 'T01']
const TASKS = (args && Array.isArray(args.tasks) && args.tasks.length) ? args.tasks : DEFAULT_TASKS

const CONTEXT = [
  'CONTEXT. The implementation plan for the Python package analyst-iv-diagnose is one Markdown document, read by people who have the repository, the committed design and contract, and the plan itself. Its code blocks are replayed mechanically. Its PROSE has to say what is true of the project, not how the plan was made.',
  'Each task section of the plan ends with "### Step 5, evidence (a record, not a step)". After the line @@MUTATIONS@@ of the task\'s template ' + P2 + '/sections/Tnn.tpl.md (in the expanded section ' + P2 + '/sections/Tnn.md: after the paragraph that the line expands to, which gives the counts) comes the EVIDENCE TEXT: one or more one-line paragraphs about hand-made changes to the task\'s code ("changes": each breaks the code in one small way, and a test "refuses" a change if it fails with it). The tests are held against those changes.',
  'The evidence text holds two kinds of sentence.',
  ' A. FACTS ABOUT THE PROJECT AS IT IS: the kinds of change that are tried (the long list that begins "The changes are to ..."); each change that no test refuses, with the reason; each test, row, assertion or line that is NOT in the task because every change it refuses is refused by another one, with that evidence (the project\'s rule is "show evidence for a cut"); counts of the final state and the exceptions to them; what a check does not see (for example a line tracer does not see which way a branch went).',
  ' B. HISTORY: how the list of changes and the tests came to be, grew, shrank, were run again, tuned or counted in stages. Typical words: "on the first run", "at first", "then", "after the list was whole", "before the cuts", "were added", "was tuned until it was refused", "in two passes", "the list was run again", "the first version of the tests", "now" when it contrasts with an earlier state; the counts of intermediate states ("the first 159 changes were tried on 211 rows: 157 were refused"); and any word about who or what made the plan ("the machine that built the plan"). Nobody who reads the plan needs this and some of it is not true of the project.',
].join('\n')

const RULES = [
  'THE RULES OF THE REWRITE (the editor follows them; the verifiers hold the editor to them):',
  '1. Keep every sentence of kind A, as a statement about the project as it is now. A cut stays as evidence: say which tests, rows or assertions are not in the task and why every change they refused is still refused (the words that carry this evidence stay). A bare "was cut as redundant: ..." that states what is absent and why is kind A, not history, if it says nothing of when or in what order.',
  '2. Remove kind B. Where one sentence holds both, keep the evidence and put it as a statement about now ("a row of the test of values outside a set refuses it"), and drop the story ("a row added ... now refuses it"). A count of an intermediate state is dropped, not reworded; a count of the final state stays exactly as it is.',
  '3. NO NEW FACT. Do not add a number, a name in backticks, a reason, a causal link, a scope or a claim that the old text does not hold. Every digit-number of the new text must occur in the old text. A changed meaning counts as a new fact. You may join, shorten or reorder words so that a sentence reads well; you may not add information.',
  '4. The kinds list ("The changes are to ...", and its sentences about what no test refused) stays WORD FOR WORD unless a sentence in it is history. Do not shorten it to meet a word limit; the limit of the writer rule does not apply to this text.',
  '5. Do not make the text longer than it is. Same plain words, same style, one line per paragraph, one blank line between paragraphs, no new headings, no list marks, no dashes that the old text did not use.',
  '6. Change nothing outside the evidence text: not the generated paragraph, not the headings, not any fenced block or marker, not any other section or file.',
  'EXAMPLE 1 (from task T10). Before: "One change was refused by no test at first, the reading of the gates before the withholding, because the case has no dimension whose entries a failed check withholds and that has a blocker of its own; the first test now records the ledger that the gates are handed and finds Android\'s share withheld in it." After: "The reading of the gates before the withholding is refused by the first test, which records the ledger that the gates are handed and finds Android\'s share withheld in it (the case has no dimension whose entries a failed check withholds and that has a blocker of its own)."',
  'EXAMPLE 2 (T10). Before: "Two cuts were made, both from the test of the runs that stop for answers: the row of a missing header key, which ... , and the row of a window of eight days, which is the row with no breakdown with a file more. With both cut the list was run again in full and every change that had been refused still was." After: "Two rows of the test of the runs that stop for answers are not in the task: the row of a missing header key, which ... , and the row of a window of eight days, which is the row with no breakdown with a file more; every change of the list is refused without them."',
  'EXAMPLE 3 (T04). Before: "Before the cuts the two files held 40 tests and 211 rows, and the first 159 changes were tried on them: 157 were refused, and the two that were not were the equivalent change above and a kind that may be anything that starts with `on`, which a row added to the test of values outside a set now refuses." After: "A kind that may be anything that starts with `on` is refused by a row of the test of values outside a set." (The equivalent change is already said above; the numbers 40, 211, 159 and 157 described an intermediate state and are dropped.)',
].join('\n')

const TOOLS = [
  'THE TOOL. The only way to change the text is  python3 ' + TOOL + '  (it keeps the template and the section in step and saves the originals in ' + BACKUP + '/ the first time it writes):',
  '- show Tnn: prints the evidence text as it is now.',
  '- edit Tnn EDITS: EDITS is a text file of edit blocks, each of the form',
  '<<<<<<< OLD',
  'text copied exactly from the output of show (it must occur exactly once in the evidence text as it is when the block is applied; a fragment of a sentence is enough, a whole sentence including the space after it is how a sentence is deleted)',
  '=======',
  'the text that replaces it (may be empty: nothing between the ======= line and the >>>>>>> NEW line)',
  '>>>>>>> NEW',
  '  The blocks are applied in the order written, each to the result of the one before. The tool refuses a block whose old text is not found exactly once, a result with a double space or a line break inside a paragraph, and any text outside the blocks. Write the EDITS file with the Write tool (no escaping is needed).',
  '- check Tnn: compares the text now with the saved original and prints a word diff, the numbers and the names in backticks that were added or are gone, the history phrases that are left, clause fragments that an edit left behind (a sentence that ends in "and." or "the;"), and whether anything outside the evidence text differs. A line that says PROBLEM is to be fixed. (A number that is gone is not a problem if it described an intermediate state.)',
  '- restore Tnn: puts the saved originals back (only if you must start again).',
  'You may write only: ' + P2 + '/work/step5/Tnn.edits*.txt (your edit files) and, through the tool, ' + P2 + '/sections/Tnn.tpl.md and Tnn.md. Read what you like: ' + P2 + '/work/Tnn/mutations.json (the task\'s changes: a list of {change, caught_by, caught}), ' + P2 + '/sandbox/analyst-iv-diagnose/ (the code and the tests), the committed design in /home/user/ai-product-analytics-lab/analyst-iv-diagnose/docs/design/. Do not run pytest, git, the plan tools or anything that writes elsewhere. Foreground sleep is blocked.',
].join('\n')

const EDIT_SCHEMA = {
  type: 'object',
  properties: {
    task: { type: 'string' },
    applied: { type: 'boolean', description: 'true if the evidence text was changed (false only if it holds no history at all)' },
    summary: { type: 'string', description: 'two or three sentences: what was removed or reworded' },
    history_removed: { type: 'array', items: { type: 'string' }, description: 'the clauses taken out as history, quoted short' },
    evidence_kept: { type: 'array', items: { type: 'string' }, description: 'the evidence that those clauses also carried and that is kept, in the new words' },
    unsure: { type: 'array', items: { type: 'string' }, description: 'sentences you could not place as history or as evidence, and what you did with each' },
    check_clean: { type: 'boolean', description: 'the last run of check printed no PROBLEM line' },
  },
  required: ['task', 'applied', 'summary', 'history_removed', 'evidence_kept', 'unsure', 'check_clean'],
}

const FIDELITY_SCHEMA = {
  type: 'object',
  properties: {
    task: { type: 'string' },
    ok: { type: 'boolean', description: 'true only if lost and invented are both empty' },
    lost: { type: 'array', items: { type: 'object', properties: { old: { type: 'string' }, why: { type: 'string' } }, required: ['old', 'why'] } },
    invented: { type: 'array', items: { type: 'object', properties: { new: { type: 'string' }, why: { type: 'string' } }, required: ['new', 'why'] } },
    wrong_numbers: { type: 'array', items: { type: 'string' }, description: 'a number of the new text that work/Tnn/mutations.json or the tests contradict (say whether the old text had the same fault)' },
    notes: { type: 'string' },
  },
  required: ['task', 'ok', 'lost', 'invented', 'wrong_numbers', 'notes'],
}

const READER_SCHEMA = {
  type: 'object',
  properties: {
    task: { type: 'string' },
    ok: { type: 'boolean', description: 'true only if history, dangling, repeats and mechanical are all empty' },
    history: { type: 'array', items: { type: 'object', properties: { sentence: { type: 'string' }, why: { type: 'string' } }, required: ['sentence', 'why'] } },
    dangling: { type: 'array', items: { type: 'object', properties: { sentence: { type: 'string' }, why: { type: 'string' } }, required: ['sentence', 'why'] } },
    repeats: { type: 'array', items: { type: 'string' } },
    mechanical: { type: 'array', items: { type: 'string' }, description: 'the PROBLEM lines of the check, if any' },
    notes: { type: 'string' },
  },
  required: ['task', 'ok', 'history', 'dangling', 'repeats', 'mechanical', 'notes'],
}

function editPrompt(t) {
  return [
    `You are the EDITOR for task ${t} of the implementation plan for analyst-iv-diagnose. You rewrite one text: the evidence text of Step 5 of ${t}, so that it says what is true of the project and tells nothing of how the plan was made.`,
    '',
    CONTEXT,
    '',
    RULES,
    '',
    TOOLS,
    '',
    'WHAT TO DO.',
    `1. Run  python3 ${TOOL} show ${t}  and read the evidence text. Read the whole of "### Step 5" in ${P2}/sections/${t}.md as well (the generated paragraph at its top gives the counts of changes and refusals; your text must not contradict it).`,
    '2. Go through the text sentence by sentence and decide for each: kind A (keep), kind B (history: remove), or both (keep the evidence, drop the story). Where the old text names what a cut test or row covered, keep that. For tasks T00 to T04 the kinds list and the evidence are in ONE paragraph: the kinds list (its first sentence, "The changes are to ...") stays as it is.',
    `3. Write the edit blocks to ${P2}/work/step5/${t}.edits.txt (copy each OLD text exactly from the output of show; keep each block small: one sentence or clause) and run  python3 ${TOOL} edit ${t} ${P2}/work/step5/${t}.edits.txt .`,
    `4. Run  python3 ${TOOL} check ${t}  and read it all: the word diff must show only what you meant; no new number, no new name; no history phrase left; no fragment. If it reports a problem, fix it with a further edits file (${t}.edits2.txt, ...), which is applied to the text as it is now.`,
    '5. Read the text once more as a whole, as someone who never saw an earlier version: every sentence must stand on its own and be true of the project as it is. If the text holds no history at all (nothing to remove), change nothing and return applied false.',
    '',
    'RETURN the structured result. Be exact in history_removed and evidence_kept: another agent checks them against the old text.',
  ].join('\n')
}

function verifyPrompt(t, lens) {
  const common = [
    `You are an INDEPENDENT VERIFIER. An editor has rewritten the evidence text of Step 5 of task ${t} of the implementation plan for analyst-iv-diagnose, in ${P2}/sections/${t}.tpl.md and ${t}.md. The saved originals are ${BACKUP}/${t}.tpl.md and ${BACKUP}/${t}.md (the original evidence text is what follows the line @@MUTATIONS@@ of the template, up to the blank line before "### Step 6"; the new one is printed by  python3 ${TOOL} show ${t} ; python3 ${TOOL} check ${t}  prints a word diff and the mechanical checks). Do not trust the editor: you have not seen its reasoning, and you do not need it. You change nothing.`,
    '',
    CONTEXT,
    '',
    RULES.split('\n').slice(0, 7).join('\n'),
    '',
  ]
  if (lens === 'fidelity') {
    return common.concat([
      'YOUR LENS: FIDELITY (nothing lost, nothing invented).',
      '1. Split the OLD text into its sentences and clauses. For each decide: KEPT (the same fact is in the new text), HISTORY (it tells how or when the list or the tests came to be, grew, shrank or were re-run, and carries no fact about the project as it is now: removing it is right), or LOST (it carries a fact of kind A and the new text does not say it: a change that no test refuses and why; a test, row or assertion that is not in the task and the evidence for leaving it out; a count of the final state or an exception to it; what a check does not see; a reason given for any of these). Report each LOST with the old words and why it matters. Be strict: a reason that was dropped from a sentence that stays is LOST.',
      '2. Split the NEW text into its sentences and clauses. For each decide: SAME (the same fact as in the old text) or NEW (a number, a name, a reason, a causal link, a scope or a claim that the old text does not hold; a changed meaning counts; so does "refused by every test" where the old text said "by another row"). Report each NEW.',
      `3. Check what can be checked of the numbers of the final state: ${P2}/work/${t}/mutations.json lists the task's changes as {change, caught_by, caught}: count them, the refused ones and the unrefused ones, and how many are refused by exactly one test when the text says so. The tests are in ${P2}/sandbox/analyst-iv-diagnose/tests/ (a count of tests or rows can be read with the project's python: ${P2}/sandbox/analyst-iv-diagnose/.venv/bin/python -m pytest --collect-only -q <file> ; run only collection, never the tests). A number that is false in the new text is reported in wrong_numbers; say whether the old text had the same fault (then it is not the editor's, but it is still reported). A number you cannot check is not an issue.`,
      '4. ok is true only if lost and invented are both empty. Say in notes what you checked and what you could not.',
    ]).join('\n')
  }
  return common.concat([
    'YOUR LENS: READER. You have only the repository, the committed design and the plan, and you read the new evidence text in its place (the part of ' + P2 + '/sections/' + t + '.md from "### Step 5" to "### Step 6"; the generated paragraph at its top is not the editor\'s). You do not compare with the old text (another verifier does).',
    '1. HISTORY: list each sentence or clause of the new text that tells how or when the list of changes, the tests, the rows or this record came to be, grew, shrank, were re-run, tuned or checked in stages, or who or what made them. Signs: time and order words (first, then, later, again, before, after, at first, now as against an earlier state, still as against an earlier state, no longer, original, version, pass, stage, round) and past tenses of making (were added, was tuned, were tried, were made). A past tense that states a fact about the code ("a line tracer run over the 39 rows found every line run") is not history, and neither is a bare statement that a test or row is not in the task with the evidence for that. Quote the words and say why.',
    '2. DANGLING: list each place that is unclear or false to a reader because an edit removed its referent: "the three", "both", "each of them", "the first" with nothing before it; a number with no thing that it counts; a clause that ends in the middle; a "they" or "it" that now points at the wrong thing.',
    '3. REPEATS: anything said twice, or in conflict with the generated paragraph at the top of Step 5 (it gives the number of changes, of refused ones and of unrefused ones).',
    `4. MECHANICAL: run  python3 ${TOOL} check ${t}  and report each line that says PROBLEM. Also read the new paragraph for broken sentences the tool cannot see.`,
    '5. ok is true only if history, dangling, repeats and mechanical are all empty. Default to finding problems: ok needs you to have read every sentence.',
  ]).join('\n')
}

function repairPrompt(t, issues) {
  return [
    `You are the REPAIRER for task ${t}. An editor rewrote the evidence text of Step 5 of ${t} (history removed, evidence kept) and two independent verifiers found the issues below. Fix exactly those issues, with the tool, and nothing else. Some issues may be wrong: check each against the old text (the saved original, ${BACKUP}/${t}.tpl.md) and the new text (python3 ${TOOL} show ${t}); if an issue is wrong, say so and leave that place as it is.`,
    '',
    'ISSUES:',
    JSON.stringify(issues, null, 1),
    '',
    CONTEXT,
    '',
    RULES,
    '',
    TOOLS,
    '',
    `Write the edit blocks to ${P2}/work/step5/${t}.edits-repair.txt (or -repair2, -repair3 ...), apply them with the tool, run check and read the word diff against the ORIGINAL. A lost fact comes back in present-tense words (never as story); an invented fact is taken out; a history clause is taken out or put as a statement about now; a dangling reference is made whole with words that the old text already holds. RETURN the structured result (the same fields as the editor's; applied is true if you changed anything).`,
  ].join('\n')
}

function issuesOf(f, r) {
  const issues = []
  if (f) {
    for (const x of f.lost) issues.push({ lens: 'fidelity', kind: 'lost', old: x.old, why: x.why })
    for (const x of f.invented) issues.push({ lens: 'fidelity', kind: 'invented', new: x.new, why: x.why })
    for (const x of f.wrong_numbers) issues.push({ lens: 'fidelity', kind: 'wrong number', detail: x })
  } else {
    issues.push({ lens: 'fidelity', kind: 'no verdict', detail: 'the fidelity verifier returned nothing' })
  }
  if (r) {
    for (const x of r.history) issues.push({ lens: 'reader', kind: 'history', sentence: x.sentence, why: x.why })
    for (const x of r.dangling) issues.push({ lens: 'reader', kind: 'dangling', sentence: x.sentence, why: x.why })
    for (const x of r.repeats) issues.push({ lens: 'reader', kind: 'repeat', detail: x })
    for (const x of r.mechanical) issues.push({ lens: 'reader', kind: 'mechanical', detail: x })
  } else {
    issues.push({ lens: 'reader', kind: 'no verdict', detail: 'the reader verifier returned nothing' })
  }
  return issues
}

async function verifyBoth(t, phaseName) {
  const [f, r] = await parallel([
    () => agent(verifyPrompt(t, 'fidelity'), { label: `fidelity:${t}`, phase: phaseName, schema: FIDELITY_SCHEMA }),
    () => agent(verifyPrompt(t, 'reader'), { label: `reader:${t}`, phase: phaseName, schema: READER_SCHEMA }),
  ])
  return { f, r, issues: issuesOf(f, r) }
}

async function doTask(t) {
  const edit = await agent(editPrompt(t), { label: `edit:${t}`, phase: 'Edit', schema: EDIT_SCHEMA })
  if (!edit) return { task: t, status: 'edit returned nothing' }
  if (!edit.applied) {
    const v = await agent(verifyPrompt(t, 'reader'), { label: `reader:${t}`, phase: 'Verify', schema: READER_SCHEMA })
    const issues = issuesOf({ lost: [], invented: [], wrong_numbers: [] }, v)
    return { task: t, status: issues.length ? 'unchanged, reader found issues' : 'unchanged, no history', edit, issues_left: issues }
  }
  let round = await verifyBoth(t, 'Verify')
  const first = round.issues.length
  if (round.issues.length === 0) return { task: t, status: 'clean', edit, repaired: false }
  log(`${t}: ${round.issues.length} issue(s) after the edit, repairing`)
  let repairs = 0
  for (let attempt = 1; attempt <= 2 && round.issues.length > 0; attempt++) {
    const fix = await agent(repairPrompt(t, round.issues), { label: `repair${attempt}:${t}`, phase: 'Repair', schema: EDIT_SCHEMA })
    repairs++
    if (!fix) break
    round = await verifyBoth(t, 'Repair')
  }
  return { task: t, status: round.issues.length ? 'issues left' : 'clean after repair', edit, repaired: true, repairs, issues_first: first, issues_left: round.issues }
}

phase('Edit')
log(`tasks: ${TASKS.join(' ')}`)
const results = (await parallel(TASKS.map(t => () => doTask(t)))).filter(Boolean)
const summary = results.map(r => `${r.task}: ${r.status}`)
log(summary.join('; '))
return { summary, results }
