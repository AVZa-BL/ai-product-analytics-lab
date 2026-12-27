# Backup of the paused slice 2 build (current request, Monday 2026-12-07)

## Context

On Friday you paused the work "till reset next week" and I offered to push a backup of the build state to a separate
branch ("reply `backup`"). Today at 09:44 UTC (10:44 Berlin) the briefing session relayed your answer: "backup",
before the weekly limit resets; do not resume the build; you will send "resume" separately after the reset.
Plan mode is on, so I may not act yet. This plan is exactly what I would do on approval. Nothing else happens: no
resume, no workflow, the watchdog stays disabled, `main-88v6ax` is not touched, no PR.

## Verified today (read-only)

- **The relay is genuine.** The briefing session's transcript holds your message "backup", typed in the app at
  09:44:18 UTC and marked human / principal, and its delivery to this session seven seconds later.
- **Nothing is lost today.** The container was replaced since Friday (uptime 2 min at 09:46, new kernel) but the scratch
  folder survived intact: 18 result files, `work/PAUSED.md`, the writers' plan files. Repository clean at de21013,
  equal to `origin/main-88v6ax`. The backup protects against a later loss; it is not a rescue.
- **Reset time:** 2026-12-07 23:00 UTC = Tue 2026-12-08 00:00 Berlin, taken from the briefing session's rate-limit
  record (not checked independently). That record also marks the seven-day limit "rejected" with overage in use, so I
  keep this turn small.

## One fact my offer did not mention (please read before approving)

- **The repository is public** (GitHub API: `private: false`). Anyone could download the branch. I scanned everything
  that would go into it: no API key, token or private-key pattern, and none of your e-mail address, first name or
  surname. The only two files that matched are other projects' docs, which I leave out. Content: slice 2 sections, code and tests (all of it
  becomes public anyway when the plan is pushed) and my process notes (`work/*.md`: internal, no personal data).
- **Size:** about 8 MB (4.6 MB measured for the set without `base/`, about 3 MB more with it, estimated) on top of a
  6.1 MB repository, for everyone who clones all branches. I would delete the branch after the plan is pushed, with your OK.
- **CI:** it runs on pushes to `main` and on pull requests only (`.github/workflows/ci.yml`), so a branch push starts nothing.
- **If you prefer no public copy:** reject this plan and write "chat only" (I send you the archive as a file) or name
  a private repository (I would have to attach it first).

## Steps after approval

