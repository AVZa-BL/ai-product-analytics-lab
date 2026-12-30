## Environment

Needs `uv`, `git` and a Python {{python_minor}} on the machine (`uv` can fetch one where there is none; that was not tried here), and a network path to a package index for the install. From `analyst-iv-diagnose/` (T00, Step 2, types these and checks the install):

```bash
{{install_commands}}
```

The second command installs slice 1 from its folder with its `llm` extra (the [SDK](#glossary-and-labels) comes as that extra), then this project with its `dev` extra (pytest and ruff). Every later command of the plan is typed from `analyst-iv-diagnose/` with the venv active (`source .venv/bin/activate`, or `.venv/bin` first on the PATH) unless its step says the repository root. The whole suite and the linter, with which every task ends and which CI runs:

```bash
{{gate_commands}}
```

`python -m pytest -q` runs {{tests_collected}} test cases ({{suite_seconds}} seconds on the machine where it was run once at the end: one measurement, which varies with the machine's load) and `ruff check src tests` lints. CI installs the same two things without a venv, `{{ci_install}}`, and then runs `ruff check src tests` and `python -m pytest -q` in the job `{{ci_job}}`.

Tests need no network and no key: the guard of `tests/conftest.py` (T00) hides credentials and refuses connections in every test (its limits are in T00). {{manual_task}}, the live run, needs `ANTHROPIC_API_KEY` or a login made with `ant auth login`. Referee is neither installed nor imported, and nothing is imported from the analytics lab.

**Base.** {{base_text}}
