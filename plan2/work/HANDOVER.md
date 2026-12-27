# Handover (kept current; read first after a container loss)

Updated 2026-12-27 17:45 UTC. LAYER 16 (T20) DONE: 454 new tests, gate PASS 2,485 passed (after fixing T18's test_harness.py: ROW is now the named row evidence:1:D1-pass, in the sandbox and in sections/T18.md), check_sections 94 blocks 0 problems. LAYER 15 (T19) DONE: 784 new tests, gate PASS 2,031 passed, check_sections 89 blocks 0 problems. LAYER 14 (T18) DONE: 59 tests, gate PASS with 1,247 passed, check_sections 0 problems; work/relay.md holds the notes of finished tasks (python3 work/relay_add.py Tnn after each layer); tools/stale_terms.sh sections must print 0 hits after each layer.

State: R2 done. Sections T00-T17 (sections/T00.md ... T17.md) are re-based onto main's light slice 1 (07c17df) and replayed:
`bash work/replay_b.sh b T00 ... T17` gave 94 files, 94 commands, 0 output differences, 0 fatal, 1,188 passed; tools/gate.sh PASS;
the replayed tree equals rebase/reference/tree (apart from docs/). final.json has the editors' patches merged (check_final --contract 0/0,
check_coverage 0/0 against base2). The oracle exports are rebuilt in ground/oracle-reuse/data (ground/verify.md is the recount).

Next: R3, build the next layer with wf-build3.js: Workflow({scriptPath: P2/wf-build3.js, args: {layers: [17]}}) (layers 14-16 = T18-T20 are done; layer 17 = T21+T22;
layers 14..31 = T18..T38; T38 is manual). After each layer: check_contract, tools/gate.sh sandbox2/analyst-iv-diagnose sections,
check_sections --latest-per-file, add new derived pairs to tools/gate.sh, bash backup.sh "<label>". Partial replays after T25 and T32.
Then R4 (assembly, full replay, critique, fixes, mutation run) and R5 (phase F). Rules: rebase/RULES.md + REV8.md; owner decisions:
work/owner_decisions.txt; notes for the final report: work/final_report_notes.md; open owner questions are listed there.
Never overwrite analyst-iv-diagnose/docs/plans/2026-12-03-analyst-iv-diagnose-plan.md (the 33-task plan, commit 2f41465); the new plan goes to
...-replayable-plan.md. Watchdog trig_01LCCAuKpnLjaXwfCFAv3Hc3 (cron 32 */6 * * *) stays until the final report.
