export const meta = {
  name: 'review-json-writers',
  description: 'Write the plain-words claim and note of each critique finding for assembly/data/review.json, then verify them',
  phases: [{ title: 'Write', detail: 'seven writers for the findings, one for the lenses and summary' }, { title: 'Verify', detail: 'three verifiers check faithfulness and repair in place' }],
}

const P2 = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2'
const R = P2 + '/work/review'

const GROUPS = [[1, 2], [3, 4], [5, 6], [7, 8], [9, 10], [11, 12], [13, 14, 15]]
const nn = (n) => String(n).padStart(2, '0')

const PLACE = `
THE PLACE OF THE TEXT. The replayable plan for the package analyst-iv-diagnose has a part "The critique of the whole plan". The finished plan was read once more as a whole, by agents (language models, not people), through nineteen lenses; this part lists what they found. One line per finding is made from your text by a generator:
  - **ID** (severity, AREA; DISPOSITION): CLAIM. NOTE. Tasks: T.., T... Question: Qnn.
The generator strips a final full stop from CLAIM and NOTE and adds its own, and it adds the Tasks and Question parts itself. The reader is an engineer or the owner who has the plan document and nothing else: no build notes, no scratch files, no chat. The finding was made against the plan as it was BEFORE the fix run; the NOTE says what is true of the plan NOW.

`
const FIND_SPEC = `WHAT YOU WRITE for each finding (keys exactly: id, area, claim, note, tasks):
  - area: one to four words, lower case, plain (for example "independence check", "word lists", "data checks").
  - claim: one or two sentences, at most 420 characters: what the critic said was wrong, in plain words and the past tense about the plan as read ("The plan ...", "A sentence ... passed"). Keep the one concrete example if it makes the claim clear.
  - note: one to three sentences, at most 620 characters. By the disposition given in the input:
      fixed            - what was changed, and where (task ids, the rule, the check); "cut" means the text or code was deleted; say what stays if the input says so.
      left_on_purpose  - why it stays as it is (an owner decision, a duplicate of a finding that was fixed, cosmetic, recorded as a limit and where).
      refuted          - why the claim is wrong.
      owner_question   - what is asked of the owner and which option the plan builds now; do NOT write the question number (the generator adds it).
  - tasks: the task ids (T00 to T38) of the plan whose text the finding concerns or changed, from the input (tasks_in_text, group_tasks, the fixer notes). An empty list is allowed when no task is named. Never invent an id.

`
const COMMON = `FACTS. Use ONLY what the input holds (the critic's claim, the triage text, the fixer's note). Do not add a fact, a number, a file, a count or a cause that the input does not state. If the input is thin, write a short faithful note, not a guess. Do not say a thing was verified unless the input says it was.

HARD RULES (a checker enforces them; run it, see below):
  1. NO DIGITS outside backticks, with these exceptions that need no backticks: task ids (T25), rule ids (D19), question ids (Q31), and a reference of the form "section 4.9", "design 11", "contract 9.1", "step 5", "item 3", "rows 2", "tasks 5". Write every other number in words ("twelve", "three"), or avoid it. A value of the plan (a limit, a size, a word of code) goes between backticks. A finding id (GATE-03) or a file name with digits goes between backticks.
  2. No first person (I, my, me). No words about how the plan was built: sandbox, scratch, workspace, container, session, chat, the lead, the writer, the fixer, subagent, oracle, workflow, heavy, executor, CONTRACT.md, paths of the build machine.
  3. One paragraph per field: no line break, no vertical bar, no {{ }} marks, no TODO/TBD.
  4. Plain words for a reader who has not seen the build: say "the verifier" for the code that checks the model's sentences, "the gate" for the seven-condition gate, "the ledger" for the table of entries. Code names (functions, files, rules) go between backticks.
  5. Do not copy line numbers of the design or of the plan document (they move). Name the section, the rule or the task instead.
  6. Do not speak of "the critic" more than needed; "the critique" is fine.

`
const CHECK = `THE CHECK. After you write your output file, run:
  python3 -I ${P2}/work/review/check_out.py findings OUTFILE INFILE [INFILE ...]
(the same INFILEs you were given) and repair your file until it prints "check_out: 0 problem(s)". The check also confirms that the ids are exactly the ids of your input files, no more and no fewer.
`
const RULES = PLACE + FIND_SPEC + COMMON + CHECK
const LENS_RULES = PLACE + COMMON

