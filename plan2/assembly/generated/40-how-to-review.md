## How to review this plan

**Read first.** The box [*For the owner*](#for-the-owner) is the owner's part. Then the closing sections, which are the owner's too: [*Decisions for the owner*](#decisions-for-the-owner) (40 questions: 29 open, 4 answered by the owner, 6 taken as a default that the owner may veto and 1 closed by a count), [*Refinements of the design spec*](#refinements-of-the-design-spec) (29 places where the plan words something differently from the design, and 25 amendments to the contract) and [*What is not verified*](#what-is-not-verified). An engineer starts from the [index](#index-of-the-tasks). A task section opens with *Why*, *Files* and *Depends on*, then has its steps ([*For the executor*](#for-the-executor)): Step 1 holds the tests, with a table that says what each test guards and what would be missed without it; Step 5 is the record of the changes tried against them; *Limits* closes the section.

**Where to read it.** The plan is very long (its task sections alone are 126,756 lines, because every file is quoted whole): GitHub may show it as plain text or not at all. Read it raw or locally. To print the closing sections, from *Decisions made while planning* to the end of the file, from the repository root:

```bash
sed -n '/^## Decisions made while planning/,$p' analyst-iv-diagnose/docs/plans/2026-12-03-analyst-iv-diagnose-replayable-plan.md | less
```

**Quoted twice.** A task that changes a file quotes it whole again, so 50 percent of the quoted lines (59,824 of 119,651) are in file blocks that a later task quotes again or deletes. The last block of a path is the one that counts: it is the only one compared with the finished tree. An earlier block is the file as it stood at its task, and the task that changes it says in prose what it changed; no diff stands under a re-quote, so to see what a task changed, compare its block with the earlier quote of the path.

**What a green run proves, and what it does not.** The plan records no replay of the whole plan as it stands (the replays of parts of it are described under [*Replays*](#replays)), so a green run of your own is the first evidence that the whole plan as it stands, typed in order into a fresh copy, gives the tree that is quoted. What it proves is that the plan is complete and consistent: every file is there, every command gives what is quoted, the suite and the linter pass. It does not prove that the tests guard what they should (the mutation table and the run of a tool after it are the evidence of that, and both are partial), that the design is right, that a model behaves as the replay files assume (the live run does that), that real data behaves like the synthetic case, or that the CI job works on GitHub or any platform but Linux.

**How to run the gate again.** From `analyst-iv-diagnose/` with the venv active (see [Environment](#environment)), the two commands that CI runs:

```bash
ruff check src tests
python -m pytest -q
```

Expected: `All checks passed!` from the linter and, at the end of the output of pytest, a line that says how many tests passed and in how long. The plan recorded this one; the count depends on the tree you run it on and the time on the machine:

```text
4698 passed in 235.82s (0:03:55)
```

**How to run one task again.** The replay tool that checked the plan is not part of the repository, so a replay is done by hand with the script of [*For the executor*](#for-the-executor): from a fresh copy of the repository, write the files of a task and type its commands, and compare each output with the quoted output (durations are written `0.XXs`). Example, for T00, from the root of the copy (the script is saved in the folder above it):

```bash
python3 ../extract_plan.py analyst-iv-diagnose/docs/plans/2026-12-03-analyst-iv-diagnose-replayable-plan.md T00
```

Its output is the one shown under [*For the executor*](#for-the-executor). Then make the environment of T00, Step 2 (the install lines of [Environment](#environment)), and type the first command of its Step 4 from `analyst-iv-diagnose/`: its output should be the quoted one, with the time in place of `0.XXs`:

```text
$ python -m pytest tests/test_independence.py -q
...........................                                              [100%]
27 passed in 0.XXs
```

The whole plan is that task after task, in the order of the index; the order matters, because each task builds on the files of the earlier ones.

**How to read the mutation table.** [*Verification evidence*](#verification-evidence) holds a table of the deliberate changes that the writers of each task made to its code, to see whether its tests notice: 3,921 changes, 3,831 of them refused by at least one test and 90 not. A change that no test refuses is listed with the reason that the task's own record gives (the record calls 16 of them equivalent: a change that cannot alter behaviour). Read the not-refused rows first: each is either harmless, or a hole in the tests that the record admits. The table shows only the changes that someone thought of: a change nobody tried is not in it, and it is not a measurement of how many holes remain. The run of a tool over the finished package, which follows the table, is a wider sample with limits of its own.

**How to read the list of what is not verified.** [*What is not verified*](#what-is-not-verified) states what the plan did not check and why, and what would check it; each task's own limits follow it. An item that is not in the list is not thereby verified: the list holds what the writers knew to say. Read it with the box *For the owner*, whose biggest items it repeats in full.
