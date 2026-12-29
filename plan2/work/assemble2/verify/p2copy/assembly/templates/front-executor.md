## For the executor

Work task by task in the order of the [index](#index-of-the-tasks): {{first_task}} to {{last_built}} are commits and {{manual_task}} is manual. One task, one commit: each ends with its tests green, `ruff check` clean and its files committed.

- **Where commands run.** From `analyst-iv-diagnose/` with the venv active, unless a step says the repository root. The {{patches_count}} patches, which change files outside `analyst-iv-diagnose/` ({{patches_where}}), are applied from the repository root with `git apply`, and every Step 6 goes to the repository root inside a subshell, `( cd ... && git add ... && git commit ... )`, so that the next command is still typed from `analyst-iv-diagnose/`. File markers and `git add` paths are relative to the repository root.
- **Markers.** A fenced block under `<!-- file: PATH -->` is the whole content of the file at PATH; under `<!-- patch: PATH -->` it is a diff for `git apply`, run from the repository root. A bash block that begins with `# expect: fail` must exit non-zero: it is the red run before the code. A text block that begins with `$ ` is that command with its real output, which ends with `(exit code N)` when the exit code is not zero; any other text block quotes output or data and is not run. Paths and durations in quoted output are normalised (`0.XXs`). A closing fence is as long as its opening fence (a README that holds fences is quoted in a longer one), and where one path is quoted twice the last block wins ({{rewritten_paths}} paths are quoted more than once).
- **The steps.** Every built task section has the same {{task_steps}} steps. Step 1 writes the failing tests; Step 2 runs them and watches them fail; Step 3 writes the code; Step 4 runs the task's own tests and lint (quoted), then the whole suite and the linter, `python -m pytest -q && ruff check src tests` (typed, not quoted: its output changes with every task); Step 5 is evidence, a record of how the tests were checked and not an action; Step 6 commits. {{red_text}} {{manual_task}} has steps of its own, which a person types.
- **Getting the files out.** The script below, run from the repository root as `python3 ../extract_plan.py {{plan_path}} [T05]` (see the example below), writes every file block of the plan (or of one task) and applies the patches with `git apply`; typing the blocks by hand gives the same files. It writes the tests and the code of a task together, so after it the `# expect: fail` block of Step 2 passes, the code being there already: skip Step 2 for that task, or write the test blocks by hand to see the red run. It runs no command, so a file that a task deletes is still there after it ({{deleted_files}}); the command of that task removes it when you type the task's commands. It stops at the first block that cannot be applied and says which; when it ends it says how many file blocks and patches it made and how many paths it wrote or patched. Save it outside the repository and call it by its path: kept inside, it would show in `git status`.

Example, from the root of a fresh copy of the repository that holds this plan, the script saved in the folder above it, for the first task (the file blocks and the patch of {{example_task}} are written; nothing else is touched):

```bash
python3 ../extract_plan.py {{plan_path}} {{example_task}}
```

It prints the tasks it handled and a last line that says what it did:

```text
{{example_expected}}
```

{{extract_script}}

- **Branch and delivery.** Work on a branch made from the commit that holds this plan: for example `git switch -c feat/analyst-iv-diagnose`. The {{tasks_built}} commits hold {{blocks_lines}} quoted lines of files (code, tests, data and documents). Review them commit by commit, or cut the work at the cut line ({{cut_task}}) and review the first part alone: it is a complete tool, {{cut_gives}}.
- **Commit messages.** The blocks give the subject line only. Add the trailers that your tooling requires: the repository's commits written by an agent end with a `Co-Authored-By` line and a session line.
- **The plan is scaffolding.** `CLAUDE.md` says to delete a plan once its work has merged. This plan stays until {{manual_task}} has been run and recorded, because that step exists only here, and the design and the contract stay with it; all three are deleted in the commit that records the live run (git keeps them). The merge of {{first_task}} to {{last_built}} need not wait for it. This departs from `CLAUDE.md` the way slice 1's plan did, and the decision is recorded under [*Decisions made while planning*](#decisions-made-while-planning).
