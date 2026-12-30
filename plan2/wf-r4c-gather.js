export const meta = {
  name: 'analyst-iv-diagnose-r4c-gather',
  description: 'Read-only: collect the decisions of the fix run that belong to the owner, check each by running the sandbox on a scratch copy, and say which are new owner questions, which are already covered, which are limits only',
  phases: [
    { title: 'Gather', detail: 'five investigators, each over one part of the fix-run notes; every claim is run or read at a named line' },
    { title: 'Synthesize', detail: 'one agent merges, removes duplicates and the questions that exist, and ranks' },
  ],
}

const P2 = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2"

const COMMON = [
  "Project: the replayable implementation plan for Analyst's IV Diagnose (slice 2, package analyst_iv_diagnose: the product that explains a metric movement; a model writes the sections and code checks every sentence it writes). The plan is built in a scratch workspace P2 = " + P2 + ". Its 39 tasks (T00 to T38) are built and gated (4,481 tests). A fix run for the critique of the whole plan (groups F1 to F24 and FD) has just finished. The plan document is assembled from sections and templates; it lists the decisions that belong to the project's owner as numbered owner questions (assembly/templates/close-questions.md, now Q1 to Q39), departures from the committed design and contract as Refinements (the list R in refinements() of assembly/parts_close.py) and Amendments (numbered items of section 14 of contract/CONTRACT.md and the text in AM_PLAIN of parts_close.py), and what is not checked as Limits and the not-verified part (assembly/templates/close-not-verified*.md).",
  "Your job is READ-ONLY investigation. Do not edit, move or delete any file under P2 except inside your own scratch folder P2/work/r4c/<your label>/. Do not run the gate, the replay, assemble.sh, or the whole suite. Do not touch the repository /home/user/ai-product-analytics-lab. The code under test is the sandbox P2/sandbox2/analyst-iv-diagnose (its own venv is .venv; src is src/analyst_iv_diagnose, tests are tests/). To try a sentence or an input, copy what you need into your scratch folder and run with PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=P2/sandbox2/analyst-iv-diagnose/src and the sandbox's .venv/bin/python (never write into the sandbox; pytest needs -p no:cacheprovider; run only the one or two test files you need). The committed contract is P2/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md and the committed design is the file with -design.md in the same folder (cite them as 'contract N.M' and 'design N' by the numbers printed in their headings, with the line number you read). The notes of the fix run are in P2/work/fixd_chunk2_notes.txt to fixd_chunk7_notes.txt (one per chunk; each group lists its findings, contract_changes, unverified items and notes_for_later_tasks), the lead's summary is P2/work/fixd-lead-notes.md, and the review that started the fix run is P2/work/triage2.md and P2/work/critique2_result_inner.json.",
  "What an owner question is: a decision that is the owner's to make because the committed contract or design is silent, ambiguous or was departed from, the answer changes what the product builds, refuses or prints (or what a user sees), and the plan can state a default that it builds meanwhile. It is NOT a question when the plan can settle the matter by a fact it can check, when the choice is internal to the code and nobody outside would notice, or when nothing would break or be missed without asking. Prefer fewer, sharper questions: the owner already has 39 to answer. A decision the plan has already put to the owner (an existing question), or that is already recorded as a Refinement or an Amendment with its default, is 'already covered' unless the existing text is wrong or stale about what the code does now.",
  "Before you list a candidate, read the existing questions: run grep -n '^### Q\\.' and grep -n '^Key:' on P2/assembly/templates/close-questions.md, and read the Refinements titles in the list R of refinements() in P2/assembly/parts_close.py and the Amendments titles (grep '^[0-9]*\\. \\*\\*' P2/contract/CONTRACT.md). Every fact you report about what the code does must be one you ran (say the command and what it printed) or read (file and line); anything else is marked 'not run'. Do not invent a number. If a candidate's facts are different from what a note says, say so.",
  "Return the structured object only. No prose outside it. Do not rename the chat and do not report that the task is done; you are one reader of a larger job.",
].join("\n\n")

const CAND = {
  type: "object",
  properties: {
    id: { type: "string", description: "short key, e.g. frame-labels" },
    topic: { type: "string", description: "one line: the decision" },
    sources: { type: "array", items: { type: "string" }, description: "group ids and finding ids, e.g. F3 / GATE-02, chunk and line of the note" },
    committed: { type: "string", description: "what the committed contract or design says (section and line), or 'silent'" },
    built: { type: "string", description: "what the code does now, with file and line or the command you ran" },
    visible_effect: { type: "string", description: "what a user or the owner sees differently depending on the answer, with one concrete example sentence or input" },
    options: { type: "array", items: { type: "object", properties: { label: { type: "string" }, change: { type: "string" } }, required: ["label", "change"] } },
    built_option: { type: "string" },
    recommended: { type: "string", description: "your recommendation and the reason in one or two sentences" },
    reproducer: { type: "string", description: "the command or script path under your scratch folder and what it printed" },
    already_covered_by: { type: "string", description: "existing question key or number, refinement title, amendment title, or 'none'" },
    covered_text_correct: { type: "boolean", description: "if covered, whether the existing text is true of the code now" },
    verdict: { type: "string", enum: ["new_question", "extend_existing_question", "refinement_exists", "limit_only", "drop"] },
    verdict_reason: { type: "string" },
  },
  required: ["id", "topic", "sources", "committed", "built", "visible_effect", "options", "built_option", "recommended", "reproducer", "already_covered_by", "verdict", "verdict_reason"],
}
const GATHERED = {
  type: "object",
  properties: {
    label: { type: "string" },
    read: { type: "array", items: { type: "string" }, description: "the files you read, with the line ranges" },
    candidates: { type: "array", items: CAND },
    not_candidates: { type: "array", items: { type: "string" }, description: "decisions you looked at and why they are not the owner's (one line each)" },
    problems: { type: "array", items: { type: "string" }, description: "a note or a plan text that you found false" },
  },
  required: ["label", "read", "candidates", "not_candidates", "problems"],
}