1. **Build the archive** in a new scratch folder outside `plan2/` (`$SC/backup-2026-12-07`), from this set, with the
   `find` filters I used for the measurements: `plan2/{final.json, wf-*.js, assemble.sh, *.md, *.txt}`, `tools/`,
   `sections/`, `status/`, `contract/` (no venv), `sandbox/analyst-iv-diagnose/` (source, tests, config; no `.venv`,
   no caches), `work/` notes and records of at most 1 MB per file (no partial-replay roots, era snapshots, revision
   copies, tmp), `base/` without `.git`, venvs and caches (slice 1's replay output that the sandbox installs from),
   and the five plan files of `/root/.claude/plans/` as `extra/claude-plans/`.
   Not included on purpose: the session transcript (it holds private context), venvs, 100+ MB of regenerable replays.
   File: `slice2-build-2026-12-07.tar.gz`, built with GNU tar from a NUL-separated list.
2. **Check before pushing:** the same secret / e-mail / name scan over the list again (must print nothing);
   `tar -tzf | wc -l` equals the list length; extract into a temporary folder and compare `sha256sum` of every file
   with the original; record the archive's own sha256.
3. **README.md** (about 15 lines, on the branch): what it is, date, "backup of an unfinished build, not for merge, safe
   to delete", the archive's sha256, how to restore (`git fetch origin slice2-build-backup`, `git show
   FETCH_HEAD:slice2-build-2026-12-07.tar.gz > x.tgz`, `tar -xzf x.tgz -C <scratchpad>/plan2`, then the venvs as in
   `sections/T00.md`: `uv venv --python 3.12 .venv` and `uv pip install --python .venv/bin/python -e
   "../analyst-iv[llm]" -e '.[dev]'`), and what is excluded.
4. **Commit without touching the working tree** (git plumbing: no checkout, no index change, no local branch):
   ```
   cd /home/user/ai-product-analytics-lab
   blob_tgz=$(git hash-object -w "$B/slice2-build-2026-12-07.tar.gz"); blob_md=$(git hash-object -w "$B/README.md")
   tree=$(printf '100644 blob %s\tREADME.md\n100644 blob %s\tslice2-build-2026-12-07.tar.gz\n' "$blob_md" "$blob_tgz" | git mktree)
   commit=$(git commit-tree "$tree" -F "$B/commit-message.txt")      # root commit, no parent
   git push origin "$commit:refs/heads/slice2-build-backup"          # retry network errors up to 4 times
   ```
   Commit message: "chore: backup of the paused slice 2 build (T00 to T17), not for merge", ending with the two
   attribution trailers. One new branch `slice2-build-backup`, one commit, two files.
5. **Verify on the remote:** `git ls-remote origin refs/heads/slice2-build-backup` prints `$commit`; download the archive
   back with `gh api -H 'Accept: application/vnd.github.raw' 'repos/AVZa-BL/ai-product-analytics-lab/contents/slice2-build-2026-12-07.tar.gz?ref=slice2-build-backup' | sha256sum`
   and compare with the recorded sha256; `git status --short` empty, `HEAD` still de21013 on `main-88v6ax`.
6. **Report** to the briefing session with `send_message` (`session_01QgXebiP13ugjEWzoRuE9Ub`): branch, commit, size,
   sha256, "build still paused, watchdog disabled, not resumed". Add the same to `work/PAUSED.md` together with the line
   "delete the backup branch after the plan is pushed (ask the owner first)".
7. **Stop.** No other work until you send "resume". If the push is refused (the platform may allow only the session's own
   branch; unknown until tried), I try no other route to GitHub and send the archive to you as a file instead.

## Verification

Remote ref equals the local commit; the raw download has the same sha256 as the archive; the extracted copy matches file
by file; the working tree and `main-88v6ax` are unchanged. Not verified: that a restore would pass the suite (the archive
has no venv; the restore recipe is the documented one, not rehearsed), and how long the platform keeps an idle container.

---

# Parked: the build plan approved on 2026-12-04 (applies after "resume")

**Correction (found 2026-12-04 11:35 UTC):** the rows "Build alive" and "Progress" of the table below are wrong. Plan mode
reached the running writers from about 09:45 UTC; T18 and T31 came back "NOT BUILT", T19 to T30 and T32 to T38 were skipped,
and the workflow ended. The state and the resume steps are in `plan2/work/PAUSED.md`; relaunch outside plan mode.

## Context

**Why.** Your last instruction was "plan": write the implementation plan for slice 2 of Analyst's IV, the package
`analyst-iv-diagnose` (metric-movement diagnosis, design rev 7 and contract already committed on `main-88v6ax`
as d6501c8 and de21013). The plan must have the replayable form of slice 1: every file, patch, copy and command is
quoted in a Markdown file and replayed mechanically, 39 tasks (T00 to T38), the cut line after design step 4 (T25,
about 8,064 of 10,894 estimated source lines = 74 %), and step 8's live run (T38) as a manual task.
Slice 1 stays untouched.

**What exists.** The plan is not in the repository yet. 39 task sections are written by a background workflow
(`wf_c08b3484-e95`, script `plan2/wf-build.js`) into a scratch sandbox; each writer builds its task test-first and
quotes what it did. Nothing may be pushed before the assembled document replays clean.

**Why this file.** Plan mode was switched on while the build is running. This file is the plan for the remaining
work. It changes nothing by itself; the build, the T18 writer and one background waiter were started before plan
mode and keep running (stopping them needs your approval, see "Decisions").

**Intended outcome.** One file, `analyst-iv-diagnose/docs/plans/2026-12-03-analyst-iv-diagnose-plan.md`, committed
and pushed to `main-88v6ax` only (no PR), after a clean replay and one critique-and-fix round; then a final report
to you.

## Verified state (read-only checks, 2026-12-04 10:35 UTC)

| Item | Evidence |
|---|---|
| Build alive | writer agent log of T18 written 10:33:16, workflow journal 10:31:58; container up 9 h 41 min (no restart since ~00:54); load 1.0; no `work/HOLD` |
| Progress | 18 of 39 result files (T00 to T17); T18 (layer 14) running since 09:13:54, last log line "design settled; writing tests next" |
| Live sandbox | 22 modules, 6,524 source lines, 12,018 test lines; last full run 1,145 passed, ruff clean; partial replay T00..T17 clean at 09:26 (0 differences) |
| Repository | branch `main-88v6ax`, HEAD = `origin/main-88v6ax` = de21013, `git status --short` empty, `analyst-iv-diagnose/docs/plans/` does not exist yet |
| Watchdog | trigger `trig_01LCCAuKpnLjaXwfCFAv3Hc3`, every 2 h at :32, fired 10:32, next 12:32; it relaunches the build only if nothing changed for 90 min or the container restarted |

**Pace (measured from `status/Tnn.log` and result file times).** T00 to T17 took 0.6 to 4 h per layer (mean about
1.5 h; T12 and T14 took 3 to 4 h because each needed a revision). T18 has run 81 min so far.
**Size drift (measured).** T00 to T17 were estimated at 4,539 source lines; the sandbox holds 6,524 (x1.44).
Later tasks are logic rather than data tables, so the ratio may not hold: the final size is uncertain, plausibly
10,900 to 16,000 source lines.

## Approach: keep the loop that has worked for 18 tasks

Work directory for all commands below: `P2=/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2`
(run `cd $P2` first; the shell forgets the directory after each call).

**When a layer finishes** (the waiter prints "T18 result present and valid", or the 12:32 watchdog notices):

1. `python3 work/peek.py --mark` shows the new result records compactly and marks them as read.
2. Read in full, against the committed contract (cite "contract N.M" only if N.M exists in
   `analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md`): `deviations_from_task`,
   `contract_changes`, `notes_for_later_tasks`, `unverified`, `cuts`. Decide every contract change: accept (then
   edit the stub comment, backup in `work/patches/`) or send the task back for a revision (private copy
   `work/revise-tNN`, installed with a script like `work/install_revise_t14.py`).
3. Route notes to later tasks: `cp final.json work/patches/final.json.before-relay-t18`, then
   `python3 work/relay_notes.py` (dry run), then `python3 work/relay_notes.py --write > work/relay_t18.out`; add
   `EXTRA_ROUTES` entries for notes that name no task id (the key is `(task, "note"|"contract", index)`).
   It appends only to tasks that have not started.
4. `python3 work/install_revise_t14.py --verify` runs the whole suite, ruff, `check_sections --latest-per-file`,
   `check_final --contract` and `check_coverage`; every line must say passed.
5. Normalise absolute scratch paths in the result record (T17's is pending; T16's is done).
6. Append an entry to `work/after_verify.md` and the matching section to `work/final_report_notes.md`.

**Partial replays** (background, about 8 min for 14 tasks), as an extra guard that the quoted text rebuilds the
sandbox byte for byte: after T25 (the cut line) and after T32, e.g.
`bash work/replay_partial.sh t00-t25 T00 T01 ... T25` (output `work/partial-t00-t25/{log.txt,report.json}`).
A clean one reports 0 output differences, 0 fatal, exit 0.

**Extra review on the tasks that others build on.** T18 (the rule-row harness is reused by T19 to T25, T29, T30,
T35, T36: it must take rows as data and allow multi-sentence rows), T19 (largest), T25 (cut line). For these three
I run an independent read-only review workflow (three reviewers, one lens each: contract fidelity, tests that
earn their place under CLAUDE.md, replay fragility) before relaying their notes. Token cost is not a constraint here.

## Remaining tasks (estimated lines from `final.json`; writers overshoot)

| Task | Layer | Content | src / test est. | Risk | What I look at |
|---|---|---|---|---|---|
| T18 | 14 | Check 1 (evidence) and the rule-row harness | 150 / 700 | medium | harness shape (see above); D1 caps: each id once, at most 16 cites |
| T19 | 15 | Check 2: figures and quotations (D2 to D4) | 1,126 / 2,060 | high | likely a revision cycle; the 487 accepted figure forms and the five excluded forms |
| T20 | 16 | Check 4A: claims engine, first 11 word lists | 650 / 1,500 | high | false rejects cannot be measured offline |
| T21, T22 | 17 | 4B verdict, fit, share, agree words and lemma tables; Check 3 binding and table of 7.2 | 430 / 450, 173 / 600 | high | two writers in parallel, disjoint files |
| T23, T24 | 18 | Checks 5 and 6 (gates, reasons, actions); report model sections | 236 / 560, 540 / 600 | medium | |
| **T25** | 19 | six checks composed, model steps, offline end to end (**cut line**) | 220 / 750 | high | partial replay T00..T25; no example sentence can pass without a model, only the rule rows |
| T26 | 20 | change-log reader, relations, candidates, chance count, coverage | 360 / 520 | high | |
| T27 | 21 | the log in the pipeline: events, relations, coverage, log blockers | 190 / 420 | medium | Q3 |
| T28 | 22 | the rival, the gate, six event gate states | 310 / 420 | high | Q3 ("(9.1)" texts) |
| T29, T30 | 23 | reasons, free-text actions, order rule; event frames D13 | 300 / 600, 340 / 450 | high | parallel |
| T31 | 24 | players reader, lifecycle flows | 190 / 330 | low | |
| T32 | 25 | lifecycle in the pipeline: players tie-out, day pair | 175 / 300 | medium | Q4; partial replay T00..T32 |
| T33 | 26 | retention reader and cohorts | 490 / 620 | high | |
| T34 | 27 | retention in the pipeline | 215 / 520 | high | |
| T35 | 28 | contrast fits, premise's retention reading, gate states on file sets | 60 / 560 | high | Q3 |
| T36 | 29 | retention words and binding, retention replay, last cleanup | 200 / 520 | medium | |
| T37 | 30 | README, root README row, three shell checks | 0 / 0 | low | |
| T38 | 31 | **live run (manual)**: no task commit, a procedure | 0 / 0 | high | see "Decisions" 3 |

## After the last result (T37)

1. `bash plan2/assemble.sh` writes the assembled plan and its digest into the scratchpad; then
   `python3 tools/check_sections.py --latest-per-file sections/T*.md`, `check_final.py --contract final.json`,
   `check_coverage.py final.json` (all clean).
2. Full replay in the background (a fresh `--root`, compared with the live sandbox):
   `PLAN_PROJECT=analyst-iv-diagnose python3 $P2/tools/replay_plan.py <assembled plan> --repo $P2/base --root <fresh dir> --compare $P2/sandbox --report <report.json> > <log> 2>&1`
   Accept only: 0 output differences, 0 fatal, exit 0, suite count equal to the sum of the tasks' collected tests.
   Up to 3 rounds; every difference is traced to its quoted block and fixed in the section, never by editing the report.
3. `python3 tools/record_replay.py <report.json> <round>`, run `assemble.sh` again, the digest must match.
4. Commit and push (the only repository change is the new plan file; nothing from `plan2/` is committed):
   `git add analyst-iv-diagnose/docs/plans/2026-12-03-analyst-iv-diagnose-plan.md`, commit with the two trailers,
   `git push -u origin main-88v6ax` (retry up to 4 times on network errors). No pull request.
5. Critique: `wf-critique.js` with arguments from `python3 work/make_critique_args.py final.json` (13 findings are
   already known, see "Known limits"); triage; fixes with `wf-fix.js` (`work/make_fix_args.py`); my own replay of the
   fixed document, record, assemble, second push. Triage questions to you become `final.json["user_decisions"]`
   entries (never an owner file), so the plan stays replayable.
6. Final report to you: Q1 to Q4 and the 15 defaults with how to overturn each; defects found and fixed (T12 top
   cut, T14 pooled rate with measured -3.32 pp vs -1.57 pp, Step 5 history wording); every contract change (so far
   T03 two notes and the statistic order, T06 three, T08 one, T09 one, T10 six, T12 thirteen, T14 six, T15 one, T16
   four, T17 five, plus the Q4 lifecycle rule; the full list is kept in `work/final_report_notes.md`, later tasks add
   theirs); known limits; the live-run procedure; the slice 1 choice.
7. Cleanup: delete the watchdog trigger, `git status --short` empty, rename the chat only if everything above is
   complete and nothing waits on you (the title already carries the `✅ [done]` prefix; it is never stacked).

**Wall clock, with uncertainty.** Build 17 layers x 1.5 h = about 25 h (range 17 to 34 h; the high-risk tasks T19,
T20, T25 may need 3 to 4 h each). Assembly and full replay 0.5 to 1.5 h (slice 1's replays took about 41 min; slice 2
has more tasks). Critique and fixes: no measurement for this size; guess 6 to 24 h. Total about 1.5 to 3 days.

## Decisions (none blocks the build; defaults apply if you stay silent)

1. **Slice 1 mutation result** (asked before, unanswered): A record it in slice 1's plan and README, re-expand T24,
   replay 7 (~41 min); B = A plus the ~30 strongest tests; C nothing; D fix the two `tools/mutation` bugs.
   Default **C**: I do not touch slice 1. Answer by replying `A`, `B`, `C` or `D`.
2. **Recorded assumptions Q1 to Q4 and the 15 defaults of CONTRACT.md section 12** are in `final.json["user_decisions"]`.
   Overturn one by naming it, e.g. "Q4: a failed `partial_window` withholds only the window figures, not the
   lifecycle entries". What each answer costs: Q1 (design and contract stay until the live run) only changes the
   last commit; Q2 (order of the reasons in an event's gate state, which fixes what ev3 prints on the two retention
   file sets) and Q3 (the two "(9.1)" texts) touch the unbuilt T28, T35 and T38, so they are cheap until about T27
   and costly afterwards; Q4 touches the built T05, T07 and T11 (a revision cost 1 to 4 h each) and the unbuilt T32.
   If you want any of them changed, say so before the build reaches T27: seven layers (L14 to L20) lie before it, so
   about 9 h from now at the measured pace (range 6 to 13 h; an estimate).
3. **Live run (T38)** needs an API key and a spend limit; this container has none. Slice 1's proposer reads
   `ANTHROPIC_API_KEY` (or `ant auth login`) from the environment (`proposers.py` lines 172 and 214). A Claude API
   key cannot be stored as a protected network secret in a cloud environment; it can only be an environment
   variable that everyone using the environment and its commands can read (documentation, topic
   `environment.secrets`). Recommended: run T38 on your own machine, from `analyst-iv-diagnose/`:
   `export ANTHROPIC_API_KEY=...` then the command in the T38 section, with a request ceiling (example, not
   measured: stop at 40 requests) and a spend limit set in the Console. Without it the false-reject rate of the 17 word
   classes stays unmeasured and no model call has happened anywhere in the plan.
4. **Background build during plan mode**: recommended to let it run (it only writes into the scratch sandbox).
   Pausing needs your approval: create `plan2/work/HOLD` (the watchdog then does not relaunch) and stop the
   workflow; finished tasks are skipped on relaunch, a task with a journal continues from its last step.

## Risks and checkpoints

- **Container restart** kills the workflow: the watchdog relaunches `wf-build.js` with the saved `ownerDecisions` text
  (heading "### ownerDecisions text for a relaunch of the build, updated 23:25 UTC" in `work/after_verify.md`).
- **T18 harness shape** is the cheapest place to catch a design error; a wrong shape would cost about seven later tasks.
- **T25 is the first point where the whole pipeline runs offline**; I compare its output with the 58 rows of contract
  section 8 and the nine battery rows, then run the partial replay.
- **T27/T28 event gate**: the two texts that print "(9.1)" are written as the committed contract writes them (Q3);
  T28, T35 and T38 carry the instruction to drop " (9.1)" in the commit that deletes the design.
- **Cut evidence (CLAUDE.md)**: every task records its mutation list (caught / total) and what stays unverified;
  I take over only cuts that show a coverage trace or a mutation still caught.

## Known limits that go into the final report (not defects of the process)

13 findings carried to the critique: T12-V1 (a value named `(other)` collides with the fold), T12-perf
(`decompose._ratio_split` quadratic), V2 (n/a vs "withheld" wording), V3 (one-window rule written twice),
REVISION-T14-D1 (a day with denominator 0 makes windows not whole), plus the early-review list in
`work/make_critique_args.py`. 487 figure forms exclude five Share-row forms and loose range forms; the false-reject
rate of the word classes is unmeasured; the oracle differs from the contract in 23 places (the contract text wins);
slice 1 is not merged; Q1 to Q4 are assumptions; no example sentence can pass without a model.

## Verification of the finished work

- Per task: the writer's red-then-green evidence, mutation list, whole suite plus `ruff check src tests` in the live
  sandbox (step 4 above), `check_sections`, `check_final --contract`, `check_coverage`.
- Cumulative: partial replays at T17 (done, clean), T25 and T32; the full replay is the acceptance test (step 2 above).
- After the push: `git rev-parse HEAD` equals `git rev-parse origin/main-88v6ax`, `git status --short` is empty,
  `git diff --stat de21013..HEAD` lists the one plan file, and `gh api repos/AVZa-BL/ai-product-analytics-lab/commits/main-88v6ax`
  shows the commit (REST only; no PR).

## Critical files

Repository (the only addition): `analyst-iv-diagnose/docs/plans/2026-12-03-analyst-iv-diagnose-plan.md`. Inputs, read only:
`analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md`, the design file beside it.
Scratch, never committed: `plan2/final.json`, `plan2/sections/Tnn.md`, `plan2/status/`, `plan2/wf-build.js`,
`plan2/work/{peek.py,relay_notes.py,install_revise_t14.py,replay_partial.sh,after_verify.md,final_report_notes.md}`,
`plan2/tools/{check_sections,check_final,check_coverage,replay_plan,record_replay}.py`, `plan2/assemble.sh`.
