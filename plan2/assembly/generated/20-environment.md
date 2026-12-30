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

`python -m pytest -q` runs 4,402 test cases (140 seconds on the machine where it was run once at the end: one measurement, which varies with the machine's load) and `ruff check src tests` lints. CI installs the same two things without a venv, `python -m pip install uv && uv pip install --system -e "../analyst-iv[llm]" -e '.[dev]'`, and then runs `ruff check src tests` and `python -m pytest -q` in the job `analyst-iv-diagnose-quality-gate`.

Tests need no network and no key: the guard of `tests/conftest.py` (T00) hides credentials and refuses connections in every test (its limits are in T00). T38, the live run, needs `ANTHROPIC_API_KEY` or a login made with `ant auth login`. Referee is neither installed nor imported, and nothing is imported from the analytics lab.

**Base.** The plan was built on top of commit `07c17df` of main, where `analyst-iv/` holds slice 1 as a package (the module `proposers` and the version are all that this project imports) and the design and the contract are at revision 8. 19 source files and 3 test files are adapted from slice 1's plan tree (commit `d9a6907`, which is not on main): each starts with a header that names the origin and says what is kept as written. They are not compared with slice 1 afterwards (design 3), so if slice 1 changes on main they may need re-basing by hand; CI runs this project's job on any change under `analyst-iv/`, which shows a break. The plan is valid only against that revision of the design and the contract. Two checks before T00, from the repository root: the commit of main must be in the history of your branch (without it `analyst-iv/` holds no project file and the install of T00 fails), and the design and the contract must say that revision in their Status line (an older revision is another document).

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

If `base ok` is missing, run `git merge 07c17df` from the repository root and repeat the check (if git does not know the commit, `git fetch origin main` brings it; neither was tried here). If a line names another revision, or a file is not found, the branch holds an older design or contract (or none): it needs the commit that brings revision 8 before T00 is applied.
