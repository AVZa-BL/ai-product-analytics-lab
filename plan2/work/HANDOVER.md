# Handover (kept current; read first after a container loss)

Updated 2026-12-27 18:55 UTC. LAYER 17 (T21+T22) DONE: gate PASS 3,070 passed, check_sections 101 blocks 0 problems; T22 depends_on gained T19 in final.json (work/check_deps.py audits imports against depends_on; its T07/T10 hits are false positives: later tasks modify those files); T21 edited two sentences of T20's tests/test_verify_claims.py. LAYER 16 (T20) DONE: 454 new tests, gate PASS 2,485 passed (after fixing T18's test_harness.py: ROW is now the named row evidence:1:D1-pass, in the sandbox and in sections/T18.md), check_sections 94 blocks 0 problems. LAYER 15 (T19) DONE: 784 new tests, gate PASS 2,031 passed, check_sections 89 blocks 0 problems. LAYER 14 (T18) DONE: 59 tests, gate PASS with 1,247 passed, check_sections 0 problems; work/relay.md holds the notes of finished tasks (python3 work/relay_add.py Tnn after each layer); tools/stale_terms.sh sections must print 0 hits after each layer.

State: R2 done. Sections T00-T17 (sections/T00.md ... T17.md) are re-based onto main's light slice 1 (07c17df) and replayed:
`bash work/replay_b.sh b T00 ... T17` gave 94 files, 94 commands, 0 output differences, 0 fatal, 1,188 passed; tools/gate.sh PASS;
the replayed tree equals rebase/reference/tree (apart from docs/). final.json has the editors' patches merged (check_final --contract 0/0,
check_coverage 0/0 against base2). The oracle exports are rebuilt in ground/oracle-reuse/data (ground/verify.md is the recount).

Next: R3, build the next layer with wf-build3.js: Workflow({scriptPath: P2/wf-build3.js, args: {layers: [18]}}) (layers 14-17 = T18-T22 are done; layer 18 = T23+T24;
layers 14..31 = T18..T38; T38 is manual). After each layer: check_contract, tools/gate.sh sandbox2/analyst-iv-diagnose sections,
check_sections --latest-per-file, add new derived pairs to tools/gate.sh, bash backup.sh "<label>". Partial replays after T25 and T32.
Then R4 (assembly, full replay, critique, fixes, mutation run) and R5 (phase F). Rules: rebase/RULES.md + REV8.md; owner decisions:
work/owner_decisions.txt; notes for the final report: work/final_report_notes.md; open owner questions are listed there.
Never overwrite analyst-iv-diagnose/docs/plans/2026-12-03-analyst-iv-diagnose-plan.md (the 33-task plan, commit 2f41465); the new plan goes to
...-replayable-plan.md. Watchdog trig_01LCCAuKpnLjaXwfCFAv3Hc3 (cron 32 */6 * * *) stays until the final report.

## Watchdog 2026-12-28 00:35 UTC
Layer 18: T23 built (result cached); the T24 writer stalled from 19:09 on 12-27 (last tool call unanswered, no process) and was stopped (task wdln57lqx). Backup fa76eb0. Resumed as task w2ed8e1em with resumeFromRunId wf_e5a04162-d8b, args {layers:[18]}. T24 journal (status/T24.log) says: tests written, red run saved, code written, green (149 passed); next step for the writer is mutations, then the section. After the completion notice follow the post-layer routine for T23+T24.

