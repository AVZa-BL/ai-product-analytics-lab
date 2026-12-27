# After the design workflow's Verify phase ends (written 10:20 UTC, 2026-12-03)

State when written: design workflow wf_d6e9a3aa-cef (task wisp1jo4g): Outline, Judge, Merge, Contract done;
Verify running (agent a31d6c71126b2e947, started 09:58). final.json (written 09:54 by the contract agent)
holds contract_dir and contract_checks; `check_final.py final.json --contract` and `check_coverage.py` both 0/0.
Fallback trigger for the next check: none scheduled after trig_01E1ifpsFYPXDKQFv6fB3TPG fired at 10:11 (schedule a new one).

## Steps, in order

1. Read the workflow result (journal row 19 = verify result: defects, ready_for_build) and the completion notice.
2. The verify agent's coverage script left an untracked file in the REPO:
   analyst-iv-diagnose/docs/design/contract_rows.json (identical copy: plan2/verify/contract_rows.json).
   Deleted once at 10:18 (a stop hook asked to commit untracked files; not done: it is a scratch artifact, no script
   reads the repo copy). The verify script may write it again: re-check `git status --short` when Verify ends and
   delete it again (one explicit path, no wildcard). Never commit it.
3. `python3 tools/check_final.py final.json --contract` and `python3 tools/check_coverage.py` (both from plan2/).
4. Patch final.json with Python (assert count == 1 on every replace; json.dumps(indent=1, ensure_ascii=False)
   with no final newline is the file's exact form, checked byte for byte):
   a. real defects from Verify (each with a fix);
   b. `python3 work/late_notes.py --write` (appends the "Late imports (CONTRACT.md 10.2 and 10.3)" note to the
      writer_notes of T05, T07, T08, T09, T10, T14, T15, T17, T24, T25, T27, T28, T32, T34; idempotent; it
      refuses to run unless final.json is exactly json.dumps(indent=1, ensure_ascii=False), no final newline);
   c. add user_decisions entry Q3: the two gate.state texts that print "(9.1)" (CONTRACT.md 12 item 1):
      default = printed exactly as the committed contract writes them; recommended = keep for now, drop " (9.1)"
      in the commit that deletes the design (one edit in hypotheses.py or gates.py + the tests of T28 and T35);
      tasks_affected T28, T35;
   d. re-run check_final --contract and check_coverage (0/0).
5. wf-build.js already carries the read-first line for CONTRACT.md 0, 10.2, 10.3, 11.2 (offline scenarios re-run OK
   at 10:16; backup of the version before: work/patches/wf-build.js.before-contract-note).
6. Dry run: Workflow({scriptPath: <P2>/wf-build.js, args: {layers: [0], ownerDecisions: <text below>}}), inspect the
   T00 section (sections/T00.md), `bash work/replay_partial.sh t00 T00`; then the full build (no `layers` arg).
7. Remember for the final report to the owner (relay, do not ask): the three recorded assumptions + the 15 defaults of
   CONTRACT.md section 12 + the verify defects fixed + what is unverified (no live run; word-class false-reject rate).

## ownerDecisions text for the build (no real owner answers exist yet; these are recorded assumptions)

Recorded assumptions (final.json user_decisions; the owner can overturn them): (1) the design and the contract stay
in the repository until the live run is recorded and are deleted together with the plan in the commit that records it;
no committed code, test or README cites them (CONTRACT.md 0.2). (2) The gate.state of a closed event follows the
contract's gate row with "relations not computed" first; ev3 (Halloween) reads
`closed: the campaign has no product test (9.1)` on file sets B and C and `closed at condition 4` on set A.
(3) The two gate.state texts that print "(9.1)" are printed exactly as the committed contract writes them
(CONTRACT.md 12 item 1). Step 5 of every task is one paragraph made from work/<id>/mutations.json (decision 14).

## Progress log (written after the Verify patches)

- 2026-12-03 ~11:40 UTC: steps 1 to 4 done. The nine Verify defects are fixed by work/patches/patch_verify_fixes.py
  (anchors asserted once each; backups work/patches/final.json.before-verify-fixes and CONTRACT.md.before-verify-fixes):
  1 (major) the premise step of prepare moved to T17 (T17 edits diagnose.py and depends on T10, est 320; T25 est 220,
  depends on T17; T18's harness always passes the brief and builds PremiseQuotes by hand; T10 says prepare reads the brief;
  CONTRACT.md 10.2 row, module map and 11.1 row 1); 2 spec_refinements[0] (#18 to step 6 by H02, #151 at step 5, 65/30/5/65);
  3 T18 note on the oracle labels and the stale step_guess; 4 T16 schemas.py empty diff; 5 T19 figures.py (3 adapted names,
  _COUNTED new, _EXEMPT instruction, slice 1 sizes 694, 1,079, 1,080); 6 T02 (22 definitions: 7 kept, 2 adapted, 13 dropped,
  1 new, all named; read_table refuses the eight messages of contract 2.1 only); 7 T32 est 175; 8 T37 Decisions section and
  T38 closing step (delete design, contract and plan, drop " (9.1)" in the same commit); 9 T11 tolerance 0.001 (46.8145 is a tie).
  User decision Q3 added. late_notes.py --write: 16 rows, 13 tasks (T25 no longer has a late note).
  Checks after the patches: check_final --contract 0/0 (39 tasks, 32 layers, 10,894 source lines, 8,064 before the cut = 74%),
  check_coverage 0/0, contract compile, ruff, check_contract (201 public names), mypy (38 files), check_layers (37 modules,
  91 imports, 10 layers, 16 late), check_constants (353 comparisons) all pass.
- Known limits that stay (from Verify's coverage_gaps, relay in the final report): the 487 forms of design 13 exclude the five
  coincidence forms of the Share row and the loose range forms (they run only through the example rows); cause kinds
  release_content and other_external, segment_holds_movement, four registered lists, D6 and D14 are named only in writer notes;
  parameters 16 cites, 51 sentences, 10 per dimension, 6 steps and SECTIONS/SECTION_RULES are found by value, not by name.
- Next: dry run of wf-build.js on layer 0 (args {layers: [0], ownerDecisions: <text above>}), then the full build.

- 11:32 UTC: dry run of wf-build.js on layer 0 finished (run wf_0c7dabc1-20c): T00 built (27 tests green, ruff clean, 57 hand-made
  changes all refused, 0 contract changes, 7 unverified items). My own partial replay (bash work/replay_partial.sh t00 T00): 6 files
  written, 1 copied, 1 patch applied, 6 commands, 0 output differences, 27 passed, exit 0. One defect found: the writer's heading
  differed from final.json's title (build_parts.py check_stale would stop); fixed in sections/T00.tpl.md and T00.md, and wf-build.js
  now gives every writer the exact title (work/patches/patch_build_titles.py; backup work/patches/wf-build.js.before-titles); the
  layer-0 note no longer asks for a root README patch (T37 owns it). Offline stub scenario re-run OK.
- 11:32 UTC: FULL BUILD launched: Workflow task wbby2y95j, run wf_3aaa91eb-3fe, script plan2/wf-build.js, same ownerDecisions text, no layers arg
  (layers 1 to 31 build; T00 is skipped as done). It ends with Integrate -> plan2/integration.json. Restart-safe: on a restart relaunch
  the same script and args (a finished task has status/Tnn.result.json and sections/Tnn.md). Duration estimate: a day or more.
- Next after it finishes: bash plan2/assemble.sh; replay in the background (PLAN_PROJECT=analyst-iv-diagnose python3 plan2/tools/replay_plan.py
  <plan> --repo plan2/base --root <fresh dir> --compare plan2/sandbox --report <report.json>); python3 plan2/tools/record_replay.py <report> <round>;
  assemble again (digest must match); then commit and push only after a clean replay; then wf-critique.js and wf-fix.js.

### The exact ownerDecisions text passed to the full build (copy it unchanged when relaunching)

Recorded assumptions (final.json user_decisions Q1 to Q3; no real owner answer exists yet and the owner can overturn each): (1) the design and the contract stay in the repository until the live run is recorded and are deleted together with the plan in the commit that records it; no committed code, test or README cites them (CONTRACT.md 0.2). (2) The gate.state of a closed event follows the contract's gate row with 'relations not computed' first; ev3 (Halloween) reads `closed: the campaign has no product test (9.1)` on file sets B and C and `closed at condition 4` on set A. (3) The two gate.state texts that print '(9.1)' are printed exactly as the committed contract writes them (CONTRACT.md 12 item 1); the live-run task's closing step drops ' (9.1)' in the commit that deletes the design. Step 5 of every task is one paragraph made from work/<id>/mutations.json (decision 14). Fifteen defaults of CONTRACT.md section 12 are taken as written there.

Watchdog: trigger trig_01LCCAuKpnLjaXwfCFAv3Hc3 (every 2 hours at minute 32, fires into this session). Delete it when the build, assembly and replay are done.

- 12:34 UTC watchdog #1 (trig_01LCCAuKpnLjaXwfCFAv3Hc3): build alive (agent jsonl written within 2 min, container up since 00:17), repo clean, 1 of 39 result files.
- 12:46 UTC layer 1 finished: T01 (case files moved into tests with an md5 guard; 9 tests; 56 hand-made changes, 55 refused, M56 case_numbers
  constant refused by no test) and T02 (door, table reader, copy-drift scan; 45 tests; 134 changes all refused). contract_changes: none for both.
  Layer 2 (T03, T04) started 12:48.
  Items to carry into the critique and the final report (not defects of the build, decisions of the writers):
  * T02 note 5: `Table` keeps no row numbers, so a typed reader that cites `row <n>` by position (index + 2) names the sheet's row only when no blank
    row comes before it; CONTRACT.md 2.1 says "a blank row counts" for read_table's own messages only (they are numbered from the physical record).
    Same behaviour as slice 1. A fix would add a field to `Table` and change the stub (T02 reader, T03..T08 readers, their tests). Critique lens: row citations.
  * T02: texts['brief'] is '' (key present) for a Word brief; inputs.py counts are 5 same / 7 adapted / 4 dropped (task text said 5/9/2).
  * T01: nine tests in six functions (the task text said one md5 test): the writer defends each as a guard of tests/case_data.py, which serves every later test
    (critique lens: tests that earn their place, CLAUDE.md rule). gen_retention.py gained write(out, rows) and COLUMNS (no output byte changes);
    the four old scripts under docs/design are removed by `rm` in step 3 and staged by step 6's git add.
  * Both writers declined to rename the chat (only the lead renames, at the very end).
- 12:48 UTC: partial replay of T00 T01 T02 started in the background (bash work/replay_partial.sh t00-t02 T00 T01 T02; log work/partial-t00-t02/log.txt;
  the replay is background task bw4jcydc7; the earlier wait for layer 1 was bb6hfltt4, already finished).
- 12:50 UTC partial replay #1 of T00 T01 T02: 17 files, 1 copy, 1 patch, 17 commands, 81 passed (27+9+45), 0 fatal, ONE soft difference: T02's quoted red
  output has `/usr/lib/python3.12/importlib/__init__.py:90` (the writer replaced the machine-specific path by sed; T01 left such lines out instead).
  Fix, once for every later writer: tools/replay_plan.py normalise() now maps any `<prefix>/lib/python3.N/` to `/usr/lib/python3.N/` on both sides (backup
  tools/replay_plan.py.before-libpath; checked on four spellings: recorded, pytest-relative, absolute, scratchpad). Re-run of the same partial replay: task byzm65xx6.
- work/peek.py: compact look at new result files (python3 work/peek.py [--all] [--mark]); use it at each watchdog wake and mark what was read.
  Marked as seen at 12:51: T00 T01 T02.
- 12:54 UTC partial replay #2 of T00 T01 T02 (same document, digest 48cad62408379780 unchanged): 17 files, 1 copy, 1 patch, 17 commands, 81 passed,
  0 output differences, 0 fatal. The normalisation was the only defect. Next: wait for layer 2 (T03, T04), peek, replay T00..T04 cumulatively.
- 14:07 UTC layer 2 finished (watchdog #2 due 14:32): T03 (parameters and location grammar: 203 tests, 73 of 75 hand-made changes refused, 0 contract changes)
  and T04 (periods and run header: 184 tests, 192 of 193 refused, 0 contract changes). Peek marked T03 and T04 as seen. Repo clean at de21013, load 0.05.
  Items to carry into the critique and the final report:
  * T03 not refused by any test: (a) `parse` compares key order with `<=` in place of `<` (check whether a repeated key is refused elsewhere: if yes the change is
    equivalent, if not it is a hole); (b) the `note` of the `n_min` row emptied (prose quoted as data, pinned by no test).
  * T03 sizes: 700 source lines against est 240, 350 test lines against 320 (tables as data); 203 tests for two modules (critique lens: tests that earn their place).
  * T03 chose the classes of eight statistics that the contract does not name (parameters `value`, split `base`, `current`, numerator/denominator ones,
    `denominator_change_pct`); the typed tables were compared once with the contract by a script that is not part of the plan.
  * T04 sizes: periods.py 133 + header.py 343 lines against est 210 together; tests 240 + 455 against 380. One equivalent change kept (a header number may be empty).
  * T04 untested: shift forward and past 9999-12-31, parse_day has no direct test, behaviour on Python other than 3.12.
  * T03 deviation 1 repeats the T02 importlib-path sed: covered by the normalise() rule (check in the replay).
- 14:08 UTC cumulative partial replay of T00..T04 started in the background (bash work/replay_partial.sh t00-t04 T00 T01 T02 T03 T04; task bxwa0wesn;
  log work/partial-t00-t04/log.txt). Layer 3 (T05) running since ~14:07.
- 14:12 UTC partial replay of T00..T04 (cumulative): 25 files written, 1 copied, 1 patch, 27 commands, 0 output differences, 0 fatal, whole suite 468 passed
  (27+9+45+203+184), blocks digest 63815cc737467a42, exit 0. The importlib-path sed of T03 is covered by the normalise() rule. Next partial replay: at T09
  (the readers), then T17, T25 (cut line), T32; the full replay after assembly. At each layer: python3 work/peek.py --mark.
- 16:10 UTC layer 3 and 4 finished: T05 (breakdown reader and the four live data checks: 79 tests, 168 of 173 hand-made changes refused) and T06 (additive
  contribution and shares: 39 tests, 90 of 90). Peek marked both as seen. T07 started ~16:10. Repo clean at de21013.
  * T05 not refused: three lines of the ratio/funnel stopgap (T11 replaces them), the nine families of a failed check, and the choice of the first total row
    (the contract is silent). Deviation 6 (first total row of a period) is a plan default: add to the critique lens "defaults the contract leaves open".
  * T05 unverified 4 shows the known row-number limit in a message (the row numbers of a typed reader are the table's index, not the sheet's, after a blank row).
  * T06 reported THREE CONTRACT CHANGES; my decisions (checked against the committed contract line 192 and 388 and CONTRACT.md 10.3 item 2):
    1. residual comment of the stub: right, the contract says `delta` minus `sum(delta_i)` (the total row's change minus the parts'): stub comment fixed.
    2. cuts comment: right (the number of dimension values folded into (other)): stub comment fixed. Both edits in contract/src/analyst_iv_diagnose/decompose.py,
       comment text only (backup work/patches/decompose.py.before-T06-comments; check_contract: 37 modules, 201 public names, run with
       PYTHONPATH=base/analyst-iv/src:contract/src).
    3. the five functions ratio_splits, total_effects, two_factor_split, shapley, funnel are left out of decompose.py until T11: accepted, it is CONTRACT.md 10.3
       item 2 ("nothing committed raises NotImplementedError"); the four dataclasses are declared by T06 because computed_table imports them. T11 must add only
       the functions (relayed to T11 in its writer_notes). The stub file keeps the five functions (the contract of the finished module).
  * The writers do NOT update contract/ themselves (the prompt's write rule lists only status, sections, work) and the build script does not show a writer
    the reports of earlier writers. Fix, without touching the running script: work/notes_of.py (prints the files, contract changes and notes of finished tasks:
    `python3 work/notes_of.py --for Tnn`) and work/relay_notes.py (`--write`: appends to the writer_notes of every task that has not started (a) a pointer
    sentence to notes_of.py, once, and (b) the notes and contract changes that name that task; atomic write of final.json in its exact form). Run after every
    peek: `python3 work/relay_notes.py --write`. First run ~16:14: 5 tasks got relayed notes (T10, T11, T27, T32, T34), 31 got the pointer; T07 had started.
    check_final --contract 0/0 and check_coverage 0/0 after it (backup work/patches/final.json.before-relay-notes).
  * T06 deviation 1: the writer cut tests of behaviours its entry lists (swap symmetry, the W0 pair movement 5,681 to 5,688.7, the one-segment drop as a scenario,
    and a split ...): critique lens 'behaviours the entries list that no test asserts' (CLAUDE.md prefers fewer tests; check whether a later example covers them).
  * T06 unverified 1: the three Adtributor vectors (the paper's Tables 2 to 4, as the test comment says) could not be checked against the paper offline: check now.
- ~16:16 UTC fact check of T06 unverified 1 (the Adtributor vectors): the paper is Bhagwan, Kumar, Ramjee, Varghese, Mohapatra, Manoharan, Shah, "Adtributor:
  Revenue Debugging in Advertising Data", NSDI 2014 (https://www.usenix.org/system/files/conference/nsdi14/nsdi14-paper-bhagwan.pdf, read through Tavily extract).
  Tables 2 to 4 give exactly the vectors of tests/test_decompose.py (data center X 94/47, Y 6/3; advertiser A1 50/24, A2 20/21, A3 20/4, A4 10/1; device PC 50/49,
  Mobile 25/1, Tablet 25/0; totals 100 and 50), and Equation 4 is EP = (A_ij - F_ij) / (A - F), which the test asserts (0.94/0.06, 0.52/-0.02/0.32/0.18,
  0.02/0.48/0.50; the paper says EP may exceed 100% or be negative and sums to 100%). So the unverified item is resolved; the writer's labels ad1..ad4 stand for A1..A4.
  For the fix stage: the Limits sentence of the T06 section that says the paper could not be read offline can now say the vectors were compared with the paper
  (lead, 2026-12-03; remaining unverified: the paper's own Tables are what the test copies, the code was not compared with the paper's algorithm).
- ~16:20 UTC PROCESS RESIDUE found while reading T06 as its reader would: sentences that tell how the plan was produced ('not run by the writer of this section'
  in the Limits of T04, T05 and T06; 'typed from the notes of this plan', 'the writer could not read the paper offline', 'as the stub's old comment said' in T06).
  T00 to T03 are clean. Fixed by hand in sections/T04, T05, T06 (.md and .tpl.md; backups work/patches/sections-before-residue/), check_sections 0 problems.
  Prevention: tools/check_sections.py now scans the prose (outside fences) for the phrases of PROCESS and counts a hit as a problem (tested: the six old
  sentences give 7 hits, the fixed sections 0; backup tools/check_sections.py.before-residue); relay_notes.py also appends a 'Form rule from the lead' to the
  writer_notes of every task that has not started (31 tasks, T08 to T38; T07 had started). Open for the critique: a lens for process residue in all sections
  (the phrases outside the checker's list), and the plan prose that cites 'the notes' for data (T03, T04: many 'notes' are the parameters' note column: fine).
- Watchdog 16:32 fires into this session: do its four steps (liveness, repo clean, one line of progress).

## Layer 5 (T07, the case ledger and the data gate), seen 18:15 UTC
- T07 finished 18:09 (started 16:11): 101 tests green, ruff clean, 213 of 221 hand-made changes refused (8 not refused, each with a reason), no contract changes reported. T08 started 18:10 (so T07's notes reach T09 onward by relay and by the pointer, not T08).
- Relayed T07's notes 1 to 6 and 10 to T12, T14, T15, T17, T27, T28, T32, T34 (`relay_notes.py --write`, 8 tasks). Notes 7, 8, 9 name no task; the pointer (`notes_of.py --for Tnn`) shows them to every dependent.
- Fixed by hand in T07.md and T07.tpl.md (backups in work/patches/sections-before-residue/*.before-base-pair): the first Limits bullet cited "the contract's about 150" entries. The committed contract has no such figure; it came from the task entry's own estimate (movement 8, splits 2 x 21 + 12 per window). The writer built the movement and the splits for the current pair only because the typed results carry no window (stub `Computed` has no base-pair field; the base window's own change is a `range` entry of the total, contract 4.2). The bullet now starts at the `daily` series. 98 entries: parameters 20, windows 10, checks 10, movement 4, splits 54.
- Open for the critique (a lens on "entries the contract's families list"): does any example sentence cite a `movement` or `split` entry with `win` W0? Contract 3.1 allows `win` W0 for every key list, but only `range` (the total, no onset) and `lifecycle` say W0 entries exist. I found none by reading; the lens has to check by running the 165 sentences once printing exists (T25 and later).
- T07 deviation 2 added a public name `NOT_YET` to computed_table.py that the stub lacks (not reported as a contract change). The relay tells every task that takes a family out of NOT_YET. Stub not edited (scratch only).
- Unverified items to keep in mind (they are in Limits already): Gates.range placeholder until T14/T15; the five log blockers produced by T27; 17 of 23 blocker codes not produced yet (shape-only tests); wording of the 23 blocker texts is the task's choice (contract gives code, condition and input only); an input containing "; checkable with: " is untested.
- Wait `b6prfmwhu` (T09 result) ended at its time limit, no harm. Re-armed below.

## Partial replay T00 to T07 (18:15 to 18:23 UTC): 1 output difference, fixed
- `bash work/replay_partial.sh t00-t07 T00 ... T07`: 35 files written, 1 copied, 1 patch applied, 42 commands, 0 fatal, whole suite 687 passed, digest b93de48258562640. One soft difference: T07 Step 2 (red run) quoted `tests/test_computed_table.py:16: in <module>`; the replay of the final test file gives `:17:` (the writer added `NOT_YET` to the import list after recording the red run; test_gates.py:13 was right). I reproduced the real red output in the replay root (implementation files moved aside, then restored) and it matches the corrected text line for line.
- Fixed in sections/T07.md and sections/T07.red.txt (the template includes the red.txt file; backups work/patches/sections-before-residue/T07.*.before-red-line). Not re-expanded with embed.py (its RUN markers would run against a sandbox that T08's writer is changing); .md and .tpl.md stay consistent because the tpl only includes the red.txt.
- Expect the same defect again whenever a writer edits the imports of a test file after the red run (a traceback line number or a failed/passed count shifts). The replay finds it; fix by hand from a real run, as here. No writer rule added (a re-record would need the implementation moved aside, which is unsafe for tasks that modify existing modules).
- The T09 partial replay (T00 to T09) will re-test the T07 fix.

## Layer 6 (T08 "Tables printed by code"), seen 20:17 UTC (T08 finished 19:56:47; T09 started 19:57:55)
- Result: 52 tests (18 test functions), green, ruff clean, quote check clean, red confirmed, 89/89 hand-made changes caught, 7 cuts, 1 source file.
  examples_passing 0 (no harness reads the tables yet; expected until T25). Unverified: no Markdown renderer was run on any output;
  the private blank-character table is compared with slice 1's only once by a script (no test); copy-drift test ran on tables.py header by logic only;
  hand-made changes not exhaustive (heading branch of the block-start marker, nine-digit list number, a range cut short at one end);
  the bracketed reason and the contribution head are the task's defaults (not compared with an example).
- ONE CONTRACT CHANGE (to list in the final report with T06's three): blocker line. CONTRACT.md 12 item 2 said the printed line is
  `- <code>: <text> Clears with: <input>.`; 22 of the 23 default texts end without a stop, so the line now adds a full stop after a text that has none
  (a text that ends with one keeps it). The committed contract says only "code, text and clearing input" (D17), so the layout is the plan's own default.
  No task entry pins the old line. The stub `tables.py` of the scratch contract is not edited (sandbox is the truth).
- Notes relayed (relay_notes.py --write): T19 (note 2), T24 (notes 2, 3), T12 and T34 (note 5, routed by hand through EXTRA_ROUTES in relay_notes.py:
  movement_table must grow the `change_pp` column of a rate movement (T12) and the `age` key (T34)). T09 already started (pointer covers note 1).
  Note 4 (split_tables does not filter by `win`; "the task that writes the splits of the base window") is NOT routed: no task writes W0 movement/split entries
  (T07 limit; T34 writes W0 retention cells only). CRITIQUE QUESTION (still open): does any example sentence cite a W0 movement or split entry?
- DEFECT FOUND AND FIXED: T08's prose cited 'contract 7.6' and 'contract 10.2' (twice): sections of the planning's CONTRACT.md, not of the committed contract
  (0.3 of CONTRACT.md says 'contract N.M' means the committed one; committed section 7 stops at 7.4, section 10 has no subsections). Also 'contract 3.6, 7.6 and 9.1'
  was the scratch numbering (scratch 3.6 = Withholding; committed 3.6 = Limits; scratch 9.1 = diagnosis.md; committed 9.1 = Cause table).
  Fixed in T08.md and T08.tpl.md (backups work/patches/sections-before-residue/T08.*.before-contract-cites): 'contract 3.5, 9.5 and 10'; '(T24)' twice; the Limits
  bullet now says the contract words a blocker line only as code, text and clearing input (D17).
  Prevention: check_sections.py has a CITE rule (a number after 'contract' must be a heading of the committed contract in base/; 0 problems on T00-T08 now,
  3 on the pre-fix T08; it does NOT catch a number that exists in both with different meanings: critique lens). relay_notes.py appends the same rule to the
  writer_notes of every not-started task (T10-T38, 29 tasks). T09 (running) did not get it: check its prose with check_sections when it finishes.
- Critique lenses to remember (added): 'contract N.M' cites whose number exists in the committed contract but means something else; the glossary's two meanings of 'contract'.
- Backups: work/patches/{relay_notes.py.before-extra-routes, relay_notes.py.before-cite-rule, check_sections.py.before-cite-rule, final.json.before-t08-relay, final.json.before-cite-rule}.

## Partial replay T00 to T08 (20:21 to 20:30 UTC) and checks of T08, 20:30 UTC
- Replay t00-t08 (digest 0abdff05b7c6ce15): 37 files written, 1 copied, 1 patch, 47 commands, 0 output differences, whole suite 739 passed.
  One FATAL, and it is not a defect of T00 to T08: "only in sandbox: analyst-iv-diagnose/tests/blanks.py" (created 20:14:14 by the running T09 writer: a copy of
  slice 1's tests/blanks.py). LESSON: a partial replay compares the WHOLE sandbox tree, so while a writer runs it always flags that writer's files; read such a
  report as clean when the output differences are 0 and "only in sandbox"/"contents differ" name only files of running tasks. (My earlier note that extra sandbox
  files are ignored was wrong: the earlier T00-T07 replay was clean only because the T08 writer had not created files yet.) Redo as t00-t09 when T09 is done.
- T08 mutation spot check (work/spotcheck_t08.py, private copy, never the sandbox): static 89 of 89 changes apply once, differ and compile; control 52 passed;
  13 of 13 sampled changes (every 7th) refused by a failing test. NOT re-run by me: the other 76 (they rest on the writer's recorded run work/T08/mutation_runs.final89.jsonl).
  NOTE: the writer's own harness (work/T08/mutate.py) edits the SHARED sandbox tables.py in place: never run it while another writer is active.
- My status message at 20:3x said "20:35 UTC": the clock was about 20:27. Harmless, corrected here.
- Review workflow wf_2a44d263-00e (task w1w1w48vs) started 20:3x: read-only conformance review of T07 and T08 against the committed design and contract, 5 lenses
  (forms, withholding, escaping, economy, ledger) with two skeptics per major/minor finding; briefs in work/review-t08/. Output: a list of findings with
  verified = confirmed/disputed/refuted. What to do: read each confirmed or disputed finding myself against the committed text; patch T07/T08 only when the defect is
  certain and local (backups first, patch .md and .tpl.md identically, keep the code and the quoted blocks equal: a code change needs the sandbox changed and the
  tests rerun, so prefer a Limits line or a note to the later task unless the executor would build something the committed text forbids);
  everything else goes to the critique list. The W0 question (lens ledger) settles whether the base-window movement/split entries are needed.

## Critique workflow extended (20:40 UTC)
- wf-critique.js now has 17 lenses (was 14): added `citations` (every contract N.M / design N / rule id / number quoted resolves and means what the plan says; the working
  contract's numbering differs from the committed one), `cross-task` (an early "not built here" that a later task changes, same fact with two values, patches that cannot
  apply to the latest quoted text, placeholders no later task replaces, command order, a sample of ten hand-made changes of three tasks re-run) and `defaults` (every
  default taken where the committed text is silent: table of all, told to the owner or not). Backup: work/patches/wf-critique.js.before-three-lenses. Syntax ok;
  all six stub scenarios (normal, none, lensmissing, split, triageleft, triagebad) behave (17 lenses, 52 labels in 'normal').

## Layer 7 (T09 "Report: Markdown and JSON writer"), seen 21:24 UTC (T09 finished 21:23:55; T10 started 21:25:47)
- Result: 58 tests (19 test functions), green, 100 of 101 hand-made changes caught (the one not refused, `Path.replace` for `os.replace`, is the same call), a line tracer found
  267 of 267 lines of report.py run; creates report.py, tests/test_report.py and tests/blanks.py (a copy of slice 1's). Two cuts decided and told in Step 5.
- CONTRACT CHANGE (list in the final report with T06's three and T08's blocker-line full stop): `report.Diagnosis.notes: tuple[str, ...] = ()` holds what was not read, which Inputs prints
  after the files. The committed contract names no such field.
- Deviations from the task entry (all told in the section): report.py's header lists 2 same and 14 adapted definitions (the entry said 22 kept and 24 adapted: the others are not in this file);
  the JSON has `sentences` [], `dropped` [], `verification.rules` [] and `mapping.closed_sets` null until T24; a JSON check row is {name, state, reason, needs}; `_attempt_line` has no
  picture form; two default texts for unused-key notes; the 12-platform report-level test and the no-model headline row were cut (evidence in Step 5).
- GAP FOUND AND FIXED (task list): render_markdown hard-codes its sections, and T12, T14, T27, T28, T29, T32 and T34 add tables that diagnosis.md must print, but only T24 was an editor
  of report.py (and T24 lacked tests/test_report.py). work/amend_final_t09.py (idempotent, run 21:29): report.py added to modifies_existing of those seven, report.py and
  tests/test_report.py to T24's, plus a self-contained "Report wiring, from the lead (after T09)" note on the eight (call the new table from render_markdown in report order, under its heading;
  do not edit test_report.py: T24 alone does; test the heading, its place and lines in your own test file). check_final --contract 0/0, check_coverage 0/0 (39 tasks, 32 layers).
  Backup: work/patches/final.json.before-t09-relay (taken before BOTH the relay and the amendment). Diff checked: only writer_notes and modifies_existing of T12, T14, T24, T27, T28, T29,
  T31, T32, T34 changed, none of them started.
- Relay (relay_notes.py --write, 21:28): T09 note 4 -> T12, T14, T27, T32, T34 and T24; note 3 -> T24; note 7 -> T24, T28; note 8 -> T24; note 5 -> T31, T34. EXTRA_ROUTES now also has
  ("T09","note",2)->T10, ("T09","note",7)->T24,T28, ("T09","note",8)->T24. T10 STARTED 21:25:47, before the relay, so its entry lacks T09's notes 1 and 2 and contract change 1; T10's writer sees them through
  `notes_of.py --for T10` (checked: it prints "===== T09 Report" with note 1), which its entry tells it to run before writing a test. CHECK WHEN T10 FINISHES: diagnose.py passes `notes=inputs.notes`
  and `parameters=PARAMETERS`; builds `must_hold` from tables.blocker_line(b) for each of gates.blockers_printed(gates) plus the free-text notice; calls report.missing_blockers(render_markdown(d), must_hold);
  a non-empty result is a RuntimeError, exit 3, no file written; DiagnoseResult.status agrees with the report (needs_answers / trimmed / ok).
- Prose residue of T09 read in full (non-code lines 1-37, 978-1005, 1440-1469): check_sections 0 problems (PROCESS and CITE rules); "contract 8.5 and 9.5" resolves and means what T09 says
  (the committed 8.5 holds D17, "the final text is checked to hold every line printed"; 9.5 is Blockers; "contract 10" is Printed by code); Step 5 is the standard expansion plus the task's own paragraphs;
  the Limits are about the project (no "did not run the whole suite"); the duplicated header dictionary is told in the Limits ("built here and in mapping_block by two copies of one dictionary").
- Critique list (new): (1) the header-values dictionary exists twice (tables.mapping_block, report._header_values; the HEADER constant of test_report.py is a third copy) - whoever adds a header key edits
  all; minimalism item. (2) T09's tests/blanks.py (slice 1's table) next to T08's private blank table in tables.py. (3) render_markdown's section list as a hard-coded tuple vs a registry (now
  bounded by the wiring note). (4) T09's JSON gives `closed_sets` null, `sentences` [] until T24: T24 must fill them. (5) `report._default` converts only Fraction.
- Background jobs armed 21:30: partial replay t00-t09 (bpcdkicfu), wait for status/T10.result.json (bvlmcfmpj; capped at 2 hours; the watchdog fires every 2 hours).

## The W0 question, settled from the committed text (21:33 UTC; my own reading, the ledger lens of the review will be compared with it)
- Committed contract 3.4 (rows `movement` and `split`): keys `metric`, `win`, `seg`/`dim`, ...; neither row mentions W0. Only `range` ("For the total (`W1`, `W0`; `W0` has no onset)"), `lifecycle`
  ("`win` (`W1` the transition base to current, `W0` the one before)") and the base-window check of 4.3 ("Base window (`W0`): the same rank for the base window's own change, for the total, with no onset")
  write W0 entries; the blocker `base_window_unusual` (9.5) reads the W0 range entry; 3.3's `windows` field of a sentence may be `W1`, `W0` or none.
- All 13 mentions of "W0" in the committed contract were read (lines 7, 9, 30, 100, 134, 141, 161, 170, 228, 268, 322, 434, 600): none is an example sentence, a battery row or a rule that cites a W0 `movement`
  or `split` entry. The design has no W0 sentence either. CONCLUSION: T07 writes W1 only for `movement` and `split`, which the committed text requires; T08's `split_tables` not filtering by `win`
  is harmless; no task needs to write base-window movement or split entries. The critique question "does any example cite a W0 movement or split entry" has the answer no (still ask the `coverage-contract`
  lens to confirm with a script over the 165 sentences).

## Partial replay T00 to T09 (21:29 to about 21:36 UTC), read 21:37 UTC
- Digest 1411bec2987845b4: 39 files written, 2 copied, 1 patch applied, 52 commands run, 0 output differences, 0 fatal problems, whole suite at the end 797 passed (739 of T00-T08 + 58 of T09).
  Clean, and no "only in sandbox" file (the T10 writer had written nothing in the project tree yet). Report: work/partial-t00-t09/report.json.
- Confirmed by the committed case: case/case_numbers.py (line 139) computes W0 only as the range check of a series (position and median of the base window's own change); no other W0 quantity
  appears in the case folder. The W0 question is closed (see above).

## T09 mutation spot check (21:40 UTC, work/spotcheck_t09.py)
- Static: 101 of 101 changes of work/T09/mutants.py apply once, differ and compile. Dynamic (private copy under work/spot-t09/, never the sandbox): control passes (58 tests), every 7th change (15 of 101)
  run with `pytest -x tests/test_report.py`; first run exited 0 (= control passed, all 15 refused by a failing test) but its output was lost (the redirect file lay inside the folder the script wipes: my slip);
  second run writes work/spotcheck-t09.out. NOT re-run by me: the other 86 changes (they rest on the writer's record work/T09/results.json).
- T09 spot check RESULT (21:47 UTC, work/spotcheck-t09.out): static 101 of 101 apply once, differ and compile; control 58 passed; sample M01, M08, M15, ..., M99 (every 7th, 15 changes): 15 of 15
  refused by a failing test (named in the file). The writer's 100 of 101 stands as far as sampled; the other 86 rest on work/T09/results.json.
- Scan of the not-started task entries (21:45 UTC): (a) every module a writer note mentions as read-only or "not edited" is consistent with its file list (T11, T12, T28 say diagnose.py is not edited; T23 reads
  parameters.py; T38 is manual); (b) a task that modifies a module does not list that module's older test file (it adds its own new test files): by design, so a later change that breaks an older test shows in
  Step 4's whole-suite run. Known case: T12 must grow movement_table (its header is `metric | window | base | current | change | change %` for additive rows, pinned by T08's two rows) for a rate movement
  without changing the additive output: the relayed T08 note 5 says so. No new structural gap found.

## Layers 8 and 9 (T10, T11), early review of T07/T08 and the lifecycle patch (22:50 to 23:30 UTC)
- T10 (diagnose.py 226 lines, cli.py 178, __main__.py; tests test_diagnose.py 384, test_cli.py 371): result read 23:04. Spot-read of the code: notes and parameters are passed to the report, `missing_blockers`
  is used (RuntimeError -> exit 3, no file written), InputError -> exit 2. CONTRACT CHANGES (list in the final report): (1) the premise parameter of `prepare` typed `object | None`; (2) `LEDGER_CHARACTERS`;
  (3) two stops with a Question; (4) ValueError of arithmetic -> InputError, exit 2; (5) `Prepared` is returned on a stop; (6) `_ROLE_FLAGS`. Unverified (Limits): 3 of 115 changes not refused (lines only
  later tasks run); three tables with a hole are not separated; Errno texts are Linux's; no model, no key. Status-rule duplication (DiagnoseResult.status vs report._status) -> note to T25.
- T11 (decompose.py 624, readers/breakdown.py 184, quality.py ~362, tests test_decompose_ratio.py, test_funnel.py): no contract change. Unverified: D38 is an equivalent mutant; no real ratio or funnel export tried;
  the swap of the ratio windows is not asserted; the reversal reading is a default. T12 must turn T11's ValueErrors into questions (note 1 relayed) and decide the aggregation question for ratio/funnel (T10 note 1).
- Early review of T07 and T08 (work/review-t08/result.json, TRIAGE.md): 26 findings = 5 confirmed, 5 refuted, 16 nits. Applied: work/patch_t03_review.py, work/patch_t08_review.py, work/spotcheck_t08_marks.py (8 of 8
  refused), work/amend_final_review1.py (notes for T19, T24, T25, T28, T32, T34, T35; T24 depends on T19), work/patch_lifecycle_partial.py. Carried to the critique as known findings: economy-1, economy-6/7/8/9,
  withholding-3 (owner question), forms-4, ledger-3.
- Lifecycle under a failed partial_window (finding withholding-2, confirmed): `partial_window` row of quality.py = nine entry families + `lifecycle`; the contract says "the `W1` entries" and 4.8 defines the lifecycle's `W1`
  as the transition ending on the current window's last day; its eight-family fixture row is a week-over-week mean where 4.8 offers no lifecycle. RECORDED as Q4 in final.json (work/amend_final_lifecycle.py, backup
  work/patches/final.json.before-lifecycle; check_final --contract and check_coverage 0/0); T32 note added. T05 record: 174 changes, 170 refused, 4 not (work/T05/mutations.json, era copy work/T05/project-t05era);
  T07 record re-run on the patched code: 221 changes, 213 refused, 8 not, the same eight, caught_by identical, no flip (work/T07/mutations.after-lifecycle.json): T07's Step 5 needs no change.
  Whole suite on a snapshot: 876 passed (work/verify-lifecycle.out); check_sections --latest-per-file over T00..T11: 49 blocks, 3 superseded, 0 problems.

### ownerDecisions text for a relaunch of the build, updated 23:25 UTC (adds Q4; copy this one, not the older text above)

Recorded assumptions (final.json user_decisions Q1 to Q4; no real owner answer exists yet and the owner can overturn each): (1) the design and the contract stay in the repository until the live run is recorded and are deleted together with the plan in the commit that records it; no committed code, test or README cites them (CONTRACT.md 0.2). (2) The gate.state of a closed event follows the contract's gate row with 'relations not computed' first; ev3 (Halloween) reads `closed: the campaign has no product test (9.1)` on file sets B and C and `closed at condition 4` on set A. (3) The two gate.state texts that print '(9.1)' are printed exactly as the committed contract writes them (CONTRACT.md 12 item 1); the live-run task's closing step drops ' (9.1)' in the commit that deletes the design. (4) A failed partial_window also withholds the lifecycle entries of the current window (the table of checks reads: nine entry families and lifecycle); the contract says 'the W1 entries' and its eight-family fixture is a week-over-week case where the lifecycle is not offered. Step 5 of every task is one paragraph made from work/<id>/mutations.json (decision 14). Fifteen defaults of CONTRACT.md section 12 are taken as written there.

- 23:14 UTC: T12 (started 23:06:31) and T13 (log present) are running in layer 9/10; watchdog active. Partial replay of T00..T11 launched 23:16 (background task b8giqlovs; log work/partial-t00-t11/log.txt).
- 23:20 UTC prose residue of T10 (58 non-code lines) and T11 (non-code, non-table lines) read in full: no process leak (the standard Step 5 first paragraph says "The writers made N hand-made changes", which the
  early review's economy-4 verdict accepts); cites resolve and mean what is said (contract 2.1 flags, 3.5 Withholding, 3.6 Limits holds the 400,000-character limit, 4.1, 4.5, 6, 9.5; design 5 Pipeline, 10 Error
  handling, 11 Testing, 12 Build order). T11's claims checked against the committed text: 4.5 words the reversal as "every segment with a non-zero base denominator" (T11 says it took a default and why);
  6's rows_complete row does not list a numerator over no denominator nor a step of the header that no period has (T11 says it adds those two); the equivalent mutant (Shapley with base and current exchanged) is
  equivalent: the weight |S|!(n-|S|-1)!/n! of a set equals the weight of its complement, so the sum is unchanged.
- 23:22 UTC wf-critique.js and work/make_critique_args.py now carry `knownFindings` (the 8 findings of the early review that no fix settled: EARLY-economy-1/6/7/8/9, EARLY-forms-4, EARLY-withholding-3
  (needs_owner), EARLY-ledger-3) into the triage, which must settle each exactly once; offline stub scenarios normal, none, lensmissing, split, triageleft, triagebad all behave (17 lenses, accounting enforced
  over the carried findings too). Backups: work/patches/wf-critique.js.before-known-findings, work/patches/make_critique_args.py.before-known-findings; work/stub_critique.js takes env KNOWN=<args json>.
- 23:24 UTC NOT re-run after the lifecycle edit (by inspection it cannot reach them; the whole suite passes, 876): the mutation records of T06, T08, T09, T10 and T11 (the edit is one tuple in
  the `partial_window` row of WITHHOLDS in quality.py; their changes are to arithmetic, tables, the report, the pipeline and the reader; none of their tests runs a failed partial window). Say so in the final report
  as an unverified item if the owner asks how the records were refreshed: T05 (re-run on an era copy, 174/170/4) and T07 (re-run, 221/213/8, no flip) are the two whose tests name the row.
- forms-4 read in full (23:21): the claim is right in substance: quality.py gives a failed check the input of `_NEEDS` ("the tables" for rows_complete) and T07 pins `failed: 2026-10-10 has no rows; checkable
  with: the tables`, while T08's `failed()` fixture sets `needs="the corrected input"` (the clearing input of the `check_failed` blocker, a different cell). A nit: the printer prints whatever `needs` holds; the fixture
  pins a text no run produces. Fix at the fix stage: build the fixture's `needs` like run_checks does and keep "the corrected input" in the Not shown line only.

## Partial replay T00 to T11 (23:16 to 23:24 UTC), read 23:25 UTC
- Digest 547275ae3d669e55: 49 files written, 2 copied, 1 patch applied, 63 commands run, 0 output differences, whole suite at the end 876 passed (T00-T11 with the lifecycle patch). The one "fatal" line is the comparison with the
  live sandbox: only in sandbox: src/analyst_iv_diagnose/rank.py and tests/test_onset.py (the T13 writer's new files, written while the replay ran); only in replay: none; contents differ: none.
  Read as clean for T00-T11. Report: work/partial-t00-t11/report.json. Next partial replays: T17, T25 (the cut line), T32.

## T13 (result 23:53 UTC) and T12 (result 00:33 UTC, 2026-12-04), read 00:35 to 00:47 UTC
- T13 (onset rule, rank.py 28 tests, 54 of 54 changes refused): the writer's deviations follow committed contract 4.3 (baseline anchored at the candidate day); final.json entry corrected
  (work/amend_final_t13.py); its five notes routed to T14, T26 and T27 (work/relay_notes.py EXTRA_ROUTES). Contract changes: none.
- T12 (ratio and funnel through the pipeline; 12 tests, 16 rows; whole suite 917 passed at its end; 62 changes, 61 refused, the one not refused is the order of the Funnel section against Where, which no run can
  show). Result peeked, notes read, final.json entry amended (work/amend_final_t12.py: modifies_existing + diagnose.py, backup work/patches/final.json.before-t12-diagnose; check_final --contract and
  check_coverage 0/0), note 2 relayed to T34, check_sections --latest-per-file over T00..T13: 53 blocks, 8 superseded, 0 problems (the five DIFFERS of the previous read are gone).
  CONTRACT CHANGES of T12 (list in the final report): computed_table.NOT_YET shrinks (ratio, total_effects, funnel written now); _entries gets whole=; _splits/_WRITERS gain ratio splits, total effects and funnel;
  tables.movement_table prints rate columns for a rate movement; tables.split_tables prints ratio splits (13 columns, effects line, reading rule); tables.funnel_table new; gates.REVERSAL_READING and the reversal
  blocker per dimension (crossed cells included); report.render_markdown gets a Funnel section between Where and Not shown; diagnose.prepare turns four ValueErrors of analyse into one Question each (_ASKED,
  matched by the beginning of the text; kinds data/missing, paths breakdown and header.funnel_steps).
  Defaults the writer took, checked by me against the committed contract: ratio split writes counts as cnt when all whole else val, once per run (contract says "val or cnt", T03's stat_class(whole=)); crossed cells of
  a ratio carry a reversal flag and a blocker (3.4 lists reversal under "per dimension and (crossed)"; 9.5 says per dimension); no aggregation asked of a ratio or a funnel (2.2: aggregation is needed for an additive
  breakdown); effects printed as one line under each split (section 10 names the rows, the crossed split and the reading rule only); the Funnel section sits after the splits (section 10 lists movement, usual range,
  splits, funnel, retention, installs, lifecycle, events, looks in that order; my earlier note "section 10 gives no layout" was too strong: it gives the ORDER, not the headings); the words and paths of the four
  Questions are the plan's (the contract is silent).
- DEFECT FOUND (00:40): T12's deviation 3 ("a ratio dimension writes every segment, no top, no (other), no cuts entry: the contract gives the top and the fold to the additive splits only") CONTRADICTS the committed
  contract 3.1 ("A dimension (and the crossed split) with more than top_segments values gets entries for its largest values and dimension=(other); largest means ... abs(rate_term_pp) (ratio and retention) ...; the printed
  table holds every row") and 9.5 (segments_outside_top for "a dimension"); with the cut missing, gates._dimension_blockers never gives segments_outside_top for a ratio dimension (it reads the additive cuts entry) and
  a ratio dimension of 200 values writes 2,600 entries. The contract lists cuts for the additive split only and defines no (other) row for a ratio, so the revision takes defaults (sums, pooled rates, rate_term_pp the SUM of
  the folded terms, no rank entry, a cuts entry for the ratio whole = a contract change).
- REVISION of T12 (task #87): era snapshot work/era/T12 (taken 00:38, sha256-identical to the writer's own list work/T12/files.sha256, before the T14 writer touched anything); private copy work/revise-t12/ (sandbox,
  sections, work/T12 harness); workflow wm7sc6jdv (run wf_bbfe9637-02e, script wf-revise-t12.js): Revise (one writer, the T12 method) then Verify (one code verifier against the committed contract with exact-fraction
  expectations, one section reader). INSTALL PLAN after review: diff era against revised for the five sources; patch --dry-run on the live sandbox (T14 may have edited the same files: different functions); copy the two
  test files; install T12.tpl.md (rewrite the @@INCLUDE@@ paths from the private to the live sections folder), T12.md, T12.red.txt, work/T12/mutations.json and changes; update status/T12.result.json (contract_changes,
  deviations, notes, unverified, mutations, collected_tests) by a script; relay a new note to T34 (and T26/T27/T32 if not started); if the T14 writer has already expanded its section, re-expand T14's section (or
  patch its quotes of computed_table.py, tables.py, gates.py) so that --latest-per-file stays clean; rerun check_final, check_coverage, check_sections, and the T00..T14 partial replay.
- Prose residue of T12 (read in full 00:36): Step 5 carries four paragraphs of history ("run first against the 17 rows", "the steps had been named Visit, Cart ...", "three cuts followed, each from the matrix"): the
  writer prompt allows one paragraph of kinds plus one sentence of cut evidence. The revision rewrites Step 5 to that rule. check_sections' PROCESS rule did not catch it (the phrases are not on its list): consider
  adding "had been named", "run first against", "the files as they stood" to the rule before the critique (cheap) and re-check all sections.

## 2026-12-04 00:50 UTC — Step 5 evidence rule relayed
`work/relay_notes.py` gained a STEP5 block (mark "Evidence rule from the lead (Step 5 ..."): Step 5 = the @@MUTATIONS@@ line + one paragraph (about 150
words) naming the kinds of change tried + at most one short paragraph of evidence for a cut or an unrefused change; never how the list was made or grew;
unverified items go to Limits. Applied by `relay_notes.py --write` (backup `work/patches/relay_notes.py.before-step5-rule`): 24 not-started tasks carry it
(T14 had started: it does not). final.json in exact form; check_final --contract 0/0; check_coverage 0/0; repo clean.

## 2026-12-04 02:55 UTC — T12 revision (top cut for ratio dimensions): result, review, install
Workflow wf_c6a4db6c-956 (relaunch after the 00:53 restart; first run wf_bbfe9637-02e died with the restart having only read the contract) finished 02:24 UTC
(89 min; reviser + two independent verifiers; 732k subagent tokens). Report saved: work/revise-t12/result.json (key result.{revised,code,section}).
* Reviser: ratio dimension keeps its 10 largest segments by abs(rate_term_pp) (ties by name) through top_cut and writes the rest as `<dim>=(other)`
  (12 statistics: counts and shares are sums, rates those of the sums with the one-window rule, rate_term_pp the SUM of the folded terms, no rank, no percent
  change when the summed base denominator is 0); the whole of a non-crossed ratio dimension gets `cuts` first (5 entries); effects/reversal/entry_exit are
  taken over every row; crossed cells keep four whole entries, no cut and no cuts; gates._dimension_blockers gives segments_outside_top from the `cuts` entry
  for a ratio dimension (none when withheld); tables print every row (top rows from entries, rows beyond the top from typed rows through the new public
  computed_table.ratio_cells; `(other)` is not printed as a row; the effects line ends "values beyond the top: N"). Tests 14 / 21 rows (was 12 / 16); whole
  suite 922 passed; ruff clean; 95 hand-made changes, 94 refused (the one not refused: Funnel section before Where, unobservable). report.py, diagnose.py
  unchanged by the revision. Contract changes 13 (was 10; new: #11 `cuts` for ratio dimensions (contract 3.4 lists it for additive only), #12 the `(other)` row,
  #13 ratio_cells).
* Verifiers: BOTH "no major defect". Code verifier: independent Fraction derivation equals the ledger (12 distinct terms, ties at the cut in both name orders,
  folded entry/exit, pooled denominator 0, fractional counts, 10 and 11 values, two dimensions, crossed cells, 300 and 3000 values); case sets A/B/C/day_pair,
  funnel and additive tables byte-identical to the era copy. Defects: V1 minor (a value literally named `(other)` in a cut dimension: ledger holds two sets of
  entries at the location `dim=(other)` and the printed table loses that row; the additive split has the SAME flaw (T07 `_split`), era ratio printed every row so
  it is a small regression for ratio; section lists the name as "Not tried"), V2-V4 nits. Section verifier: D1..D8 prose repairs.
* My review: read the whole source diff (computed_table +61/-5, tables +26/-13, gates +5/-5) and the test diff (+155/-18) myself; matches the report.
* Applied by me before installing (private copy, re-expanded, check_sections 0 problems, ruff clean): D1 (slice 1 import sentence), D2 (14 columns), D3 (twelve
  families / ten refused by facts), D4+D7 (crossed cells "write no row in the ledger"; the class-of-counts claim says only what is pinned and adds that no test
  holds the crossed cells' share), D5 (Step 2 parenthesis), V4 (split_tables docstring). D6 (test name "had_before") left (property, not process). D8 (risk
  rating): final.json now says T12 medium and T08 high (work/amend_final_risk.py), as their sections say.
* NOT fixed, carried: V1 (see below), V2 (n/a vs "withheld" text for an undefined statistic of a beyond-top row under a failed check; additive twin has the same),
  V3 (the one-window rule is written twice: decompose._ratio_split and computed_table._ratio_other; guarded by the FOLDS cases), decompose._ratio_split (T11) is
  quadratic in the number of values (0.6 s at 2,000, 2.6 s at 4,000, 10.4 s at 8,000; printed tables linear), `unedit.py` of the writer harness is stale (a
  harness file, not part of the plan).
* Installed 02:5x UTC with work/install_revise_t12.py --apply (backup work/patches/t12-revision-backup/): five project files, sections/T12.{tpl.md,md,red.txt},
  work/T12/mutations.json. work/amend_result_t12.py replaced status/T12.result.json (21 rows, 95 changes, 13 contract changes, 9 deviations (the diagnose.py
  one dropped because the entry lists it), 13 notes, 9 unverified, cuts []) and removed the old relayed T12 item from T34; relay_notes.py --write re-routed
  T12 note 1 to T26/T27/T32/T34 and note 2 to T34. T14's killed journal and work dir archived in work/patches/T14-killed-0051/ so that its writer starts afresh.

### To add to knownFindings when the critique is launched (make_critique_args.py has only the early-review list; add these two by hand)
* T12-V1 (minor; needs_owner false; one place to fix): a segment literally named `(other)` in a dimension that is cut (more than top_segments values) —
  ADDITIVE (T07 `_split`/T08 `_split_block`) and RATIO (T12 `_ratio_split`/`_ratio_block`): the fold is written under `<dim>=(other)`, so the real value and the
  fold share a location (25 entries at one location in a probe) and the printed table drops the real value's row; nothing refuses or warns. Repro scripts:
  work/revise-t12/verify/repro_other2.py (run with work/revise-t12/verify/py.sh). Fix belongs to ONE place for both: refuse the name at the reader (a Question or
  InputError naming the file and the segment) or rename the fold; the contract is silent on a real value named `(other)`; GA exports use `(other)` and
  `(not set)` as labels, so it is plausible input.
* T12-perf (minor): decompose._ratio_split is quadratic in the number of values of a ratio dimension (10 s at 8,000); not a correctness defect; named under T12's
  Limits as "not tried".

## 2026-12-04 02:44 UTC — partial replay T00..T13 clean; build released
- Partial replay T00..T13 with the revised T12 (02:35 to 02:43 UTC, background task be2nl9fu9, work/partial-t00-t13/): ok true, 58 files written, 2 copied, 1 patch applied, 73 commands run, 0 output differences,
  0 fatal, 0 soft, whole suite at the end 922 passed, blocks digest 044290bf30204a56; the replayed tree equals the live sandbox (so the revision of T12 reproduces from the plan).
- The one problem of install-t12.verify.out (PROCESS hit sections/T10.md:1286) and the other history wording of the Step 5 evidence texts of T00..T13 (33 hits of the extended rule, T04..T13) are handled by the prose workflow
  wf-step5.js (run wf_e4b66a21-224, task wi3fy86b5; tool work/step5/tool.py; originals in work/patches/step5-backup/). It edits only sections/Tnn.tpl.md and Tnn.md, text after @@MUTATIONS@@; not the sandbox.
  After it: python3 work/patch_check_sections_history.py --apply (adds the phrases to PROCESS; backup work/patches/check_sections.py.before-step5-phrases), then check_sections --latest-per-file T00..T13 must give 0 problems.
- 02:44 UTC: work/HOLD deleted; wf-build.js relaunched (run wf_c08b3484-e95, task ws8ioskcy) with the 23:25 ownerDecisions text (no resumeFromRunId: the script was edited after the first run). T14 starts afresh.
- 02:5x UTC: the four findings of the T12 revision that were not fixed (V1 a value named `(other)`, perf, V2, V3) are now in work/make_critique_args.py (list LATER, ids REVISION-T12-V1, -perf, -V2, -V3; backup
  work/patches/make_critique_args.py.before-t12-findings), so the critique args carry 12 findings (8 early review + 4 revision) and nothing has to be added by hand; the offline stub of wf-critique.js (scenarios normal,
  split, triageleft, none) accepts them (counts.carried 12). The older "add these two by hand" note above is superseded.

## 2026-12-04 04:5x UTC — T14 processed: id-pin amendment applied; revision of T14 (pooled rate window value) launched; barrier before T17
- T14 result read at the 04:32 watchdog (44 tests, 111/111 changes refused, 6 deviations, 6 unverified). Its whole suite failed in the sandbox on ONE test of T12, the id pin of the case ledger
  (`test_the_ledger_of_the_case_keeps_the_ids_it_had_before_the_ratio_families_were_written`: it asserted the last id of the whole ledger, E118, which the families range and looks move to E141).
  Amendment made by the lead (the writer proposed it as work/T14/t12_id_pin_amendment.diff): the test reads only the six families it names. Applied 04:38 to the live sandbox tests/test_ratio_pipeline.py
  (backup work/patches/t14-amendment-backup/), to T12's quote (sections/T12.md: the block, and the table row "the last entry of those six families is E118"; T12.tpl.md: the row; T12.md is a frozen expansion and
  cannot be expanded again from the live tree once T14 has changed the files that T12 quotes, so it was patched by exact text, byte for byte equal to the diff between the old and the amended test).
  Checks: whole live suite 965 passed in 27 s, ruff clean; the one T12 change that names this test (n 15, "a split of an additive table gets a reversal entry, which moves the ids") is still refused by the amended
  test and by it alone (work/T12/results_t14check.json); the amended test also passes against the T12-era source files; check_sections --latest-per-file T00..T14 0 problems (54 blocks, 13 superseded);
  check_final --contract and check_coverage 0 errors. status/T14.result.json: deviations 1 and 5, unverified 4 and note 1 removed (work/amend_result_t14.py, backup in work/patches/t14-amendment-backup/); the
  writers' stub contract/src/.../rank.py has T14's three contract changes (check_contract.py: 37 modules, 0 problems).
- DEFECT found while reading T14's deviation 2: rank._window_values takes the MEAN OF THE DAILY RATES of a rate series; the committed contract 4.1 says "ratio, the sum of the numerators over the sum of the denominators;
  funnel, users at the last step over users at the first". Measured on the live code (work/T14/probe_ratio_window.py: day-1 retention with one spike day of installs in the current week):
  movement change_pp -0.033223 (10.69% to 7.37%), range W1 current -0.015714, for the same windows: one report would print two different changes. Equal on tables with equal daily denominators (so every test of the
  plan passes), which is why the writer saw no failure. Severity major. Decision: fix NOW (revision of T14 in a private copy) and not at the fix stage, because T17 (computed_table.py, diagnose.py) and the later tasks that
  give series to series_range (T26/T27 log scopes, T33/T34 retention) would otherwise build on it.
- Revision: private copy work/revise-t14 (project of 04:5x, T15's files taken out: gates.py restored from T14's own quote, hypotheses.py and T15's two test files removed; era baseline work/era/T14), workflow
  wf-revise-t14.js (run wf_e414d96a-2dd, task wf5glgzqo, started 04:52): one reviser, then a code verifier and a section reader that do not see its report. Scope: decompose.Analysis.denominators, diagnose.py passes it,
  computed_table.Computed.denominators and total_ranges, rank.series_range(denominators=) required for a rate (no silent fallback), tests (one pipeline test over a ratio and a funnel table with a spike day, series_range
  direct, a rate without denominators raises), the mutation record, the section of T14 (it then also modifies decompose.py and diagnose.py: final.json T14.modifies_existing must get the two paths, the lead does it).
  After it: my own partial replay T00..T14 in the private copy (compare with the private project), install with hash checks against work/era/T14 (work/install_revise_t14.py, to write), final.json, the T14 record, relay.
- Barrier: work/HOLD-T17 and a first paragraph in T17's writer_notes (work/barrier_t17.py --on, backup work/patches/final.json.before-barrier-t17): T17 edits computed_table.py and diagnose.py. Remove with
  `python3 work/barrier_t17.py --off` after the install (it also strips the paragraph). If T17 has started before that, the files conflict: merge by hand.
- T15 (alone in layer 11) writes straight into the live sandbox (gates.py, hypotheses.py, tests), green 85 tests at 04:51; its section is processed when its result arrives. T14's notes are NOT relayed yet: the revised record
  replaces them, and they are relayed once (the T12 lesson: relaying twice needs amend_result to strip the first labels).
- 04:5x UTC: tooling for the T14 revision written and compiled; every dry run refuses while the private copy still equals the era (exit 2):
  work/install_revise_t14.py (plan = private vs era, requires live == era for each changed file, backups in work/patches/t14-revision-backup/, installs sections T14.{tpl.md,md,red.txt} and work/T14/mutations.json;
  `--apply` writes, `--verify` runs the live whole suite, ruff, check_sections --latest-per-file over the tasks that have a result, check_final --contract, check_coverage);
  work/amend_final_t14.py (T14.modifies_existing gets the files the revision edits that another task created; risk_note's false sentence "diagnose.py is not edited" replaced; `--apply`);
  work/amend_result_t14w.py --reviser PATH [--apply] (record lists replaced by the reviser's, source_files/test_files from the entry, mutations from the installed file, collected_tests counted live; prints `cuts` to re-read).
  Order after the workflow: read the reviser and both verifier reports -> own partial replay (replay_partial_private.sh t14rev ...) -> install --apply -> amend_final_t14 --apply -> amend_result_t14w --apply -> install --verify
  -> barrier_t17.py --off -> notes_of T14, relay (dry run first) -> this file.

## 2026-12-04 06:45 UTC — T14 revision installed (pooled window value of a rate); barrier lifted; T15 read
- Fix round on the reviser's output (private copy work/revise-t14, both verifiers: no major defect): computed_table.py docstring and the `except ValueError` comment name the three causes (a day missing, an additive
  older window of 0, a rate day with no denominator); template prose: Step 3 (a change from a window of 0 is left out only for an additive series; a rate's change from 0 is a difference and stays), Step 4 (the
  seventh file is named: the rank with the onset of T13), Limits (the day over 0: a literal reading of the sums of contract 4.1 would keep the day, the task withholds the range instead; the base-window sentence is
  dropped from the list of contract silences, since 4.2 states it; the null rates: 1,000,000 series each for the three shares and 200,000 for the rise with the number of earlier changes; Not tried: a ratio table
  with a dimension column, whose segment denominators nothing reads before the change-log task).
- Cut evidence measured again on the revised code (work/revise-t14/work/T14/: in/in67.py, mutate_in.py, mutations.detail.in.json, cov2/): the 18 cut rows added back to the revised 49-row file give 67 rows (control
  passes); of the 128 changes both files refuse the same 126, the two others are refused by neither; the line trace of the seven source files (decompose, diagnose, rank, computed_table, tables, gates, report) is
  identical, 1,809 of 2,108 lines, and every added or changed executable line runs, 299 of 299. The sentence is back in Step 5 (present tense) and the numbers of the record's `cuts` are updated.
  A leave-one-out over the 128 changes: 13 of the 49 rows refuse no change that no other row refuses (the three smallest-p rows, the two beyond_all rows, the case's own test, ...); kept, no set cover computed;
  said in the record's `unverified`.
- Own partial replay T00..T13 + revised T14 (work/partial-t14rev2): 66 files written, 2 copied, 1 patch, 78 commands, 0 output differences, 0 fatal, 970 passed, digest db1b5a15c7fbd765.
- Installed 06:45 (work/install_revise_t14.py --apply; backups in work/patches/t14-revision-backup/): computed_table.py, decompose.py, diagnose.py, rank.py, tests/test_rank.py, sections T14.{tpl.md,md,red.txt},
  work/T14/mutations.json and mutations_t14.py. final.json amended (work/amend_final_t14.py: T14.modifies_existing + decompose.py (T06) and diagnose.py (T10); the risk_note sentence "diagnose.py is not edited"
  replaced; backup work/patches/final.json.before-t14-revision). Record status/T14.result.json amended (work/amend_result_t14w.py): the reviser's lists with the items about the installing and the reviser's own notes taken
  out (deviations 6 and 7, notes 8 and 9, unverified 4 and 10), unverified 5 rewritten, a sentence added to note 2 (no test of T14 pins the denominators of a segment), `cuts` numbers updated; 49 tests collected,
  128 changes (126 refused). `--verify`: live suite 1,104 passed, ruff clean, check_sections T00..T15 0 problems (57 blocks, 16 superseded), check_final --contract 0, check_coverage 0.
- Barrier lifted 06:45 (T17 had not started). Relay written (work/relay_t14_t15.out; backup work/patches/final.json.before-relay-t14-t15): T14 notes 2, 3, 6 and T15 notes 1, 3, 4, 5 and its contract change reach
  T22..T28 and T32..T35 (not T16 or T17: started or no note names them). T15 read: 57 tests, 91 of 92 changes refused (the one not refused is `statement` recomputing the actions: the same text for every Gates the code
  makes), 1 contract change (hypotheses takes an `_Event` protocol until T28 adds the Event import); deviations read against contract 9.3, none is a defect.
- REVISION-T14-D1 (a day with a denominator of 0 makes its windows not whole) added to LATER in work/make_critique_args.py (13 known findings in the critique args; backup work/patches/make_critique_args.py.before-t14-findings).

## 2026-12-04 06:52 UTC — Step 5 prose follow-up closed (task #88)
- Word diffs read by me for T00..T13 (T00..T06 earlier, T07, T08, T09, T10, T11, T13 now; T12 has no Step 5 prose of its own to rewrite): every diff is a change of "was cut / were made / the first run" into the present tense
  ("is not in the task", "is refused without them"); the numbers that a new text lacks are intermediate counts of earlier states (T11: 60 rows and 46 rows, the 40 rows that stay are stated); no name in backticks lost.
- Checked against the records: T11's "reversal flag that counts the segments of one window only ... by no other row" is the mutation "the reversal compares the segments of one window only too" of work/T11/mutations.json,
  caught by exactly one test row (no "and N more"); the other mutation of that kind (in the flag and the list of entries and exits) has a second catcher and is not what the sentence says.
- Hand edits of this follow-up: T04 (one repeated sentence removed), T05 (two sentences reworded; the "170 of 174" count is not restored because the generated paragraph already states 174/170/4), T09 (the vague "the test and
  the row below" now names the test of a split of twelve platforms through the report and the row of a run with no model in the headline test; work/step5/T09.edits-lead.txt), T01 (the time estimate "forty seconds on the machine
  that built the plan" replaced by what I measured, 23 s on a machine with 4 CPUs and no other load; backups work/patches/step5-backup/T01.*.before-t01-estimate).
- work/patch_check_sections_history.py --apply: the PROCESS rule of tools/check_sections.py now also refuses the history phrases of Step 5 (backup work/patches/check_sections.py.before-step5-phrases); 0 hits over T00..T15 before
  the write (1 hit, the T01 estimate, was fixed first). check_sections --latest-per-file T00..T15: 57 file blocks checked, 16 superseded by a later quote, 0 problems.
- T16 (running since 06:23 in the live sandbox) not finished at 06:51.

## 2026-12-04 07:45 UTC — T16 processed (layer 12: the typed sentence, closed sets and the draft schema)
- Result (written 07:41): draft.py new (316 executable lines, all run by a line monitor), tests/test_draft.py (16 tests, 53 rows after 24 cut rows: 77 -> 53), tests/schemas.py copied byte for byte from slice 1; 160 hand-made
  changes, 159 refused, 1 equivalent (`_one_of` without the isinstance test); ruff clean; 4 contract changes; 7 deviations; 7 unverified; no example sentence can pass yet (examples_passing 0, as for T10 to T15).
- Read against the committed contract: (1) check_sizes counts the sentences per section only; the text caps and the cites are D1 of `verify_evidence` (contract 8.1, whose Fail cell "439 characters — D1 text over the cap"
  says so), so deviation 1 is right. (2) `Sentence.distinct_cites` (new property): D1 says "each id once, at most max_cites" and the evidence check must see the list as written: consistent; slice 1 has it. (3) The
  parser refuses an action outside `recommendations` and a recommendation with no action: slice 1's draft.py does the same (lines 194 to 197), contract 7.1 says "recommendations only" and 9.3 gives every recommendation
  an action; the placement of `check`, `predicts`, `cause_kind` and `expect` stays with D15 placement (contract 8.6): consistent. (4) `ClosedSets.ages` (the declared ages that an entry holds) and `.segments` (`all`, then the
  segments that an entry names) are narrower than 7.3's wording ("the declared ages", "the top segments ..."); they differ only for an age or a segment that no entry carries, which no sentence can cite anyway (D1);
  recorded as contract changes; the case has to confirm it at T27/T28/T34 (event scopes enter only through an entry's `seg`; the note and the change are relayed to T22, T27, T33, T34).
- Record: `source_files`/`test_files` of status/T16.result.json were absolute scratch paths (the others are relative); made relative from the final.json entry (backup work/patches/T16.result.json.before-paths).
- Relay (work/relay_t16.out; backup work/patches/final.json.before-relay-t16; routes added to EXTRA_ROUTES in work/relay_notes.py, backup work/patches/relay_notes.py.before-t16): T16 note 1 + contract change 1 -> T18; contract
  change 1 -> T19, T20, T22, T23; change 2 -> T22, T33, T34; change 3 -> T22, T27, T34; change 4 and note 5 -> T23, T25; notes 2, 3, 4, 6, 7, 8 -> T18/T23/T25/T28/T29/T30/T36 (13 items). T17 had started at 07:42:10, before
  the relay, so its entry lacks T16's notes; its writer reads them through `notes_of.py --for T17` (T17 depends on T16). T16 note 8 (tests.schemas.assert_api_schema checks any later schema) may not reach T17's schema
  test: look at T17's result for it and add a LATER item if its schema is not run through the checker.
- Live verify 07:44 (work/install_revise_t14.py --verify): whole suite 1,080 passed in 38 s (the 1,104 of 06:45 included the 77 rows of T16's file before its cut: 1,104 - 24 = 1,080), ruff clean, check_sections
  --latest-per-file T00..T16: 60 file blocks, 16 superseded, 0 problems, check_final --contract 0, check_coverage 0.

## 2026-12-04 09:15 UTC — T17 processed (layer 13: the premise task: quote check, schema and entries)
- Result (written 09:09:50; T17 started 07:42): quotes.py (7 definitions of slice 1's mapping.py, 6 same + `quote_in` adapted), premise.py, edits to computed_table.py and diagnose.py (both quoted whole), tests/test_quotes.py + tests/test_premise.py
  (20 tests, 66 rows after 45 rows cut and 2 added, 109 -> 66); 117 hand-made changes, all 117 refused; ruff clean; line monitor 211 of 211 lines of premise.py and quotes.py; 5 contract changes; 8 deviations; 8 unverified; no example can pass yet.
- Read against the committed contract: 4.10 (the five quotes, `quote_in`, 8 characters, first figure at its decimals, direction word, whole-word segment and event, retention metric by name or the words before `of`): consistent; additions beyond 4.10
  (a size is `not_computable` for a rate and for a figure with more decimals than the entry; `percent`/`per cent` are units; both directions in a quote read `not_stated`; no direction word for the other metric reads `not_computable`) are recorded as
  deviation 4 and lie in the gaps of the contract text. Contract change 2 (`size_agrees`, `direction_agrees`, `other_metric_agrees` withheld together with `movement`, text blanked; `size_brief`, `cause_*`, `other_metric_text` stay) closes a leak that
  3.5/6 leave open (the premise would print the -7.99% that `partial_window` withholds); the only example fixture that withholds (`partial_failed`, D7) cites window and check entries, so no example is affected. T16 note 8 did reach T17: its schema
  test runs `assert_api_schema`.
- Relay (work/relay_t17.out; backups work/patches/final.json.before-relay-t17 and relay_notes.py.before-t17; routes in EXTRA_ROUTES): T18 6 items (notes 1, 3, 4 and contract changes 2, 3, 5: its harness needs a ledger with premise entries), T20/T21 (UP_WORDS, DOWN_WORDS),
  T22 and T23 (no `metric` key on premise entries; withholding), T24 (cause event list), T25, T27, T28, T34, T35 (11 relay items in all). T18's agent had started at 09:10:44, before the relay at 09:11:45 (its log did not exist yet): it also
  reads T17's notes through `notes_of.py --for T18`.
- Live verify 09:12: suite 1,145 passed (1,080 + 66 rows - 1: `premise` left NOT_YET, so `test_computed_table.py` has one row fewer, as T17's note 5 says), ruff clean, check_sections --latest-per-file T00..T17: 64 file blocks, 18 superseded, 0 problems,
  check_final --contract 0, check_coverage 0. Partial replay T00..T17 started 09:12 (work/partial-t17/).
- To check when T18 finishes: it is the harness for the 165 contract rows ("later checks add data files only; test_rules.py, rules_harness.py and recipes.py are not edited again"): whether the fixtures that need later pipeline pieces
  (retention6w, campaign_logged, daypair, lean, ratio, installs_up/small, rise) can be added as data by T19..T36, and whether a multi-sentence row (D16 order, D1 conclusions) is expressible.
- Partial replay T00..T17 finished 09:26 (work/partial-t17/, 14 minutes): 78 files written, 3 copied, 1 patch applied, 93 commands run, 0 output differences, 0 fatal problems, 81 files compared with the sandbox
  (ok true, soft 0), whole suite at the end 1,145 passed (equal to the live suite), blocks digest 15685490857368f7.
- 11:45 UTC 12-27: repair.py line 24 comment lost '(design 5)' (a committed text must not cite a section number; found by contract/check_contract.py); edited in rebase/reference/tree, sandbox2, ground/ref and the contract stub package; SHA256SUMS regenerated (old one kept as .before-repair-comment); check_headers repair.py 0 problems. T09 writer to be told: the line has no citation.
- 11:46 UTC 12-27 R2 merge: work/apply_final_edits.py merged final-edit-{a,b,c}.json into final.json (82 fields, 22 tasks; backup work/patches/final.json.before-rebase-edit). Decisions: (1) size band of check_final.py moved to design rev 8 section 13 (10,700 to 11,800; estimate 11,483 inside it; error band 9,900 to 12,600); (2) T25 modifies_existing gains tests/test_cli.py (its note says T25 writes the replay cases there); (3) T04 depends_on T00,T01,T02 kept; (4) coverage.md rows for design 5, 9, 9, 10, 13 re-quoted to rev 8 wording, row "11: Copy drift" deleted (rev 8 has no copy drift); (5) check_final.py BASE -> base2, check_coverage.py default paths -> base2 (rev 8); (6) contract stub package: the eight owned modules added from the reference tree, imports repointed, check_contract NINE set reduced to analyst_iv.proposers. check_final --contract: 0 errors 0 warnings; check_coverage: 0 errors 0 warnings; check_contract: 45 modules, 0 problems. NOT re-estimated: T18 est_test 700 (looks low), T26-T38 est lines, T24 'about 1,100 lines' of report.py (reference is 425 at T17).