const FINDINGS_SCHEMA = {
  type: 'object',
  properties: {
    file: { type: 'string' },
    count: { type: 'number' },
    problems_left: { type: 'number' },
    thin_inputs: { type: 'array', items: { type: 'string' }, description: 'ids of findings whose input was too thin to say more than the generic note' },
  },
  required: ['file', 'count', 'problems_left'],
}

function writerPrompt(ids) {
  const ins = ids.map((i) => `${R}/chunk-${nn(i)}.in.json`)
  const out = `${R}/out-${nn(ids[0])}.json`
  return `Write review texts for critique findings.
${RULES}
YOUR INPUT FILES (JSON lists; read every one whole): ${ins.join(', ')}
Each record: id, severity, lens, area_critic, claim_critic (the critic's own long text), tasks_in_text, disposition (fixed by the triage and the fix run, left_on_purpose, refuted, owner_question), question (when owner_question), source (the triage text: why, the group's instructions or the reason it was rejected or deferred), group, group_tasks, fixer_notes (what the fix run reports it did) and sometimes note_missing (then the group's own notes are given).
The disposition in the record is FIXED by the sources; write the note for that disposition. If the record's own facts contradict its disposition, still write the note for that disposition and list the id in thin_inputs.

YOUR OUTPUT FILE: ${out} - a JSON list with one object per input finding, in the input order, keys exactly id, area, claim, note, tasks (use the Write tool; the ids are copied exactly as in the input, including a prefix such as "minimalism-b/"). Then run the check (above) and repair until it passes. Return the structured result: the file, the count, the number of problems left (must be 0), and thin_inputs.`
}

const LENS_PROMPT = `Write the lens table and the summary of the critique of the whole plan.
${LENS_RULES}
YOUR INPUT: ${R}/lenses.in.json (nineteen lenses: key, lens, findings_in_lens, checked (a list of what the lens did), not_checked (a list of what it did not do)) and ${R}/summary.in.json (the critic's own summary of the findings and the fixes).
YOUR OUTPUT FILE: ${R}/out-lenses.json - a JSON object {"summary": "...", "lenses": [{"key": "<copied>", "name": "...", "checked": "...", "not_checked": "..."}, ... nineteen, in the input order]}.
  - name: a short plain name of the question put to the plan (at most 90 characters, no digits; for example "Coverage of the design", "Adversarial attack on the figure checks").
  - checked: one or two sentences, at most 520 characters: what the lens looked at and how (reproduced the case with the real command line, ran mutants, read the sections as a newcomer, and so on), from the input list; keep only what is true of the input.
  - not_checked: one or two sentences, at most 520 characters: what it said it did not look at; do not soften it.
  - summary: two to four sentences, at most 1500 characters: what was read (the whole finished plan, section by section and by running its code), by what means (agents, nineteen lenses; do NOT type the number nineteen as a digit, write it as a word or leave it out; the generator prints the counts of lenses and findings itself, so do not state any count of findings), and what the critique found as a whole (the kinds of weak points: the verifier's closed classes, wording of data checks, defects of the plan text and tallies), and that the findings were made against the plan before the fix run and that the list below says for each what became of it. No claim that the plan "is solid" beyond what the input says (the input says the reference values were reproduced independently and the suite passed on a clean install).
THE CHECK: python3 -I ${P2}/work/review/check_out.py lenses ${R}/out-lenses.json - repair until "check_out: 0 problem(s)".
Return the structured result: file, count (19), problems_left (0).`

