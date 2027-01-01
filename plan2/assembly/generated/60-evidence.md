## Verification evidence

What was checked while the plan was built, and what each check can and cannot show. Every figure here is counted from the records of the build when this document is made. The build notes and the planning record are kept outside the repository and are not part of this plan; the figures taken from them (the counts of the reviews, which tasks were tried on the earlier base, the answers that the owner recorded) cannot be re-checked from it. The checks that were not made are listed under [*What is not verified*](#what-is-not-verified).

### The plan and its suite

The 38 built tasks add 45 modules (16,379 lines) and 101 test files (32,801 lines), with 23 data files for the tests. The suite collects 4,698 tests. The remaining task, [T38](#manual-task-t38--live-run-manual), is manual and builds nothing: it is the live run.

The newest run of the plan's gate, on the tree after the last built task, passed. It ran 4,698 tests in 235.82 seconds and `ruff check` reported nothing. The plan's import tool found 0 problems in 15 imports from slice 1 (the plan may import 9 names), its header tool found 0 problems in 19 files derived from slice 1's plan tree, and 0 copy markers stand in the sections. A collection of the tree as it stands gives the same 4,698 tests.

Two limits of this evidence. The header tool, `check_headers.py`, belongs to the plan and is not delivered with the repository (the tree it compares with is not a folder of the repository: only the plan that quotes its files is, on the branch `main-88v6ax`, not on main); the import tool is delivered as a test: `tests/test_independence.py` refuses any name of slice 1 beyond the nine, in `src` and `tests`, as an import statement. And the gate runs `ruff check` only: `ruff format --check` is not part of it, and two test files, `tests/test_parameters.py` and `tests/test_reasons_step5.py`, were found not to be format-clean.

### Red and green runs

Each task states its tests first and runs them before its code exists (a [red run](#glossary-and-labels), which must fail) and again after it (a green run, which must pass); the replay tool compares the recorded output of both. The records of the build confirm the red run for 37 of the 38 built tasks and the green run for 38. The exception is [T00](#task-t00--scaffold-package-ci-job-independence-guard), which has no red run by design: its only step is the environment, and its mutation check below shows that its tests can fail. The linter reported nothing for 38 tasks, and the check that the files quoted in a section equal the files of the built tree found no difference for 38.

These runs show that a test can fail and that, with the code, it passes. They do not show that a test asks the right question; the mutation check below is the evidence for that.

### Example sentences

A rule row of the contract has a Pass and a Fail sentence, and one test types each as the contract does and runs it through the checks (an [example sentence](#glossary-and-labels)). At [T25](#task-t25--the-six-checks-composed-the-model-steps-and-the-offline-end-to-end-cut-line), the cut line, the test passes 64 example sentences; at [T36](#task-t36--retention-words-and-binding-the-retention-replay-and-the-last-cleanup) and after it, 164. The contract states 165; [Q1](#q1-which-count-of-example-sentences-is-the-contracts-own-165-or-164) says why the plan counts 164. The rule data files hold 263 rows (91 Pass, 172 Fail), of which 9 are the battery. The rows are the contract's example sentences, the battery of contract 8.7 and one row for each rule that no example reaches.

Passing these sentences shows that the checks give the contract's verdicts on the contract's own examples. It does not show how the checks treat the free sentences that a model writes; no model was run (see [*What is not verified*](#what-is-not-verified)).

### Reviews made while building

While the plan was built, ranges of finished tasks were read by agents (language models, not people), each range through several lenses, with one reviewer for each lens and a second reader, a skeptic, who tried to refute every finding. Findings that survived were checked against the code, and the confirmed ones were fixed, cut or left on purpose. The counts are those of the build notes.

| Tasks reviewed | Lenses | Findings | Confirmed | Refuted | Fixed | Cut | Left on purpose |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [T18](#task-t18--check-1-evidence-and-the-rule-row-harness) to [T25](#task-t25--the-six-checks-composed-the-model-steps-and-the-offline-end-to-end-cut-line) | 4 | 42 | 20 | 21 | not recorded | not recorded | not recorded |
| [T26](#task-t26--change-log-reader-relations-candidates-chance-count-and-coverage) to [T32](#task-t32--lifecycle-in-the-pipeline-players-tie-out-and-the-day-pair) | 5 | 32 | 21 | 9 | 19 | not recorded | 2 |
| [T33](#task-t33--retention-reader-and-cohorts-cell-states-intervals-range-contrast-and-installs) to [T37](#task-t37--readme-the-root-readme-row-and-three-shell-checks) | 5 | 31 | 26 | 5 | 21 | 5 | 1 |

The 3 reviews made 105 findings; 67 were confirmed and 35 refuted, 1 left unclear and 2 were notes on the plan itself. In the review of [T33](#task-t33--retention-reader-and-cohorts-cell-states-intervals-range-contrast-and-installs) to [T37](#task-t37--readme-the-root-readme-row-and-three-shell-checks) the fixed, cut and left items add up to 27, more than its 26 confirmed findings: the notes say that a cut item was a finding that the skeptic had mostly refuted. The tasks [T00](#task-t00--scaffold-package-ci-job-independence-guard) to [T17](#task-t17--the-premise-task-quote-check-schema-and-entries) (18 tasks) were not read in this way. Two of those tasks, [T07](#task-t07--the-case-ledger-and-the-data-gate) and [T08](#task-t08--tables-printed-by-code), had an earlier review of their own: 5 lenses, 26 findings, of which 5 were confirmed, 5 refuted and 16 were nits. The notes place it in the first build, on the earlier base, and say nothing of a second reading after the tasks were moved onto slice 1 as it stands on main; the file that the notes name for its dispositions was not found when this plan was assembled. The notes record no second review of a range after its fixes: what showed the fixes right were the suite and the replays. The counts show that the ranges were read critically; they do not show that no fault remains, because a lens finds what it looks for and the skeptics are agents of the same kind as the reviewers.

### Replays

On 2027-01-01 the whole plan was replayed: 38 tasks, 596 blocks, 286 files written, 2 patches applied and 222 commands run. It found 0 fatal problems and 0 output differences, and the whole suite ended with 4,698 tests passed. The manual task [T38](#manual-task-t38--live-run-manual) is not replayed: it needs the owner's key.

This is 1 whole-plan replay, on the one machine where the plan was prepared.

The newest finished replay of a part of the plan typed [T00](#task-t00--scaffold-package-ci-job-independence-guard) to [T37](#task-t37--readme-the-root-readme-row-and-three-shell-checks) (596 blocks) on the one machine where the plan was prepared: 286 files written, 2 patches, 222 commands, 0 output differences and 0 fatal problems, and 4,698 tests passed at the end. Its digest of the blocks is the digest of the text of these tasks as it stands, so it covers this text.

The tool reports an output difference without stopping; each difference that the replays found was corrected in the section where it arose, and a corrected section is proved only by the next replay.

A replay types the files and commands of the document, and nothing else, into a fresh copy of the repository, and compares the output of each command with the quoted output. It shows that the document can be followed as written, that the suite passes at the end and that nothing is left uncommitted. It does not show that a model's answers to the prompts are good.
