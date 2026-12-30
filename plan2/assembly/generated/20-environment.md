## Environment

Needs `uv`, `git` and a Python 3.12 on the machine (`uv` can fetch one where there is none; that was not tried here), and a network path to a package index for the install. From `analyst-iv-diagnose/` (T00, Step 2, types these and checks the install):

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -e "../analyst-iv[llm]" -e '.[dev]'
```

The second command installs slice 1 from its folder with its `llm` extra (the [SDK](#glossary-and-labels) comes as that extra), then this project with its `dev` extra (pytest and ruff). Every later command of the plan is typed from `analyst-iv-diagnose/` with the venv active (`source .venv/bin/activate`, or `.venv/bin` first on the PATH) unless its step says the repository root. The whole suite and the linter, with which every task ends and which CI runs:

```bash
python -m pytest -q && ruff check src tests
```

`python -m pytest -q` runs 4,481 test cases (189 seconds on the machine where it was run once at the end: one measurement, which varies with the machine's load) and `ruff check src tests` lints. CI installs the same two things without a venv, `python -m pip install uv && uv pip install --system -e "../analyst-iv[llm]" -e '.[dev]'`, and then runs `ruff check src tests` and `python -m pytest -q` in the job `analyst-iv-diagnose-quality-gate`.

Tests need no network and no key: the guard of `tests/conftest.py` (T00) hides credentials and refuses connections in every test (its limits are in T00). T38, the live run, needs `ANTHROPIC_API_KEY` or a login made with `ant auth login`. Referee is neither installed nor imported, and nothing is imported from the analytics lab.

**Base.** The plan was built on top of commit `07c17df` of main, where `analyst-iv/` holds slice 1 as a package (the module `proposers` and the version are all that this project imports) and the design and the contract are at revision 8. 19 source files and 3 test support files carry a header: each is adapted from a block of slice 1's plan tree (commit `d9a6907`, which is not on main; see [plan tree](#glossary-and-labels)), and its header names that block and says what is kept as written there, what is adapted, what is left out and what is new. About 15 further test files are rewritten from slice 1's tests and carry none: they come from the same tree (commit `d9a6907`), and the rows that are kept, adapted and left out are counted only where a task says so. Slice 1's plan went on after that commit: its commit `0f35ba6` holds 65 more test rows, which it added from a mutation run of its own. Each of the 65 was read, and the rows added by slice 1 after that commit were carried or are listed: 45 have a counterpart here and are carried (35 rows of `test_figures.py`, 2 of `test_verify_evidence.py` and 8 of slice 1's `test_verify_claims.py` (6) and `test_verify.py` (2), which come to 4 rows of `test_verify_claims.py`), and 20 are not carried, because the code they test is left out of this project (8 rows of `test_report.py` and 2 of `test_gates.py` on the Referee verdict, the counts and the cut of an entry around a figure, and 9 rows of `test_counts.py`, a file with no counterpart here) or because the row guards nothing (1 row of `test_figures.py`); the Limits of T18, T19, T20, T24 and T25 give the rows of their files. The files with a header are not compared with slice 1 afterwards (design 3), so if slice 1 changes on main they may need re-basing by hand; CI runs this project's job on any change under `analyst-iv/`, which shows a break. The 19 source headers are checked against that tree, name by name, by `check_headers.py`, a tool of the plan (see [*Verification evidence*](#verification-evidence)), while the plan is built, and the 3 test headers by no tool; once the plan is applied none is checked, because the tool is not delivered (the plan tree is not a folder of the repository: only the plan that quotes its files is, in the history of the branch), although the design says that a script in the gate checks them. The plan is valid only against that revision of the design and the contract. The plan must be committed on a branch that already holds commit `07c17df`: branch from `origin/main`. Two checks before T00, from the repository root: the commit of main must be in the history of your branch (without it `analyst-iv/` holds no project file and the install of T00 fails), and the design and the contract must say that revision in their Status line (an older revision is another document).

```bash
git merge-base --is-ancestor 07c17df HEAD && echo base ok
grep -m1 -o 'Status: revision [0-9]*' analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-design.md analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md
```

Expected output. When the commit is not in your history the first command prints nothing (so the line `base ok` is missing) and the second command still runs:

```text
base ok
analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-design.md:Status: revision 8
analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md:Status: revision 8
```

If `base ok` is missing, the branch was not made from main, and `git merge 07c17df` from the repository root is the recovery. It was tried in a throwaway copy of a branch that holds slice 1's own plan commits and not `07c17df`, and it is not clean: the merge stops with an add/add conflict in `analyst-iv/docs/design/2026-11-27-analyst-iv-slice1-design.md`, which both sides added. `git checkout --theirs analyst-iv/docs/design/2026-11-27-analyst-iv-slice1-design.md` keeps the text of main, and `git add` of that file and `git commit` finish the merge. The merged tree still holds slice 1's plan, `analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md` (44,551 lines), which main does not hold (`CLAUDE.md` says to delete a plan once its work has merged): remove it with `git rm` and commit, or a later merge of the branch into main would add it. Then the check prints `base ok`. The patch of T37 (the root `README.md`) applies only after the merge: on a branch that does not hold the commit `git apply` refuses it, and the patch of T00 (the CI file) applies either way. If git does not know the commit, `git fetch origin main` brings it (that was not tried here). If a line names another revision, or a file is not found, the branch holds an older design or contract (or none): it needs the commit that brings revision 8 before T00 is applied.