const VERIFY_SCHEMA = {
  type: 'object',
  properties: {
    files: { type: 'array', items: { type: 'string' } },
    checked: { type: 'number' },
    changed: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, what: { type: 'string' } }, required: ['id', 'what'] } },
    unfixable: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, why: { type: 'string' } }, required: ['id', 'why'] } },
    problems_left: { type: 'number' },
  },
  required: ['files', 'checked', 'changed', 'unfixable', 'problems_left'],
}

function verifierPrompt(groups, withLenses) {
  const pairs = groups.map((ids) => ({ out: `${R}/out-${nn(ids[0])}.json`, ins: ids.map((i) => `${R}/chunk-${nn(i)}.in.json`) }))
  return `Verify and repair the review texts that other agents wrote. You are the only check between their text and the plan document, so read adversarially.
${PLACE}${FIND_SPEC}${COMMON}
YOUR FILES:
${pairs.map((p) => `  output ${p.out}  <- inputs ${p.ins.join(', ')}`).join('\n')}
${withLenses ? `  lens table and summary ${R}/out-lenses.json  <- inputs ${R}/lenses.in.json, ${R}/summary.in.json` : ''}
For EVERY finding, read the input record and the written record and check:
  (a) the claim says what the critic's claim says: nothing is added, nothing important is lost, no number or name is wrong (when you can, confirm a name such as a task id or a rule id in the input);
  (b) the note matches the disposition and says only what the triage text and the fixer's notes say; a "fixed" note must not claim more than the fixer's note shows (for example that a test was added, a check built, or a thing verified, when the note says it was cut, deferred or only recorded); a "left_on_purpose" note gives the real reason; an "owner_question" note says what is asked and which option is built now;
  (c) the tasks list names only tasks the input supports;
  (d) it reads clearly to a stranger, in complete plain sentences, with code names in backticks, and none of the hard rules is broken.
${withLenses ? 'For the lens table and the summary: each checked / not_checked matches its input list (no invented activity, no softened gap), and the summary states no count and no verdict that the input does not support.' : ''}
Where you find a defect, EDIT THE OUTPUT FILE IN PLACE (Edit or Write; keep it a valid JSON list, same ids, same keys) and note it in "changed" with what you changed. If a defect cannot be repaired from the input (the input itself is contradictory or missing a fact), leave the text as safe as you can (shorter and strictly within the input) and put the id in "unfixable" with the reason. Do not rewrite a text that is faithful only because you would word it differently.
When you are done, run for each findings file: python3 -I ${P2}/work/review/check_out.py findings OUT IN1 [IN2 ...] ${withLenses ? `and python3 -I ${P2}/work/review/check_out.py lenses ${R}/out-lenses.json` : ''} and repair until each prints "check_out: 0 problem(s)". Return the structured result.`
}

phase('Write')
const writers = await parallel([
  ...GROUPS.map((ids) => () => agent(writerPrompt(ids), { label: `write:${nn(ids[0])}-${nn(ids[ids.length - 1])}`, phase: 'Write', schema: FINDINGS_SCHEMA })),
  () => agent(LENS_PROMPT, { label: 'write:lenses', phase: 'Write', schema: FINDINGS_SCHEMA }),
])
log('writers done: ' + JSON.stringify(writers.map((w) => w && [w.file.split('/').pop(), w.count, w.problems_left])))

phase('Verify')
const ver = await parallel([
  () => agent(verifierPrompt([GROUPS[0], GROUPS[1], GROUPS[2]], false), { label: 'verify:a', phase: 'Verify', schema: VERIFY_SCHEMA }),
  () => agent(verifierPrompt([GROUPS[3], GROUPS[4]], false), { label: 'verify:b', phase: 'Verify', schema: VERIFY_SCHEMA }),
  () => agent(verifierPrompt([GROUPS[5], GROUPS[6]], true), { label: 'verify:c', phase: 'Verify', schema: VERIFY_SCHEMA }),
])
return { writers, ver }
