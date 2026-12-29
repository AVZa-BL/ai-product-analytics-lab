#!/usr/bin/env python3
"""Make wf-fix-d.js and the per-group findings files from the result of the critique (wf-critique2.js).

    cd $P2 && baseline2/venv/bin/python -I work/make_fixd.py

Reads  work/critique2_result_inner.json
Writes work/review-c2/groups/<group>.json (the full standing findings of a group; FD: the deferred findings and the new
       owner questions), work/review-c2/briefs.json, and wf-fix-d.js (every string is written as a JSON literal, so no
       backtick or ${} can reach the script's parser).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

P2 = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
SC = P2.parent
REPO = "/home/user/ai-product-analytics-lab"

result = json.loads((P2 / "work/critique2_result_inner.json").read_text(encoding="utf-8"))
triage = result["triage"]
standing = {f["id"]: f for f in result["standing"]}

# ---- the order of the groups: the triage's order, with FD (the deferred findings and the new questions) before the totals
groups = list(triage["fix_groups"])
by_id = {g["group"]: g for g in groups}
order = [g["group"] for g in groups]
assert order == [f"F{i}" for i in range(1, 25)], order
order = order[:-1] + ["FD"] + order[-1:]

R = f"{P2}/critique2"
REVIEW = f"{P2}/work/review-c2"
(Path(REVIEW) / "groups").mkdir(parents=True, exist_ok=True)

# ---- per-group findings files
for g in groups:
    rows = [standing[i] for i in g["finding_ids"]]
    (Path(REVIEW) / "groups" / f"{g['group']}.json").write_text(
        json.dumps({"group": g["group"], "title": g["title"], "tasks": g["tasks"], "findings": rows}, indent=1, ensure_ascii=False) + "\n",
        encoding="utf-8")

BUILT = {  # what the plan builds until the owner decides (the lead's reading of each question's 'reason')
    "Q-ADV": "option 1 (nothing built; the class is disclosed as a known pass)",
    "Q-ROLES": "option 1 (disclose only)",
    "Q-KIND": "option c (keep accepting all three kinds; list 'kind is printed, not read' as a limit)",
    "Q-PP": "option 3 (accept and list the limit)",
    "Q-ZERO": "option C (leave as built, silent; recorded in T14's 'What is not verified')",
    "Q-REV": "option 1 (keep the code's reading; reword the glossary)",
    "Q-CLOSING": "option 1 (keep both closing parts as built)",
    "Q-LIVEFAIL": "option 1 (wording only: T38 says what can be recorded; the raw answers of a failed run are not kept)",
    "Q-RAW": "option 1 (keep the raw answers and say so in T09's Limits and the README)",
}
fd = {
    "group": "FD",
    "title": "Record the 15 deferred findings and the 9 new owner questions where the plan says them",
    "deferred": triage["deferred"],
    "owner_questions": triage["owner_questions"],
    "findings": [standing[d["finding_id"]] for d in triage["deferred"] if d["finding_id"] in standing]
    + [standing[i] for q in triage["owner_questions"] for i in q["finding_ids"] if i in standing],
}
(Path(REVIEW) / "groups" / "FD.json").write_text(json.dumps(fd, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

FD_BRIEF = (
    "Plan text only; no code, no test, no change under the sandbox. Run after F21 and F23, before F24 (F24 recomputes every total, among them the number of questions). "
    f"The file {REVIEW}/groups/FD.json holds (1) `deferred`: 15 findings that are NOT fixed and are to be recorded where their `record_as` says, with their `why`; (2) `owner_questions`: 9 new questions of the triage; (3) the standing findings behind them. "
    "PART A, the 9 new questions: append them to assembly/templates/close-questions.md AFTER the last question (the number of a question is its position: the new ones become Q31 to Q39 in the order of the file: Q-ADV, Q-ROLES, Q-KIND, Q-PP, Q-ZERO, Q-REV, Q-CLOSING, Q-LIVEFAIL, Q-RAW; the withdrawn Q18 of F21 keeps its place). Use the block form of the file (heading '### Q. <question>', keys Key (a new lower_snake word, for example adv, roles, kind, pp, zero, rev, closing, livefail, raw), Status open, Summary, Why, Example (an example of the answer, as the other blocks give), Options ('- label :: effect' lines, the triage's options with their consequence; the option that the plan builds is marked '(as built)' at the end of its label and named in Built), Recommended ('<label of an option> :: <reason>', the triage's recommendation and reason), Basis planner, Built, Meanwhile (what the plan does until the owner decides, the triage's 'Until decided ...' sentence), Affects (task ids, each of which exists), Source (the critique of the whole plan, the finding ids)). What the plan builds until the owner decides, by question: "
    + "; ".join(f"{k}: {v}" for k, v in BUILT.items())
    + ". Where an option's text holds a number the build can count, use the mark of the file's other questions; a number that is a plain value of the plan (a limit, a count of sentences tried) goes between backticks as in the other blocks. Make assembly/data/owner_questions.json true by running bash assemble.sh (the build rewrites it from the template). Link each new question from the places that its triage text names (T-section Limits, 'What is not verified') by the question's mark, as the other questions are linked ({{q_<key>}}). "
    "PART B, the deferred findings: for each, put the `record_as` text where it says: (a) 'owner question Q4/Q6/Q23': extend the text of that existing question (Why, Options, Example) with what the finding adds, one or two sentences, with the cheapest closed fix it names; do not change its recommended option or its Built (the owner decides); (b) 'the limits section' / 'T29 What is not verified' / 'T36 limits' / 'T08 Step 5 list' / 'T35 limits': add the sentence to the Limits or 'not verified' list of the named task section AND its template, by hand in both when the section is unsafe (see the rules above), and make any count that sentence changes true; (c) 'deferred item for the design's owner' (VERB2-08, SIGNAL-05, SIGNAL-06): add one entry each to the closing part 'What is not verified' (assembly/templates/close-not-verified.md or the list that parts_close.py builds it from) under a short heading 'Wording of the committed contract that the plan leaves as it is', each with the contract line, the wording the finding proposes, and 'the plan builds the committed text'; (d) the README line on the false-reject rate (VERB2-11): add the first count (18 of 18 hand-picked harmless sentences refused) to the sentence that says the rate is unmeasured, if F19 left that sentence in the README; otherwise to T37's Limits. "
    "The 11 REJECTED findings need no text. Report each deferred finding with outcome 'cut' when you only recorded it (the schema has no other word for a recorded deferral) and say where in the note."
)

briefs = {g["group"]: g["instructions"] for g in groups}
briefs["FD"] = FD_BRIEF
titles = {g["group"]: g["title"] for g in groups}
titles["FD"] = fd["title"]
sev = {g["group"]: g["severity"] for g in groups}
sev["FD"] = "minor"
tasks = {g["group"]: g["tasks"] for g in groups}
tasks["FD"] = ["T04", "T08", "T09", "T14", "T29", "T35", "T36", "T37"]
(Path(REVIEW) / "briefs.json").write_text(json.dumps({"order": order, "titles": titles, "briefs": briefs}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

TOOLENV = (f"export PLAN_PROJECT=analyst-iv-diagnose PLAN_SANDBOX={P2}/sandbox2 PLAN_BASELINE={P2}/baseline3 "
           f"PLAN_CONTRACT={P2}/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md PLAN_WORK={P2}/work")
SANDBOX, PROJECT = f"{P2}/sandbox2", f"{P2}/sandbox2/analyst-iv-diagnose"
CONTRACT = f"{P2}/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md"
DESIGN = f"{P2}/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-design.md"
TOOLS, SECTIONS, STATUS, WORK = f"{P2}/tools", f"{P2}/sections", f"{P2}/status", f"{P2}/work"
REPLAYROOT = f"{WORK}/partial-i/root"

COMMON = f"""Project: the replayable implementation plan for Analyst's IV Diagnose (slice 2, package analyst_iv_diagnose; the product that explains a metric movement and whose code checks every sentence a model writes). The plan is built in a scratch workspace {P2}: tasks T00 to T37 are built and gated (4,210 tests when the run began; the lead keeps {WORK}/fixd-lead-notes.md up to date with what earlier groups changed: read it FIRST, it is right where this brief is out of date), and the plan document was assembled from them (bash {P2}/assemble.sh builds {P2}/assembly/installed/2026-12-03-analyst-iv-diagnose-replayable-plan.md, about 116,000 lines). T38 is a manual live run: its section is text only and has no code. An independent review of the whole assembled document (sixteen lenses, skeptics, a triage) found the defects below; you fix the ones of your group. Nothing here touches {REPO}.
Where things are: the tested project {PROJECT} (venv .venv, Python 3.12, pytest 8.4.2, ruff via .venv/bin/python -m ruff) next to {SANDBOX}/analyst-iv (main's slice 1: READ ONLY, never edit). Plan sections {SECTIONS}/Tnn.md. Tasks T18 to T38 have a template {SECTIONS}/Tnn.tpl.md that is expanded into the section ({TOOLENV}; python3 {TOOLS}/embed.py {SECTIONS}/Tnn.tpl.md > scratch.md; move the scratch file over the section only when embed exited 0; the markers FILE, RUN, CMD, INCLUDE, MUTATIONS quote real files and re-run real commands; read a template before you edit it). Tasks T00 to T17 have NO template: their section is plain Markdown whose quoted files are blocks of the form: a line '<!-- file: analyst-iv-diagnose/REL -->' then a fenced block holding the file. A file that several sections quote is checked against the LAST section that quotes it ('last quote wins'): find it with {TOOLENV}; python3 {TOOLS}/check_sections.py --latest-per-file {SECTIONS}/T*.md (the section files as arguments; with no argument it checks nothing) and with grep -l on the path in {SECTIONS}/*.md.
WHERE A CHANGE GOES (read twice, a wrong place breaks the replay, which runs the tasks in order and writes each file at the task that quotes it): when a fix changes a file, the section that quotes it LAST must quote the new text, and the earlier quotes of that file stay as they are. A file may only use code that exists at the task that quotes it: if the new text of a file uses code that a LATER task built or changed, the new text is quoted whole in the section of that later task (its template gets the file block and the task's modifies_existing in {P2}/final.json must list the file: do NOT edit final.json unless your group's brief says so, report it under final_json_notes). A new test goes into the test file whose LAST quoting task is the task owning the code under test or a later one; never into a test file quoted earlier than the code it calls. The triage's phrase 'Re-expand every section that quotes X' means: bring every section that is the LAST quote of a block of X up to date, each in the way its state allows (a safe section by re-expansion, an unsafe or frozen one by patching the fenced bodies, see next). NEVER re-expand the template of a section that quotes a file which a later section quotes again and that has changed since (it would write the sandbox's later text into the earlier quote and break the replay). Decide with the tool, for every section you touch: python3 {WORK}/section_state.py T34 T35 (prints, per section, the quoted blocks that differ from the sandbox and whether they are the latest quote of their file; re-expansion is safe only when it says safe). At the start of the fix run the lead found: UNSAFE T27, T28, T29 (frozen: never re-expand these three), T30, T32, T34, T35 (and run the tool for every other section you touch, notably T06 to T25); safe T26, T31, T33, T36, T37 (a group before yours may have changed that: run the tool again). For an unsafe section change only the blocks of the files you changed and whose last quote it is: replace the fenced body of the block in the section AND nothing else, with a small Python script (python3 -I) that copies the sandbox file's exact text (one trailing newline), never by retyping; leave the template alone unless a marker, a heading or the prose must change, and when prose changes edit the section and its template the same way (the prose of an unsafe section is edited by hand in both; a template and its section must agree in every sentence). A new file that a task lists in its Create list or its commit command needs its own FILE marker in the template. The recorded output of a RUN marker or of a bash block that depends on later rows or on the number of tests (for instance 'N passed') is re-recorded by the lead's whole-plan replay: leave it, but report which ones your change makes false. After your change run python3 {WORK}/check_deps.py and say whether it reports a new hit besides the 39 known (the known kind: an earlier task's file re-quoted by a later task that now imports modules the later task depends on); a new hit means a file is quoted too early.
The saved failing run of a task ({SECTIONS}/Tnn.red.txt, included by its template, and the matching block of the section) must be made again when you change or add a test in a test file that the task's Step 2 command runs against a tree without the task's own source. To re-record it: take the tree before the task from the replay's repository ({REPLAYROOT}, read only for you; git -C {REPLAYROOT} log --format='%h %s' lists the 38 task commits oldest last under a baseline commit, the messages equal the commit messages of the sections' commit blocks; the tree before a task is that task's commit with ^ added): git -C {REPLAYROOT} archive <the commit before the task> | tar -x -C {WORK}/fixd-<group>/pre, copy the task's Step 1 files (the test files and data the section quotes before Step 2, taken from the sandbox) over it, run the task's Step 2 command there with PYTHONPATH pointing at that copy's analyst-iv-diagnose/src and the sandbox's venv python, and compare: the new output must fail for the right reason; the template's INCLUDE line range and the saved file must then be made true again (the raw lines of Tnn.red.txt carry the absolute scratch path prefix; embed.py normalises it away). pytest prints (H:MM:SS) after the time of a run of 60 seconds or more and embed.py drops it. Delete the scratch copy when you are done.
Records every change to a task's tests or code must keep true: {STATUS}/Tnn.result.json (keys collected_tests, mutations, cuts, unverified, contract_changes, notes_for_later_tasks), {WORK}/Tnn/mutations.json (list of objects change, caught_by, caught: the Step 5 paragraph of T18 to T37 is made from it by the MUTATIONS marker; an unsafe section gets the new paragraph by hand), the section's narrative table 'Test | Guards | Missed without it' and every count or sentence the change makes false (Step 4 counts, Limits). The README (T37) states numbers that nothing reads: group F19 removes them; elsewhere do NOT chase them, only change the README sentences your group names. For T00 to T17 do the mutation check of your fix and report it, but do not edit their mutations.json or Step 5.
PLAN TEXT THAT IS NOT A TASK SECTION is made by the assembler and is never edited in the installed document: {P2}/assembly/templates/*.md (hand-written Markdown with {{{{name}}}} marks that the build fills: a number that the build can count is a mark and never typed), the Python text of {P2}/assembly/parts_front.py (the box for the owner, the Base paragraph, the glossary, the index, the executor text) and {P2}/assembly/parts_close.py (the entries of 'Refinements of the design spec', the amendments, 'Decisions made while planning', 'What is not verified', the evidence), {P2}/assembly/data/measured.json (re-measured by the build when src, tests or pyproject change), {P2}/final.json (the index: titles, depends_on, tests, notes; edit it only as your group says: exactly json.dumps(indent=1, ensure_ascii=False) with no final newline, assert the round trip first, keep a before-copy in {WORK}/patches/fixd-<group>/), and the owner questions: their source is {P2}/assembly/templates/close-questions.md (one block per question, '### Q. heading', keys Key, Status, Summary, Why, Example, Options, Recommended, Basis, Built, Meanwhile, Affects, Source; the NUMBER of a question is its position in the file, so a new question goes at the END and a withdrawn one keeps its place), and {P2}/assembly/data/owner_questions.json is derived from it by the build. After any plan-text change, and at the end of every group, run: bash {P2}/assemble.sh; echo "exit $?" (about 10 s, 40 s when the tree changed: it rebuilds the parts and the document under assembly/installed, never with --repo; it must exit 0, the four checks it runs name every problem). Section files are never edited in the installed document and never by editing the generated parts.
Specification (read only): the contract {CONTRACT} and the design {DESIGN}; the amended scratch contract {P2}/contract/CONTRACT.md (its section 14 amends everything above it; the lead adds numbered items there; you report changes under contract_changes); the notes of the writers {WORK}/relay.md and {WORK}/final_report_notes.md. The review's raw material: {REVIEW}/groups/<group>.json (the findings of your group in full: claim, evidence, proposed fix, reproducer) and {R}/ (the critics' reproducer scripts and probe files, named in the findings and in your brief; they were written against the tree as it stood before group F1; copy a script to {WORK}/fixd-<group>/ before you run it if it writes files, and read it first: a script may hold a path of its own copy).
Environment for sandbox runs (does not persist between shell commands, repeat it): export PYTEST_ADDOPTS='-p no:cacheprovider' RUFF_NO_CACHE=true; cd {PROJECT}; .venv/bin/python -m pytest ...; .venv/bin/python -m ruff check src tests. Plan tools need: {TOOLENV}. You are the only writer in the sandbox now; when you changed anything under the sandbox run the WHOLE suite (about 4,210 tests, 2 to 3 minutes; redirect its output to a file under {WORK}/fixd-<group>/ and read the last line) before you report green; a group that changed no file under the sandbox says so and skips the suite. Run long commands as one command at a time and read their exit status (echo "exit $?"): the shell tool sometimes drops part of an output.
Rules: CLAUDE.md applies (a test, helper, option or document is added only if something breaks or is missed without it; prefer one parametrized row to a copy; show evidence for a cut and say what stays unverified). Nothing in the project (src, tests) cites a section number of the design, the contract or the plan. No placeholders, no scratch paths in anything the plan quotes. No word that a file wrote may reach the model prompt outside a fence. Every quoted file ends with exactly one newline. Never retype code or output into a section: change the sandbox file, then update the section as described above. If a fix needs the design or the contract to change, do not edit them: describe the change under contract_changes (the lead records it as item 25 or later of the scratch contract section 14) and, if the committed contract text would contradict the code, name the exact lines under unverified. The owner's decisions stand: 'the defaults stay' (a default the plan recorded is not changed here; a class that the contract and design leave open is an owner question, never a silent fix) and T38 is run by hand by the owner.
Method, test first: (1) read each finding of the group and run its reproducer to see the wrong behaviour yourself; a finding you cannot reproduce is reported 'not reproduced', not fixed. (2) Add the failing test (extend an existing parametrized test or a data row of tests/data/rules; a new test file only if nothing fits) and watch it fail for the right reason. (3) Fix minimally at the cause; generalise to the class the finding names and say what the class covers; BEFORE a check gets stricter, run every example sentence and replay the project holds (tests/data/rules and forms, tests/replays, the end-to-end tests) and say what you checked: a false reject empties a report, so also write three or four plausible honest sentences of the class that must still pass and add the ones that guard something as Pass rows. (4) Whole suite and ruff green. (5) Mutation check of the fix: break the fixed behaviour in a way the new test must catch, confirm it does, restore; append each such change to {WORK}/<task>/mutations.json of the task whose section quotes the fixed file last (T18 to T37) and make the mutations list of {STATUS}/<task>.result.json identical. (6) Bring the records and the sections up to date as described, check the sections ({TOOLENV}; python3 {TOOLS}/check_sections.py --latest-per-file {SECTIONS}/T*.md must report 0 problems; bash {TOOLS}/stale_terms.sh {SECTIONS} must report 0), and if a derived file (one with a '# Origin:' header) changed, keep its header true and run python3 {P2}/tools/check_headers.py for its pair as {TOOLS}/gate.sh lists it; then bash {P2}/assemble.sh must exit 0. (7) Journal in {STATUS}/fixd-<group>.log: append one line when you finish each of reproduced, test red, fix green, records and sections done; on your first action read the journal and the sandbox, the machine can restart without warning and kills you but not the files; continue from the last line, never redo what is verified, never leave a half-edited file. If an edit is refused because plan mode is on, stop at once and return with green false and every finding 'not fixed on purpose' naming that reason; do not work around it.
Do not run the replay or the gate: the lead does. Return the structured result honestly: what you did not run goes under unverified."""

FIXED = {
    "type": "object",
    "properties": {
        "group": {"type": "string"},
        "findings": {"type": "array", "items": {"type": "object", "properties": {"id": {"type": "string"}, "outcome": {"type": "string", "enum": ["fixed", "not reproduced", "not fixed on purpose", "cut"]}, "note": {"type": "string"}}, "required": ["id", "outcome", "note"]}},
        "tests_added_or_changed": {"type": "array", "items": {"type": "string"}, "description": "test ids, and what each guards"},
        "red_confirmed": {"type": "boolean", "description": "each new or changed test failed before the fix, for the right reason (true when the group adds no test)"},
        "green": {"type": "boolean", "description": "the whole suite passed after the fix (true when the group changed nothing under the sandbox and says so)"},
        "suite_summary": {"type": "string", "description": "the pytest summary line of the whole-suite run, or 'not run: no change under the sandbox'"},
        "ruff_clean": {"type": "boolean"},
        "assemble_exit": {"type": "integer", "description": "exit status of bash assemble.sh at the end of the group"},
        "mutations": {"type": "array", "items": {"type": "object", "properties": {"task": {"type": "string"}, "change": {"type": "string"}, "caught_by": {"type": "string"}, "caught": {"type": "boolean"}}, "required": ["task", "change", "caught_by", "caught"]}},
        "files_changed": {"type": "array", "items": {"type": "string"}},
        "tasks_touched": {"type": "array", "items": {"type": "string"}},
        "sections_regenerated": {"type": "array", "items": {"type": "string"}},
        "contract_changes": {"type": "array", "items": {"type": "string"}},
        "cuts": {"type": "array", "items": {"type": "string"}},
        "unverified": {"type": "array", "items": {"type": "string"}},
        "final_json_notes": {"type": "array", "items": {"type": "string"}, "description": "for the lead: tasks whose modifies_existing or depends_on in final.json must change, and why"},
        "notes_for_later_tasks": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["group", "findings", "tests_added_or_changed", "red_confirmed", "green", "suite_summary", "ruff_clean", "assemble_exit", "mutations", "files_changed", "tasks_touched", "sections_regenerated", "contract_changes", "cuts", "unverified", "final_json_notes", "notes_for_later_tasks"],
}

GROUPS = [{"group": g, "title": titles[g], "brief": briefs[g]} for g in order]

script = f"""export const meta = {{
  name: 'analyst-iv-diagnose-fix-d',
  description: 'Fix the findings of the critique of the whole assembled plan, test first, one fix group after another in the shared sandbox, bringing the records, the sections and the plan text of every touched task up to date',
  phases: [
    {{ title: 'Fix', detail: 'one fixer per group, one after another: reproduce, failing test, fix, whole suite, mutation check of the fix, records, sections and plan text written again' }},
  ],
}}

const COMMON = {json.dumps(COMMON, ensure_ascii=False)}
const FIXED = {json.dumps(FIXED, ensure_ascii=False)}
const GROUPS = {json.dumps(GROUPS, ensure_ascii=False, indent=1)}
const REVIEW = {json.dumps(REVIEW)}

phase('Fix')
const fixed = []
const ONLY = (args && args.groups) || null
for (const g of GROUPS) {{
  if (ONLY && !ONLY.includes(g.group)) continue
  log('fix group ' + g.group + ': ' + g.title)
  const r = await agent(COMMON + '\\n\\nYou are the fixer for group ' + g.group + ': "' + g.title + '". The findings of the group, in full, are in ' + REVIEW + '/groups/' + g.group + '.json (read it first). The lead\\'s brief for the group (the triage\\'s instructions):\\n' + g.brief, {{ label: 'fix:' + g.group, phase: 'Fix', schema: FIXED }})
  if (!r) {{ log('FIXER FAILED for ' + g.group); continue }}
  fixed.push(r)
  log('group ' + g.group + ': green=' + r.green + ' red_confirmed=' + r.red_confirmed + ' assemble=' + r.assemble_exit + ' suite=' + r.suite_summary)
}}

return {{ fixed, failed: GROUPS.filter(g => (!ONLY || ONLY.includes(g.group)) && !fixed.some(f => f.group === g.group)).map(g => g.group) }}
"""
(P2 / "wf-fix-d.js").write_text(script, encoding="utf-8")
print("wrote wf-fix-d.js", len(script), "bytes;", len(GROUPS), "groups:", order)