## Layer 18 (T23+T24) done, 2026-12-28 01:55 UTC
- T23 (checks 5 and 6): 107 tests + 7 rule rows, 71 of 71 mutations refused. T24 (report sections): 44 tests, 63 of 63 refused. No contract changes.
- First gate FAIL: `tests/test_cli.py::test_exit_statuses[trimmed]` (T24 typed `Diagnosis.dropped`; T10's test put the integer 1 there). Fixed in T24: `test_cli.py` quoted whole in T24 (one line, `DROPPED` from tests/test_report), T24 `depends_on` += T10, `modifies_existing` += test_cli.py. Backups in work/patches/L18/. Second gate PASS, 3,228 passed (work/gate-L18.out; first run work/gate-L18a.out).
- check_sections 107 blocks, 0 problems; stale_terms 0; check_final and check_coverage 0 and 0; check_deps: 9 hits, all false positives (later tasks modified T07/T08/T09/T10 files).
- Open for later: T23 note: T18's `fixture()` keeps the base fixture's gates for a recipe row (short, tiny, within, lean), so D8-within and D16-lean rows cannot fail until the harness recomputes gates for such recipes (fix in the harness when a row needs it; decide at T25/T26 or in the critique). `KIND_RULES` still read by nothing.
- Next: Workflow({scriptPath: P2/wf-build3.js, args: {layers: [19]}}) = T25 (cut line). Then partial replay (bash work/replay_b.sh NAME T00 ... T25, apply --rewrite output) and a review.

## Layer 19 (T25, the cut line) done, 2026-12-28 02:30 UTC
- T25: 42 tests + 65 rule rows run, 40 of 40 mutations refused; edits diagnose.py, cli.py, test_cli.py (quoted whole; its monkeypatched `trimmed` case is replaced by the real trimmed end-to-end run). Gate PASS 3,251 passed (work/gate-L19.out); check_imports 13 imports 0 problems; check_sections 113 blocks 0 problems; stale_terms 0; check_final / check_coverage 0 and 0; check_deps 11 hits, all the known false-positive kind.
- Seven contract changes of T25 recorded as item 10 of contract/CONTRACT.md section 14 and in work/final_report_notes.md (backup work/patches/L18/CONTRACT.md.before-T25). Relay has the T25 notes.
- Unverified (T25): AnthropicProposer never built in a test (stand-in); both replay files are hand-written; conditions_on_kept_set returns () until T29/T30; no real subprocess run of `python -m analyst_iv_diagnose --replay`.
- Next: partial replay `bash work/replay_b.sh c T00 ... T25` (log work/partial-c/log.txt; apply rewritten.md output to the sections), a read-only review of T18-T25 (work/review-T25/), then layer 20 = T26.

## 2026-12-28 04:35 UTC: review of T18-T25 done, fix run in flight
- Partial replay T00-T25 (work/partial-c): 0 fatal, 3 output differences (T21 Step 2 recorded failing lines and counts 282/286 vs 281/285 and "29 rows" vs 28; T21 Step 4 "58 passed" vs 48; T25 Step 2 collection-error lines 21/13 vs 22/15); whole suite at the end 3,251 passed. Only one of the three is auto-rewritable (work/partial-c/rewritten.md); the other two must be hand-edited in the T21 and T25 templates AFTER the fix run (the fixers change T25), then replay again.
- Review (work/review-T25/, summary in summary.txt): 42 findings; 20 confirmed, 1 unclear, 21 refuted (mostly "contract-literal closed word list").
- Routed without code: final.json T28 (free-text notice wiring in diagnose.py), T29 (where conditions 5 and 7 live; dead hook), T36 (D19 vs D8 looks phrase); CONTRACT.md 14 item 11; relay.md block "From the lead (after the review of the cut line)"; final_report_notes.md block "Review of T18-T25" (its "Fixed" and "docstring now says so" lines describe the fix run: CHECK them against the run's result before the final report). Backups of the edited files: work/patches/L19/.
- Fix workflow: wf-fix-cut.js, run wf_5c5c3a6d-e78 (task wbyd0m98y), groups G1 (D15 shape, T23), G2 (cli stderr one-line, hostile replay, year-0001, docx zlib, docstring, T25 Limits sentence), G3 (escape_prose, .part symlink), G4 (three test cuts, one pin). Not fixed on purpose: pipeline R1-05 (Provenance wording), fence R1-13 (metric named none; known since T16), tests R1-06 (two defensive branches).
- After the run: gate (bash tools/gate.sh sandbox2/analyst-iv-diagnose sections > work/gate-L19b.out), check_sections, stale_terms, final_report_notes check, replay again (replay_b.sh d T00..T25), hand-edit T21/T25 recorded outputs, backup, then layer 20 (T26).

## 2026-12-28 05:45 UTC: fix run of the review done (wf_5c5c3a6d-e78, 4 groups, 0 failed)
- G1 D15 shape in verify_reasons (T23; 15 of 15 mutations caught); G2 cli one-line stderr `cli._say`, hostile replay file exit 4, year-0001 dates (`tables.window_before`), docx zlib error, cli docstring reworded, no writability probe for --out (lead decision), T02 section edited; G3 escape_prose + `.part` created O_EXCL (no O_NOFOLLOW needed, EEXIST on a link; recorded as a cut); G4 grid 126 -> 14 rows, replay-format test deleted, no-repair row dropped, `has_brief` pinned.
- Independent check (mine, after the run): gate PASS, 3,169 passed (work/gate-L19b.out), ruff clean, check_imports 13/0, headers 0 problems, check_sections 113 blocks 0 problems, stale_terms 0, check_final --contract 0/0 (`python3 tools/check_final.py final.json --contract`), check_coverage 0/0, check_deps 11 hits (the known false-positive kind).
- final_report_notes.md "Fixed" line and CONTRACT 14 item 11 (b) agree with the run result; its sentence "recorded outputs of T21 and T25 re-recorded" is NOT yet true: replay d (bash work/replay_b.sh d T00..T25, started 05:39 UTC, now with --dump-bash work/partial-d/bash/<plan line>.txt) gives the actual output of every bash block; hand-edit T21 Step 2 / Step 4 and T25 Step 2 from it, replay e to confirm, then backup, then layer 20 (T26).
- Backup 38d3e40 (before the replay edits). tools/replay_plan.py gained --dump-bash (before-copy work/patches/L19/replay_plan.py.before).

## 2026-12-28 06:40 UTC: fix run verified, replay e of T00-T25 clean
- Replay d (05:39) found two defects of the fix run that the fixers' checks did not: T24's section quoted T25's tests/test_cli.py (G3 re-expanded the template; 30 collection errors at T24's state; fixed: T24.tpl.md and T24.md hold T24's own quote as literal text, taken from work/partial-c/plan.md) and a test string with an absolute scratch path (`/tmp/forged` -> `forged`, in the sandbox test_cli.py and T25.md). Hand-edits from the replay dumps: T21 Step 2 (five dict lines in PYTHONHASHSEED=0 order, 281 failed / 285 passed, 28 rows; T21.red.txt edited the same way), T21 Step 4 (48 passed), T02 Step 4 (72 passed), T24 Step 4 (183 passed). tools/replay_plan.py: --dump-bash and PYTHONHASHSEED=0 (before-copy work/patches/L19b/).
- Replay e (06:06-06:32, bash work/replay_b.sh e T00..T25): 140 files, 140 commands, 0 fatal, 1 output difference (T24 Step 4, 194 -> 183 passed; applied to T24.md), whole suite 3,169 passed = the sandbox; the replayed tree equals sandbox2. T25 Step 2 matches now. check_sections 113 blocks / 29 superseded / 0 problems. Not re-replayed after the T24 count edit (the next partial replay, after T32, covers it).
- Sandbox state: gate PASS 3,169 (work/gate-L19b.out; the `/tmp/forged` edit came after it: test_cli.py re-run in the next gate).
- Next: backup, then layer 20 = T26 (wf-build3.js, args {layers:[20]}).