const SOURCES = [
  {
    label: "g1-chunk2",
    brief: "Your part: P2/work/fixd_chunk2_notes.txt (groups F4 to F7). Candidates the lead has already seen there: (a) the D5 reading (the complement of a declared segment, the case rule for segment names, the enumeration noun, 'W0' and 'W1' read as ages, a negated segment) and the fold of the text that the binding-side words are searched in (white space, hidden characters, emphasis marks, look-alike letters, case, dashes) - is the choice of what is read folded and what is read raw the owner's; (b) event nouns and the D12 row: only the closed-world words of the DECLARED event's own text count as the event's own words, so an event named 'Major update', 'Big sale' or 'Launch' that holds a listed word of another class is refused when a sentence names it - the owner may prefer to exempt the name phrase of the declared event; (c) the registered phrases of D19 ('distinguishable from sampling noise', 'looks'), the range phrases on a retention series; (d) anything else in the chunk that the notes call an owner question or that changes what a user sees. Decide for each whether it is already covered by an existing question (read Q2, Q3, Q4, Q6 and the Refinements), and whether those texts are still true.",
  },
  {
    label: "g2-chunk3",
    brief: "Your part: P2/work/fixd_chunk3_notes.txt (groups F8 to F11). Candidates the lead has already seen there: (a) F10: a table that holds a window only in part (a day-grain breakdown that ends inside the current window or starts inside the base window) - the plan refuses the family and prints no change (data check 'missing or duplicate rows' failed); the alternative is to value the window on the days it holds, with a note; an absent cohort row is never 0 installs; (b) F11: rows_complete fails a retention column or segment value that differs from the breakdown only in letter case ('retention platform=ios and breakdown platform=iOS differ only in letter case') and withholds every figure, where the alternative is a note and a join that folds case; the fixer said it is not an owner question, check whether that is right given how often exports differ in case; (c) wording of the existing questions 'players', 'retention_reader' and 'reader_limits' (they name only some refusals: the empty player_id, a column with no 'all' row, ...) - find the refusals they omit and say whether the question text is now false or only incomplete; (d) F9's distinct gate text for an onset that is 'none' (refinement 19): looser than the rule, also returned when a needed day is missing - decide whether the owner should be asked; (e) anything else that changes what a user sees.",
  },
  {
    label: "g3-chunk4-and-f3",
    brief: "Your part: P2/work/fixd_chunk4_notes.txt (groups F12 to F15) and the first part of P2/work/fixd-lead-notes.md, which lists what F1 to F3 changed (there is no notes file for chunk 1). Candidates the lead has already seen: (a) F3: the frame of an 'investigate' recommendation sentence is now 'Read the <registered source name> for <segment>: <observation>' or 'Split the change by <dimension>: <observation>' - these two shapes are the plan's own reading of rule D16 (the contract does not name the words); the owner may want other wording or more shapes; also the other F3 changes (condition 7 discharge, conditions 5 and 6 read in their clauses, the week-grain installs clause, event names with a marker); (b) F12: the Word reader refuses text hidden through w:vanish, w:specVanish and w:webHidden and reads tab, br, noBreakHyphen and sdt; it does not refuse text hidden through a style, white text or tiny text, and a Word table of contents may be refused (believed, not tried) - decide whether the owner should be asked what the Word reader refuses (the existing question reader_limits may already ask: read it); (c) F13: tables.header_values and the four no-change rates; (d) F14: the 500 characters for every 'coincides' sentence (refinement 21) against 'only in frame F4' - the committed contract 7.1 line 319 says 'with the frame F4'; is it already an owner question or only a refinement; (e) F15's ratio headline test. Decide for each.",
  },
  {
    label: "g4-chunks5-7",
    brief: "Your part: P2/work/fixd_chunk5_notes.txt, fixd_chunk6_notes.txt and fixd_chunk7_notes.txt (groups F16 to F24 and FD), and the end of P2/work/fixd-lead-notes.md. Candidates the lead has already seen: (a) F16: the committed design says (lines 37, 56 and 162) that a script lists every analyst_iv import and a script run in the gate checks the origin headers; the plan builds the first as a test (tests/test_independence.py) and the second as a plan-only tool (tools/check_headers.py, refinement 22) because slice 1's origin tree at d9a6907 is not a folder of the repository - should the design's sentences stay or be reworded, and should slice 1's origin tree be committed so that the header script can be delivered; (b) F19: committed design line 235 (row 9, 'After the merge') says the Decisions table moves to the README, which the plan now cuts; (c) F19/F20: what is sent to the provider (the README paragraph 'What is sent', the fallback model under the default setting) - is whether the product may send these texts the owner's decision, or is it already Q-something; (d) F17: 20 of slice 1's 65 later guard rows are not carried - which and why; (e) F18: the origin headers' line numbers are checked by no tool of the build. Decide for each whether it is a new question, belongs to an existing one, or is a limit only. Also read the part of fixd_chunk6_notes.txt about the three wordings of the committed contract that the plan leaves as they are (contract lines 435, 256, 168): are they questions for the contract's owner or already stated enough.",
  },
  {
    label: "g5-review",
    brief: "Your part: the review that started the fix run: P2/work/triage2.md and P2/work/critique2_result_inner.json (147 findings; 24 fix groups, 15 deferred, 11 rejected, 9 new owner questions that are now Q31 to Q39). Find every finding whose verdict or text says needs_owner, 'owner question', or a decision of the contract's owner, and every deferred or rejected finding whose reason is that the owner should decide, and check each against the existing questions Q1 to Q39 and the Refinements: report only those that are NOT covered by any of them, or whose existing question states something that the code no longer does. Use the notes of the fix run (P2/work/fixd_chunk*_notes.txt) to see what was fixed afterwards. Do not repeat the candidates in the other investigators' parts (D5 reading and the fold, event nouns, partial windows, case-only spelling, frame labels, hidden text in Word, the 500 characters of coincides, the design's script sentences and Decisions table): if a finding is one of those, name it in not_candidates with the words 'covered by another reader'.",
  },
]

