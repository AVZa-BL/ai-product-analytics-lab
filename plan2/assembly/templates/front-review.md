## How to review this plan

**Read first.** The box [*For the owner*](#for-the-owner) is the owner's part. Then the closing sections, which are the owner's too: [*Decisions for the owner*](#decisions-for-the-owner) ({{questions_total}} questions: {{questions_open}} open, {{questions_answered}} answered by the owner, {{questions_default}} taken as a default that the owner may veto and {{questions_closed}} closed by a count), [*Refinements of the design spec*](#refinements-of-the-design-spec) ({{spec_refinements}} places where the plan words something differently from the design, and {{amendments}} amendments to the contract) and [*What is not verified*](#what-is-not-verified). An engineer starts from the [index](#index-of-the-tasks). A task section opens with *Why*, *Files* and *Depends on*, then has its steps ([*For the executor*](#for-the-executor)): Step 1 holds the tests, with a table that says what each test guards and what would be missed without it; Step 5 is the record of the changes tried against them; *Limits* closes the section.

**Where to read it.** The plan is very long (its task sections alone are {{section_lines}} lines, because every file is quoted whole): GitHub may show it as plain text or not at all. Read it raw or locally. To print the closing sections, from *Decisions made while planning* to the end of the file, from the repository root:

```bash
sed -n '/^## {{first_owner_heading}}/,$p' {{plan_path}} | less
```

**Quoted twice.** A task that changes a file quotes it whole again, so {{superseded_percent}} percent of the quoted lines ({{superseded_lines}} of {{quoted_lines}}) are in file blocks that a later task quotes again or deletes. The last block of a path is the one that counts: it is the only one compared with the finished tree. An earlier block is the file as it stood at its task, and the task that changes it says in prose what it changed; no diff stands under a re-quote, so to see what a task changed, compare its block with the earlier quote of the path.

**What a green run proves, and what it does not.** {{proves_text}}

**How to run the gate again.** From `analyst-iv-diagnose/` with the venv active (see [Environment](#environment)), the two commands that CI runs:

```bash
ruff check src tests
python -m pytest -q
```

Expected: `All checks passed!` from the linter and, at the end of the output of pytest, a line that says how many tests passed and in how long. The plan recorded this one; the count depends on the tree you run it on and the time on the machine:

```text
{{pytest_line}}
```

**How to run one task again.** The replay tool that checked the plan is not part of the repository, so a replay is done by hand with the script of [*For the executor*](#for-the-executor): from a fresh copy of the repository, write the files of a task and type its commands, and compare each output with the quoted output (durations are written `0.XXs`). Example, for {{example_task}}, from the root of the copy (the script is saved in the folder above it):

```bash
python3 ../extract_plan.py {{plan_path}} {{example_task}}
```

Its output is the one shown under [*For the executor*](#for-the-executor). Then make the environment of {{example_task}}, Step 2 (the install lines of [Environment](#environment)), and type the first command of its Step 4 from `analyst-iv-diagnose/`: its output should be the quoted one, with the time in place of `0.XXs`:

```text
{{example_quote}}
```

{{replay_text}}

**How to read the mutation table.** [*Verification evidence*](#verification-evidence) holds a table of the deliberate changes that the writers of each task made to its code, to see whether its tests notice: {{mutations_total}} changes, {{mutations_caught}} of them refused by at least one test and {{mutations_not_caught}} not. A change that no test refuses is listed with the reason that the task's own record gives (the record calls {{mutations_equivalent}} of them equivalent: a change that cannot alter behaviour). Read the not-refused rows first: each is either harmless, or a hole in the tests that the record admits. The table shows only the changes that someone thought of: a change nobody tried is not in it, and it is not a measurement of how many holes remain. The run of a tool over the finished package, which follows the table, is a wider sample with limits of its own.

**How to read the list of what is not verified.** [*What is not verified*](#what-is-not-verified) states what the plan did not check and why, and what would check it; each task's own limits follow it. An item that is not in the list is not thereby verified: the list holds what the writers knew to say. Read it with the box *For the owner*, whose biggest items it repeats in full.