phase('Gather')
const gathered = await parallel(SOURCES.map((s) => () =>
  agent(COMMON + "\n\nYour label (scratch folder name): " + s.label + "\n\n" + s.brief, { label: s.label, phase: 'Gather', schema: GATHERED })
    .then((r) => r, (e) => ({ error: String(e && e.message || e), label: s.label }))
))
const ok = gathered.filter((g) => g && !g.error)
log("gathered " + ok.length + " of " + SOURCES.length + " reports, " + ok.reduce((n, g) => n + g.candidates.length, 0) + " candidates")

phase('Synthesize')
const SYN = {
  type: "object",
  properties: {
    ranked: {
      type: "array",
      items: {
        type: "object",
        properties: {
          key: { type: "string", description: "question key in lower case, at most 12 characters" },
          topic: { type: "string" },
          verdict: { type: "string", enum: ["new_question", "extend_existing_question", "refinement_exists", "limit_only", "drop"] },
          merged_from: { type: "array", items: { type: "string" } },
          priority: { type: "string", enum: ["must", "should", "could"], description: "must: changes what real users see or what data is refused or what is sent; should: a visible wording or shape; could: an internal or documentation matter" },
          why_now: { type: "string" },
          facts: { type: "string", description: "the facts a question writer needs, each with how it was established (ran or read at file:line)" },
          options: { type: "array", items: { type: "object", properties: { label: { type: "string" }, change: { type: "string" } }, required: ["label", "change"] } },
          built_option: { type: "string" },
          recommended: { type: "string" },
          affects: { type: "array", items: { type: "string" }, description: "task ids whose Limits or sections the question must be linked from" },
          existing_to_extend: { type: "string", description: "for extend_existing_question: the key and the exact sentence to change" },
        },
        required: ["key", "topic", "verdict", "merged_from", "priority", "why_now", "facts", "options", "built_option", "recommended", "affects"],
      },
    },
    dropped: { type: "array", items: { type: "string" }, description: "candidates not carried and why, one line each" },
    false_texts: { type: "array", items: { type: "string" }, description: "plan texts or notes that the investigators found false, with file and what is true" },
    advice: { type: "string", description: "how many new questions the owner should be asked in all, and what to cut if fewer: two sentences" },
  },
  required: ["ranked", "dropped", "false_texts", "advice"],
}
const synthesis = await agent(
  COMMON + "\n\nYour label: synth. You are the single synthesizer. Below are the reports of five investigators (JSON). Merge duplicates, drop what an existing question or refinement already covers correctly, and keep a candidate as new_question only if it passes the test of an owner question given above. Where two reports disagree about a fact, run or read the thing yourself (scratch folder P2/work/r4c/synth/) and say which is right. Rank by priority. Keep the list as short as the facts allow: the owner already has 39 questions, so each new one must earn its place; say in 'advice' how many you would ask and what to cut. Reports:\n" + JSON.stringify(ok),
  { label: "synthesize", phase: 'Synthesize', schema: SYN }
)
return { synthesis, reports: ok, failed: gathered.filter((g) => g && g.error) }
