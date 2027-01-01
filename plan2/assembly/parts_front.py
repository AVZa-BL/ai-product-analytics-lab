"""Generators of the front matter of the plan: goal, owner box, architecture and stack, environment, executor,
glossary, index and the guide to review. `PARTS` maps each stem to f(ctx) -> Markdown (see common.py).

Every number of the prose is a mark of a template in assembly/templates (front-*.md) filled with ctx.n / ctx.num;
the tables are built here from records, the contract, the design, the sandbox tree and sections/Tnn.md, and a mismatch
between a hand-written statement and its source raises, so that a stale sentence fails the build and is not printed.
"""

from __future__ import annotations

import re
from pathlib import Path

import common
from common import anchor_link

# The headings of the closing parts that these parts link to (written by parts_close.py).
EVIDENCE = "Verification evidence"
DECISIONS = "Decisions made while planning"
REFINEMENTS = "Refinements of the design spec"
NOT_VERIFIED = "What is not verified"
OWNER_QUESTIONS = "Decisions for the owner"
GLOSSARY = "Glossary and labels"

SLICE1_SRC = "analyst-iv/src/analyst_iv/proposers.py"  # in the base tree: slice 1 as it stands on main
CLI_SRC = "src/analyst_iv_diagnose/cli.py"
REPAIR_SRC = "src/analyst_iv_diagnose/repair.py"

# -------------------------------------------------------------------------------------------------- sources


def _cached(ctx, key, make):
    cache = ctx.__dict__.setdefault("_front_cache", {})
    if key not in cache:
        cache[key] = make()
    return cache[key]


def _lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").split("\n")


def _table_under(lines: list[str], heading: str) -> list[list[str]]:
    """Rows (header first, separator dropped) of the first table after the line that starts with `heading`."""
    start = next((i for i, ln in enumerate(lines) if ln.startswith(heading)), None)
    if start is None:
        raise ValueError(f"no heading {heading!r}")
    rows, seen = [], False
    for ln in lines[start + 1:]:
        if ln.startswith("|"):
            seen = True
            if re.fullmatch(r"\|[\s|:-]+\|", ln.strip()):
                continue
            rows.append([c.strip() for c in re.split(r" \| ", ln.strip()[1:-1])])
        elif seen or re.match(r"#{1,3} ", ln):
            break
    if not rows:
        raise ValueError(f"no table under {heading!r}")
    return rows


def _contract() -> list[str]:
    return _lines(common.CONTRACT_COMMITTED)


def _revision() -> int:
    found = {}
    for label, path in (("design", common.DESIGN), ("contract", common.CONTRACT_COMMITTED)):
        m = re.search(r"^Status: revision (\d+)", path.read_text(encoding="utf-8"), re.MULTILINE)
        if not m:
            raise ValueError(f"the {label} names no revision")
        found[label] = int(m.group(1))
    if found["design"] != found["contract"]:
        raise ValueError(f"design and contract are of different revisions: {found}")
    return found["design"]


def _source(ctx, rel: str) -> str:
    return (common.PROJECT_DIR / rel).read_text(encoding="utf-8")


def _facts(ctx) -> dict:
    """Raw values read once from the contract, the design and the trees (not Num: each part registers its own)."""
    def make() -> dict:
        contract = _contract()
        text = "\n".join(contract)
        facts: dict = {}
        facts["revision"] = _revision()
        facts["checks_total"] = len(re.findall(r"^### 8\.\d+ Check \d+:", text, re.MULTILINE))
        facts["word_classes"] = len(_table_under(contract, "### 8.4 ")) - 1
        gate_rows = [r for r in _table_under(contract, "### 9.4 ") if r[0].isdigit()]
        facts["gate_conditions"] = len(gate_rows)
        facts["rule_last"] = max(int(n) for n in re.findall(r"\bD(\d+)\b", text))
        frames = {int(n) for n in re.findall(r"\bF(\d)\b", text)}
        if frames != set(range(1, max(frames) + 1)) or max(frames) != 6:
            raise ValueError(f"the glossary names the frames F1 to F6; the contract names {sorted(frames)}")
        sections = _table_under(contract, "### 7.2 ")
        facts["sections_count"] = len(sections) - 1
        data_checks = _table_under(contract, "## 6. ")
        names = []
        for row in data_checks[1:]:
            m = re.match(r"`\w+` \(([^)]+)\)", row[0])
            if not m:
                raise ValueError(f"contract 6: a check row without its short name: {row[0]!r}")
            names.append(m.group(1))
        facts["data_checks"] = len(names)
        facts["data_check_names"] = names
        # the claims of the glossary that have a source: fail when the source no longer says so
        if "C14 and A1 are the two gaps that no list can close" not in text:
            raise ValueError("contract 8.7 no longer says that C14 and A1 are the two gaps no list can close")
        design = "\n".join(_lines(common.DESIGN))
        for needle in ("**The gate protects less than it looks.**", "Owner answers 3, 4 and 8 stay unbuilt"):
            if needle not in design:
                raise ValueError(f"the design no longer holds {needle!r}")
        for needle in ("C14", "A1", "Known passes"):
            if needle not in text:
                raise ValueError(f"the contract no longer holds {needle!r} (glossary, battery row)")
        proposers = (common.P2 / "base2" / SLICE1_SRC).read_text(encoding="utf-8")
        facts["max_output_tokens"] = int(re.search(r"^MAX_OUTPUT_TOKENS\s*=\s*([\d_]+)", proposers, re.M).group(1).replace("_", ""))
        facts["default_model"] = re.search(r'^DEFAULT_MODEL\s*=\s*"([^"]+)"', proposers, re.M).group(1)
        if "ANTHROPIC_API_KEY" not in proposers or "ant auth login" not in proposers:
            raise ValueError("slice 1's proposers no longer name ANTHROPIC_API_KEY and `ant auth login`")
        facts["repairs_max"] = int(re.search(r"^DEFAULT_MAX_REPAIRS\s*=\s*(\d+)", _source(ctx, REPAIR_SRC), re.M).group(1))
        cli = _source(ctx, CLI_SRC)
        facts["exit"] = {m.group(1).lower(): int(m.group(2))
                         for m in re.finditer(r"^EXIT_(\w+): Final\[int\] = (\d+)", cli, re.M)}
        facts["pyproject"] = ctx.measured["pyproject"]
        facts["python_minor"] = re.search(r">=(\d+\.\d+)", facts["pyproject"]["requires_python"]).group(1)
        # the base: the commit of main that the base tree was made from; the origin that the adapted files name
        import subprocess
        log = subprocess.run(["git", "-C", str(common.P2 / "base2"), "log", "--format=%s"], capture_output=True,
                             text=True, check=True).stdout
        m = re.search(r"origin/main ([0-9a-f]{7,})", log)
        if not m:
            raise ValueError("the base tree's history names no commit of main")
        facts["base_commit"] = m.group(1)
        origins, src_n, test_n = set(), 0, 0
        for sub in ("src", "tests"):
            for path in sorted((common.PROJECT_DIR / sub).rglob("*.py")):
                head = path.read_text(encoding="utf-8").split("\n", 3)
                if head[0].startswith("# Origin:"):
                    m = re.search(r"\(commit ([0-9a-f]{7,});", head[0] + " " + head[1])
                    if not m:
                        raise ValueError(f"{path}: an Origin line without a commit")
                    origins.add(m.group(1))
                    src_n, test_n = src_n + (sub == "src"), test_n + (sub == "tests")
        if len(origins) != 1:
            raise ValueError(f"the adapted files name more than one origin commit: {sorted(origins)}")
        facts["origin_commit"], facts["origin_src"], facts["origin_tests"] = origins.pop(), src_n, test_n
        return facts
    return _cached(ctx, "facts", make)


def _parsed(ctx, tid: str):
    def make():
        return common._tool("replay_plan").parse((common.SECTIONS / f"{tid}.md").read_text(encoding="utf-8"))
    return _cached(ctx, f"blocks-{tid}", make)


def _heading(tid: str) -> str | None:
    path = common.SECTIONS / f"{tid}.md"
    if not path.exists():
        return None
    first = path.read_text(encoding="utf-8").split("\n", 1)[0]
    if not first.startswith("## "):
        raise ValueError(f"sections/{tid}.md does not start with a '## ' heading")
    return first[3:].strip()


def _tlink(ctx, tid: str, label: str | None = None) -> str:
    """A link to the heading of a task section; a manual task whose section is not written yet is plain text."""
    heading = _heading(tid)
    if heading is None:
        if not ctx.task(tid).manual:
            raise FileNotFoundError(f"sections/{tid}.md is missing")
        return label or tid
    return anchor_link(label or tid, heading)


def _plan_path() -> str:
    m = re.search(r'^name=(\S+)$', common.ASSEMBLE_SH.read_text(encoding="utf-8"), re.M)
    if not m:
        raise ValueError("assemble.sh names no output file")
    return f"analyst-iv-diagnose/docs/plans/{m.group(1)}"


def _num(ctx, name: str, value, how: str, digits: int | None = None):
    return ctx.num(name, value, how, digits)


def _task_ids(ctx) -> dict[str, str]:
    """first, last, last built and manual task ids, with the checks that they are what the text calls them."""
    first, last = ctx.tasks[0].id, ctx.tasks[-1].id
    built = ctx.built_tasks
    manual = [t for t in ctx.tasks if t.manual]
    if len(manual) != 1 or manual[0].id != last:
        raise ValueError("the plan's last task is expected to be its one manual task")
    return {"first": first, "last": last, "last_built": built[-1].id, "manual": manual[0].id}


def _ids(ctx):
    ids = _task_ids(ctx)
    return (_num(ctx, "first_task", ids["first"], "first task of final.json"),
            _num(ctx, "last_task", ids["last"], "last task of final.json"),
            _num(ctx, "last_built", ids["last_built"], "last task with a result record"),
            _num(ctx, "manual_task", ids["manual"], "the manual task of final.json"))


def _no_red(ctx) -> tuple[list[str], list[str]]:
    """Tasks with no `# expect: fail` block, and tasks whose red blocks run no pytest (shell checks in place of tests)."""
    none, shell = [], []
    for t in ctx.built_tasks:
        red = [b for b in _parsed(ctx, t.id) if b.kind == "bash" and b.body.startswith("# expect: fail")]
        if not red:
            none.append(t.id)
        elif not any("pytest" in b.body for b in red):
            shell.append(t.id)
    return none, shell


def _plain_list(items: list[str]) -> str:
    items = list(items)
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


def _cell(text: str) -> str:
    return " ".join(text.split()).replace("|", "\\|")


# -------------------------------------------------------------------------------------------------- 10-goal


def goal(ctx) -> str:
    first, last, _, manual = _ids(ctx)
    f = _facts(ctx)
    return ctx.fill("front-goal", {
        "checks_total": _num(ctx, "checks_total", f["checks_total"], "headings '### 8.N Check N:' of the contract"),
        "tasks_total": ctx.n("tasks_total"), "tasks_built": ctx.n("tasks_built"),
        "first_task": first, "last_task": last, "manual_task": manual,
    }, allow=("7-day",))


# -------------------------------------------------------------------------------------------------- 12-for-the-owner


def _g(label: str) -> str:
    """A link of a word to the glossary."""
    return anchor_link(label, GLOSSARY)


def _decided_text(ctx) -> str:
    rows = [r for r in ctx.design_table("2.")[1:] if re.match(r"\d+\. ", r[0])]
    n = _num(ctx, "design_decisions_n", len(rows), "numbered rows of the design's table of decisions already made with the owner")
    return f"Your {n} decisions of design 2 stand, and the plan builds each as the design states it."


def _questions_block(ctx) -> str:
    import parts_close

    qs = ctx.owner_questions()
    n = {k: sum(q["status"] == k for q in qs) for k in ("open", "answered", "default", "closed", "withdrawn")}
    total = _num(ctx, "questions_total", len(qs) - n["withdrawn"], "entries of assembly/data/owner_questions.json that are not withdrawn")
    cnt = {k: _num(ctx, f"questions_{k}", v, f"entries of owner_questions.json with status {k}") for k, v in n.items()}
    differ = [q for q in qs if q["status"] not in common.NO_OPTIONS and q["built"] != q["recommended"]]
    n_differ = _num(ctx, "questions_differ", len(differ), "questions of owner_questions.json whose built option is not the recommended one")
    head = (f"[*{OWNER_QUESTIONS}*](#{common.slug(OWNER_QUESTIONS)}) holds {total} questions: {cnt['open']} open, "
            f"{cnt['default']} defaults you may veto, {cnt['answered']} answered by you, "
            f"{cnt['closed']} closed by a count. "
            "Each lists options, a recommendation and what is built until you decide.")
    gone = [q for q in qs if q["status"] == "withdrawn"]
    if gone:  # a withdrawn question keeps its number, so that no later number and no link moves
        head += " " + ", ".join(anchor_link(q["id"], q["heading"]) for q in gone) + (" is" if len(gone) == 1 else " are") + " withdrawn, not counted."
    if not differ:
        return head
    return (head + f" For {n_differ} the plan builds an option other than the recommended one: " + ", ".join(anchor_link(q["id"], q["heading"]) for q in differ) + ".")


def _not_in_plan(ctx) -> str:
    design = "\n".join(_lines(common.DESIGN))
    section = design.split("## 14. Out of scope", 1)[1].split("\n## ", 1)[0]
    for needle in ("semantic layer", "SQL", "Excel"):
        if needle not in section:
            raise ValueError(f"design 14 no longer names {needle!r}")
    return "A semantic layer, read-only SQL, Excel and the rest of what design 14 lists as out of scope."


def _unbuilt_rows(ctx) -> str:
    m = re.search(r"Owner answers (\d+(?:, \d+)* and \d+) stay unbuilt", "\n".join(_lines(common.DESIGN)))
    return ctx.num("cut_unbuilt_rows", "rows " + m.group(1), "design 12, the sentence on the owner's answers that stay unbuilt at the cut line")


def _cut_gap(ctx) -> str:
    """What the cut task's own limits say about the rules without code at the line, read from its section."""
    import parts_close

    c = ctx.cut
    text = (common.SECTIONS / f"{c.last_task}.md").read_text(encoding="utf-8")
    m = re.search(r"^- At the cut line the rules (.+?) have no code, and `diagnosis\.json` still lists D1 to D(\d+) as verified", text, re.M)
    if not m:
        raise ValueError(f"{c.last_task} no longer says which rules have no code at the cut line")
    rules = re.sub(r" \([^)]*\)", "", m.group(1))
    last = _num(ctx, "cut_rules_listed", int(m.group(2)), f"the limits of {c.last_task}: the last rule that diagnosis.json lists as verified at the cut line")
    return (f"The rules {rules} (D13 in part) have no code at the line, yet the report lists D1 to D{last} as verified "
            f"({parts_close.question_mark(ctx, 'q_cutline')}): for a ratio metric, nothing yet checks a sentence about its mix or rate effect.")


def _cut_text(ctx) -> str:
    import parts_close

    c = ctx.cut
    after = _num(ctx, "cut_build_after", ctx.n("tasks_after_cut").value - ctx.n("tasks_manual").value,
                 "tasks of final.json after the cut line, less the manual one")
    return (f"After {_num(ctx, 'cut_task', c.last_task, 'last task before the cut line')} (step "
            f"{ctx.n('cut_step')}), the first {ctx.n('tasks_before_cut')} tasks, the work can stop with a complete tool: "
            f"{c.gives}. It has no change log, no lifecycle of players, no retention and no product action (design 12); "
            f"the {after} build tasks after the line add them, and the live run follows. At the line "
            f"{ctx.n('cut_examples')} of the {ctx.n('examples_final')} {_g('example sentences')} "
            f"({parts_close.question_mark(ctx, 'q_examples')}) and "
            f"{ctx.n('cut_battery')} of the {ctx.n('battery_total')} battery rows pass. "
            f"{_cut_gap(ctx)} Design 12 notes that your answers in {_unbuilt_rows(ctx)} of design 2 stay unbuilt if the plan stops there.")


def _unverified_items(ctx) -> list[str]:
    import parts_close

    f = _facts(ctx)
    items = [
        "**No model has been called.** The tests use saved replays and stand-ins: how a "
        "real model writes on these inputs, how often its sentences pass the checks and how many repairs a run needs are "
        "unknown until the live run.",
        "**No real data.** Every file is synthetic: the usual-range check, its parameters and the shapes of real exports "
        "are untried on your metrics.",
        f"**The word lists have never met a model.** How often the "
        f"{_num(ctx, 'word_classes', f['word_classes'], 'rows of the table of contract 8.4')} {_g('word classes')} refuse a "
        "sentence that a person would keep is unmeasured, and a paraphrase, or an inflected or hedged form of a listed word, "
        f"passes ({parts_close.question_mark(ctx, 'q_closed_lists')}).",
        f"**The product-action {_g('gate')} protects less than it looks.** A product action that passes is still a test to "
        "run, never a finding about cause. Free text remains: an investigation's observation, a free-text action's "
        "first clause.",
        f"**Built and run on Linux with Python {_num(ctx, 'python_run', ctx.measured['python'], 'python of the measurement')}"
        " only.** The CI job has never run on GitHub.",
    ]
    if ctx.replay is None:
        items.append("**No replay of the whole plan, as it stands, is recorded.** It was replayed in parts "
                     f"([*Replays*](#replays) says what each covered), and nothing shows that all of it, typed in order into a "
                     "fresh copy of the repository, gives the same result.")
    return items


def _built_text(ctx) -> str:
    import parts_close

    none, shell = _no_red(ctx)
    ids = _task_ids(ctx)
    if set(none) != {ids["first"]}:
        raise ValueError(f"expected only the first task to have no red run, got {none}")
    exceptions = _num(ctx, "tasks_no_red_run", len(none + shell), "tasks of the sections with no red run or with shell checks in place of one")
    return (f"Analyst's IV Diagnose, slice 2, as the plan quotes it: {ctx.n('source_files')} source files with "
            f"{ctx.n('source_lines')} lines, {ctx.n('test_py_files')} test files with {ctx.n('test_py_lines')} lines "
            f"that collect {ctx.n('tests_collected')} test cases (a case is one row of a test) and "
            f"{ctx.n('test_data_files')} test data files, written test-first in every task but {exceptions} (their "
            "sections say why). One command, `analyst-iv-diagnose diagnose`, with one flag for each input and an output "
            "folder, writes `diagnosis.md` and `diagnosis.json`. A model writes every section; code recomputes every "
            f"figure and checks every sentence. The tests run the {ctx.n('examples_final')} example sentences the plan "
            f"finds in the contract (it states {ctx.n('examples_contract')}, {parts_close.question_mark(ctx, 'q_examples')}) "
            f"and its {ctx.n('battery_total')} battery rows.")


def _earlier_base_text(ctx) -> str:
    """How many of the changes were tried on the earlier, larger base (the records of the first tasks): the box must not
    say that all of them were tried against the tree that the plan builds."""
    import parts_close  # the same reading of the build notes as the mutation table (part 61)

    span, again = parts_close._heavy_range(ctx)
    n = sum(len(ctx.results[t].mutations) for t in span if t in ctx.results)
    return (f"{_num(ctx, 'mutations_earlier_base', n, 'entries of work/Tnn/mutations.json of the tasks that the build notes say were measured on the earlier base')} "
            "of them, those of the first tasks, were tried on an earlier, larger base, only some again on this tree; the "
            "others when their own task was built, and later tasks changed some of those files")


def _checked_text(ctx) -> str:
    import parts_close

    _run_marks = parts_close._run_marks
    gate = ctx.last_gate()
    if not gate or not (gate["gate_pass"] and gate["ruff_clean"]):
        raise ValueError("the newest gate output is not a pass: the box would say more than it shows")
    secs = _num(ctx, "suite_seconds", round(gate["seconds"]), "seconds of the pytest line of the newest gate output")
    text = (f"On the finished tree, `python -m pytest -q` passed {ctx.n('gate_passed')} tests in {secs} seconds and "
            "`ruff check src tests` was clean: once, on one machine. The last quote of every file is compared with the file "
            f"of that tree when the plan is assembled; the {superseded_num(ctx)} "
            "quotes of a file that a later task quotes again or deletes are not. "
            f"{ctx.n('mutations_total')} deliberate changes to the code were tried against the tests of each task and "
            f"{ctx.n('mutations_caught')} were refused by at least one test; "
            f"{_earlier_base_text(ctx)} ([*{EVIDENCE}*](#{common.slug(EVIDENCE)})). A tool then made "
            f"{_run_marks(ctx)['run_recorded_n']} further changes by rule to the finished package, and "
            f"{_run_marks(ctx)['run_left_n']} of them are refused by no test, each listed by change.")
    if ctx.replay:
        r = ctx.replay
        text += (f" A whole-plan replay on {r['date']} typed the files and commands of "
                 f"{_num(ctx, 'replay_tasks', r['tasks'], 'replay.json tasks')} tasks into a fresh copy of the repository: "
                 f"{_num(ctx, 'replay_commands', r['commands'], 'replay.json commands')} commands, "
                 f"{_num(ctx, 'replay_patches', r['patches'], 'replay.json patches')} patches, "
                 f"{_num(ctx, 'replay_fatal', r['fatal'], 'replay.json fatal')} fatal and "
                 f"{_num(ctx, 'replay_soft', r['soft_differences'], 'replay.json soft_differences')} soft differences; "
                 f"the suite passed {_num(ctx, 'replay_suite', r['suite_passed'], 'replay.json suite_passed')} tests.")
    return text


def _base_text(ctx) -> str:
    f = _facts(ctx)
    commit = _num(ctx, "base_commit", f["base_commit"], "the commit of main named in the history of the base tree")
    return (f"The plan builds on slice 1 as it stands on main at commit `{commit}`; branch from `origin/main`, which holds it "
            "([Environment](#environment), *Base*, has the check).")


def owner(ctx) -> str:
    first, last, last_built, manual = _ids(ctx)
    live = ctx.fill("front-live-run", _live_values(ctx))
    return ctx.fill("front-owner", {
        "built_text": _built_text(ctx), "first_task": first, "last_built": last_built, "manual_task": manual,
        "base_text": _base_text(ctx), "checked_text": _checked_text(ctx), "decided_text": _decided_text(ctx),
        "questions_block": _questions_block(ctx), "not_in_plan": _not_in_plan(ctx),
        "cut_text": _cut_text(ctx), "unverified_list": "\n".join(f"- {i}" for i in _unverified_items(ctx)),
        "live_run": live,
    })


def _live_values(ctx) -> dict:
    """The marks of the live-run block. The commands are read from the manual task's own section, so that the owner's
    example is the command that the task types; a command that is not there fails the build."""
    f = _facts(ctx)
    _, _, _, manual = _ids(ctx)
    text = (common.SECTIONS / f"{manual.value}.md").read_text(encoding="utf-8")
    key = re.search(r"^read -rs ANTHROPIC_API_KEY && export ANTHROPIC_API_KEY\n"
                    r"test -n \"\$ANTHROPIC_API_KEY\" && echo \"([^\"]+)\"$", text, re.M)
    run = re.search(r"^analyst-iv-diagnose diagnose --header header\.md .*--out out/$", text, re.M)
    if not key or not run:
        raise ValueError(f"sections/{manual.value}.md no longer holds the key commands or the run command that the owner box quotes")
    runs = len(re.findall(r"^run \S+ \"", text, re.M))
    if not runs:
        raise ValueError(f"sections/{manual.value}.md holds no run")
    if f["default_model"] not in run.group(0):
        raise ValueError("the run command of the manual task names another model than slice 1's default")
    if "BASH_VERSION" not in text:
        raise ValueError(f"sections/{manual.value}.md no longer tells how to check that the shell is bash")
    repairs = _num(ctx, "repairs_max", f["repairs_max"], "DEFAULT_MAX_REPAIRS of repair.py")
    calls = _num(ctx, "model_calls_max", 2 * (1 + f["repairs_max"]),
                 "two model stages (premise, draft), each one call and at most DEFAULT_MAX_REPAIRS repairs")
    runs_n = _num(ctx, "runs_count", runs, "lines 'run NAME ...' of the manual task's section")
    ledger = ctx.measured["ledger_case"]
    case, six = ledger["case"], ledger["six_weeks"]
    return {
        "manual_task": manual, "runs_count": runs_n,
        "runs_calls_max": _num(ctx, "runs_calls_max", runs * calls.value, "runs of the manual task times calls per run"),
        "key_commands": "\n".join(key.group(0).split("\n")[:2]), "key_set_output": key.group(1),
        "model_calls_max": calls, "repairs_max": repairs,
        "ledger_entries": _num(ctx, "ledger_case_entries", round(case["entries"], -1),
                               "entries of the ledger of a draft call for the case with every input, with the premise of the saved clean replay (package's own prepare, assembly/data/measured.json), to the nearest ten"),
        "ledger_characters": _num(ctx, "ledger_case_characters", round(case["characters"], -3),
                                  "characters of that ledger rendered for the prompt (Ledger.render), to the nearest thousand"),
        "ledger_six_characters": _num(ctx, "ledger_six_characters", round(six["characters"], -3),
                                      "characters of that ledger rendered for the prompt, to the nearest thousand"),
        "ledger_limit": _num(ctx, "ledger_limit", ledger["limit"], "LEDGER_CHARACTERS of diagnose.py"),
        "ledger_link": _g("ledger"),
    }


# -------------------------------------------------------------------------------------------------- 14-architecture-stack

GROUPS = [
    ("The command and the pipeline", "What a user starts and what runs a diagnosis from the files to the report.",
     ["analyst_iv_diagnose", "analyst_iv_diagnose.__main__", "analyst_iv_diagnose.cli", "analyst_iv_diagnose.diagnose"]),
    ("Shared leaves", "Small modules that most others import.",
     ["analyst_iv_diagnose.errors", "analyst_iv_diagnose.vocab", "analyst_iv_diagnose.parameters",
      "analyst_iv_diagnose.periods", "analyst_iv_diagnose.figures", "analyst_iv_diagnose.fence",
      "analyst_iv_diagnose.quotes", "analyst_iv_diagnose.problems"]),
    ("Reading the files", "Every file is checked and read before any model call, all or nothing.",
     ["analyst_iv_diagnose.inputs", "analyst_iv_diagnose.header", "analyst_iv_diagnose.readers",
      "analyst_iv_diagnose.readers.table", "analyst_iv_diagnose.readers.breakdown",
      "analyst_iv_diagnose.readers.retention", "analyst_iv_diagnose.readers.changelog",
      "analyst_iv_diagnose.readers.players", "analyst_iv_diagnose.readers.text", "analyst_iv_diagnose.readers.docx"]),
    ("What code computes", "Every figure of a diagnosis is computed here and never by the model.",
     ["analyst_iv_diagnose.quality", "analyst_iv_diagnose.decompose", "analyst_iv_diagnose.rank",
      "analyst_iv_diagnose.events", "analyst_iv_diagnose.lifecycle", "analyst_iv_diagnose.cohorts"]),
    ("The ledger and the gates", "The results become entries, and code decides what may be said about them.",
     ["analyst_iv_diagnose.ledger", "analyst_iv_diagnose.locations", "analyst_iv_diagnose.computed_table",
      "analyst_iv_diagnose.hypotheses", "analyst_iv_diagnose.gates"]),
    ("The model layer", "The two model steps, the repair loop and the checks of a sentence.",
     ["analyst_iv_diagnose.premise", "analyst_iv_diagnose.draft", "analyst_iv_diagnose.repair",
      "analyst_iv_diagnose.verify", "analyst_iv_diagnose.verify_evidence", "analyst_iv_diagnose.verify_figures",
      "analyst_iv_diagnose.verify_binding", "analyst_iv_diagnose.verify_claims", "analyst_iv_diagnose.verify_gates",
      "analyst_iv_diagnose.verify_reasons"]),
    ("What is printed", "Code writes the tables, flags and limits and the two output files.",
     ["analyst_iv_diagnose.tables", "analyst_iv_diagnose.report"]),
]


def _module_tables(ctx) -> str:
    modules = {m["module"]: m for m in ctx.measured["modules"]}
    grouped = [name for _, _, names in GROUPS for name in names]
    if sorted(grouped) != sorted(modules) or len(set(grouped)) != len(grouped):
        missing = sorted(set(modules) - set(grouped))
        extra = sorted(set(grouped) - set(modules))
        raise ValueError(f"the module map and the tree differ: not grouped {missing}; not in the tree {extra}")
    out = []
    for title, intro, names in GROUPS:
        rows = [f"**{title}.** {intro}", "", "| Module | What it holds |", "| --- | --- |"]
        for name in names:
            m = modules[name]
            doc = (m["doc"] or "").strip().split("\n\n")[0]
            if not doc:
                raise ValueError(f"{name} has no docstring")
            path = m["path"].split("analyst_iv_diagnose/", 1)[-1]
            rows.append(f"| `{path}` | {_cell(doc)} |")
        out.append("\n".join(rows))
    return "\n\n".join(out)


def _slice1_text(ctx) -> str:
    names = ctx.measured["slice1_imports"]
    mods = {n.rsplit(".", 1)[0] for n in names}
    proposer_names = sorted(n.rsplit(".", 1)[1] for n in names if n.startswith("analyst_iv.proposers."))
    if not {"analyst_iv.__version__"} <= set(names) or len(names) != len(proposer_names) + 1 or mods != {"analyst_iv", "analyst_iv.proposers"}:
        raise ValueError(f"the imports from slice 1 are not what the text says: {names}")
    count = _num(ctx, "slice1_names", len(names), "names the package imports from analyst_iv (measured)")
    return (f"The package imports {count} names from `analyst_iv` (slice 1 as it stands on main) and nothing else: "
            "`__version__` and, from `proposers`, " + ", ".join(f"`{n}`" for n in proposer_names) + ". It assigns to no "
            "attribute of a slice 1 module, and with Referee, numpy, scipy, yaml and the SDK blocked `analyst_iv.proposers` "
            "still loads; the tests of T00 keep it so. Slice 1 is never edited.")


def _stack_text(ctx) -> str:
    f = _facts(ctx)
    p = f["pyproject"]
    minor = _num(ctx, "python_minor", f["python_minor"], "lower bound of requires-python in pyproject.toml")
    deps = ", ".join(f"`{d}`" for d in p["dependencies"])
    dev = ", ".join(f"`{d}`" for d in p["dev"])
    scripts = ", ".join(f"`{k}` = `{v}`" for k, v in p["scripts"].items())
    return (f"Python {minor} only (`requires-python = \"{p['requires_python']}\"` in `pyproject.toml`); the standard "
            f"library for CSV, dates, numbers and JSON, and for the intervals, which are the one place a float is used. "
            f"One runtime dependency, {deps} (the Word reader imports it). The `dev` extra adds {dev}. Slice 1 is installed "
            "beside it, from its folder, with its `llm` extra (the SDK), and is not declared as a dependency; Referee is "
            f"neither installed nor imported. One console script, {scripts}. The suite was run with pytest "
            f"{_num(ctx, 'pytest_version', ctx.measured['pytest'], 'pytest of the measurement')} and Python "
            f"{_num(ctx, 'python_run', ctx.measured['python'], 'python of the measurement')}. One CI job, "
            f"`{_ci_job()}`.")


def _ci_job() -> str:
    patch = _ci_patch()
    m = re.search(r"^\+  (analyst-iv-diagnose-[\w-]+):$", patch, re.M)
    if not m:
        raise ValueError("T00's patch of ci.yml adds no job named analyst-iv-diagnose-...")
    return m.group(1)


def _ci_patch() -> str:
    path = common.SECTIONS / "T00.md"
    blocks = [b for b in common._tool("replay_plan").parse(path.read_text(encoding="utf-8"))
              if b.kind == "patch" and b.path == ".github/workflows/ci.yml"]
    if len(blocks) != 1:
        raise ValueError("T00 is expected to hold one patch of .github/workflows/ci.yml")
    return blocks[0].body


def architecture(ctx) -> str:
    f = _facts(ctx)
    return ctx.fill("front-architecture", {
        "checks_total": _num(ctx, "checks_total", f["checks_total"], "headings '### 8.N Check N:' of the contract"),
        "repairs_max": _num(ctx, "repairs_max", f["repairs_max"], "DEFAULT_MAX_REPAIRS of repair.py"),
        "source_files": ctx.n("source_files"), "source_lines": ctx.n("source_lines"),
        "module_tables": _module_tables(ctx), "slice1_text": _slice1_text(ctx), "stack_text": _stack_text(ctx),
    })


# -------------------------------------------------------------------------------------------------- 20-environment


def _t00_block(ctx, step: str, kind: str = "bash"):
    found = [b for b in _parsed(ctx, "T00") if b.kind == kind and b.step and b.step.startswith(step)]
    if len(found) != 1:
        raise ValueError(f"T00 {step}: expected one {kind} block, found {len(found)}")
    return found[0]


def _install_commands(ctx) -> tuple[str, str]:
    install = _t00_block(ctx, "Step 2 ").body
    gate = _t00_block(ctx, "Step 4 ").body
    for needle in ("uv venv", "uv pip install"):
        if needle not in install:
            raise ValueError(f"T00 Step 2 no longer holds {needle!r}")
    if "pytest" not in gate or "ruff check" not in gate:
        raise ValueError("T00 Step 4 no longer holds the gate command")
    return install, gate


def _ci_install() -> str:
    m = re.search(r"^\+\s+run: (python -m pip install uv && uv pip install .+)$", _ci_patch(), re.M)
    if not m:
        raise ValueError("T00's patch of ci.yml holds no install command")
    return m.group(1)


def _base_paragraph(ctx) -> str:
    f = _facts(ctx)
    commit = _num(ctx, "base_commit", f["base_commit"], "the commit of main named in the history of the base tree")
    origin = _num(ctx, "origin_commit", f["origin_commit"], "the commit named by the Origin headers of the adapted files")
    return (f"The plan was built on top of commit `{commit}` of main, where `analyst-iv/` holds slice 1 as a package "
            "(the module `proposers` and the version are all that this project imports) and the design and the contract "
            f"are at revision {_num(ctx, 'design_revision', f['revision'], 'Status line of the design and the contract')}. "
            f"{_num(ctx, 'origin_src', f['origin_src'], 'source files with an Origin header')} source files and "
            f"{_num(ctx, 'origin_tests', f['origin_tests'], 'test files with an Origin header')} test support files carry a "
            f"header: each is adapted from a block of slice 1's plan tree (commit `{origin}`, which is not on main; see "
            f"{_g('plan tree')}), and its header names that block and says what is kept as written there, what is adapted, "
            "what is left out and what is new. About 15 further test files are rewritten from slice 1's tests and carry none: "
            "they come from the same tree, and the rows that are kept, adapted and left out are counted "
            "only where a task says so. Slice 1's plan "
            "went on after that commit: its commit `0f35ba6` holds 65 more test rows, which it added from a mutation run of "
            "its own. Each of the 65 was read, and the rows added by slice 1 after that commit were carried or are listed: "
            "45 have a counterpart here and are carried (35 rows of `test_figures.py`, 2 of `test_verify_evidence.py` and 8 "
            "of slice 1's `test_verify_claims.py` (6) and `test_verify.py` (2), which come to 4 rows of `test_verify_claims.py`), and 20 are "
            "not carried, because the code they test is left out of this project (8 rows of `test_report.py` and 2 of "
            "`test_gates.py` on the Referee verdict, the counts and the cut of an entry around a figure, and 9 rows of "
            "`test_counts.py`, a file with no counterpart here) or because the row guards nothing (1 row of "
            "`test_figures.py`); the Limits of T18, T19, T20, T24 and T25 give the rows of their files. "
            "The files with a header are not compared with slice 1 afterwards (design 3), so if slice 1 "
            "changes on main they may need re-basing by hand; CI runs this project's job on any change under "
            "`analyst-iv/`, which shows a break. "
            f"The {_num(ctx, 'origin_src', f['origin_src'], 'source files with an Origin header')} source headers are checked "
            "against that tree, name by name, by `check_headers.py`, a tool of the plan (see "
            f"{anchor_link('*Verification evidence*', 'Verification evidence')}), while the plan is built, and the "
            f"{_num(ctx, 'origin_tests', f['origin_tests'], 'test files with an Origin header')} test headers by no tool; once "
            "the plan is applied none is checked, because the tool is not delivered (the plan tree is not a folder of the "
            f"repository; `{origin}` is on `main-88v6ax` and not on `origin/main`, so run `git fetch origin main-88v6ax` before `git show` of a header's lines), although the design says that a script in the gate checks them. "
            "The plan is valid only against that revision of the design and the contract. The plan must be committed on a "
            f"branch that already holds commit `{commit}`: branch from `origin/main`. Two checks before T00, from the "
            "repository root: the commit of main must be in the history of your branch (without it `analyst-iv/` holds no "
            "project file and the install of T00 fails), and the design and the contract must say that revision in their "
            "Status line (an older revision is another document).\n\n"
            "```bash\n"
            f"git merge-base --is-ancestor {commit} HEAD && echo base ok\n"
            "grep -m1 -o 'Status: revision [0-9]*' analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-design.md "
            "analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md\n"
            "```\n\n"
            "Expected output. When the commit is not in your history the first prints nothing and the second still runs:\n\n"
            "```text\n"
            "base ok\n"
            "analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-design.md:Status: revision "
            f"{f['revision']}\n"
            "analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md:Status: revision "
            f"{f['revision']}\n"
            "```\n\n"
            f"If `base ok` is missing, the branch was not made from main, and `git merge {commit}` from the repository root "
            "is the recovery. It was tried in a throwaway copy of a branch that holds slice 1's own plan commits and not "
            f"`{commit}`, and it is not clean: the merge stops with an add/add conflict in "
            "`analyst-iv/docs/design/2026-11-27-analyst-iv-slice1-design.md`, which both sides added. "
            "`git checkout --theirs analyst-iv/docs/design/2026-11-27-analyst-iv-slice1-design.md` keeps the text of main, "
            "and `git add` of that file and `git commit` finish the merge. The merged tree still holds slice 1's plan, "
            "`analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md` (44,551 lines), which main does not hold (`CLAUDE.md` "
            "says to delete a plan once its work has merged): remove it with `git rm` and commit, or a later merge of the "
            "branch into main would add it. Then the check prints `base ok`. The patch of T37 "
            "(the root `README.md`) applies only after the merge: on a branch that does not hold the commit "
            "`git apply` refuses it, and the patch of T00 (the CI file) applies either way. "
            "If git does not know the commit, `git fetch origin main` brings it (that was not tried here). "
            "If a line names another revision, or a file is not found, the branch holds an older design or contract "
            f"(or none): it needs the commit that brings revision {f['revision']} before T00 is applied.")


def environment(ctx) -> str:
    f = _facts(ctx)
    _, _, _, manual = _ids(ctx)
    install, gate = _install_commands(ctx)
    g = ctx.last_gate()
    return ctx.fill("front-environment", {
        "python_minor": _num(ctx, "python_minor", f["python_minor"], "lower bound of requires-python in pyproject.toml"),
        "install_commands": install, "gate_commands": gate, "tests_collected": ctx.n("tests_collected"),
        "suite_seconds": _num(ctx, "suite_seconds", round(g["seconds"]), "seconds of the pytest line of the newest gate output"),
        "ci_install": _ci_install(), "ci_job": _ci_job(), "manual_task": manual, "base_text": _base_paragraph(ctx),
    })


# -------------------------------------------------------------------------------------------------- 22-executor


def _patch_places(ctx) -> tuple[list[tuple[str, str]], int]:
    found = [(b.task, b.path) for t in ctx.built_tasks for b in _parsed(ctx, t.id) if b.kind == "patch"]
    return found, len(found)


def _rewritten(ctx) -> int:
    seen, again = set(), set()
    for t in ctx.built_tasks:
        for b in _parsed(ctx, t.id):
            if b.kind == "file":
                (again if b.path in seen else seen).add(b.path)
    return len(again)


def _superseded(ctx) -> int:
    """File blocks of built tasks that the finished tree is not compared with: a later file block quotes the path again,
    or a later task deletes the file (the count of check_sections.py --latest-per-file)."""
    last: dict[str, int] = {}
    total = 0
    for i, t in enumerate(ctx.built_tasks):
        for b in _parsed(ctx, t.id):
            if b.kind == "file":
                total += 1
                last[b.path] = i
    events = _file_events(ctx)
    gone = sum(1 for p, i in last.items()
               if any(p in events[u.id]["deletes"] or p.removeprefix("analyst-iv-diagnose/") in events[u.id]["deletes"]
                      for u in ctx.built_tasks[i + 1:]))
    return total - len(last) + gone


def _superseded_lines(ctx) -> int:
    """Body lines of the file blocks counted by `_superseded` (the same blocks, in the same order): a block that a later
    block of its path replaces, and the last block of a path that a later task deletes."""
    events = _file_events(ctx)
    blocks = [(i, b) for i, t in enumerate(ctx.built_tasks) for b in _parsed(ctx, t.id) if b.kind == "file"]
    last = {b.path: k for k, (_, b) in enumerate(blocks)}
    total = 0
    for k, (i, b) in enumerate(blocks):
        gone = last[b.path] == k and any(
            b.path in events[u.id]["deletes"] or b.path.removeprefix("analyst-iv-diagnose/") in events[u.id]["deletes"]
            for u in ctx.built_tasks[i + 1:])
        if last[b.path] != k or gone:
            total += max(b.end_line - b.line - 1, 0)
    return total


def superseded_num(ctx):
    return _num(ctx, "quotes_superseded", _superseded(ctx), "file blocks that a later file block of the same path replaces or a later Delete line removes")


def _extract_example(ctx, tid: str) -> str:
    """The output of the extraction script on one task: what it prints, worked out from the same blocks."""
    blocks = [b for b in _parsed(ctx, tid) if b.task == tid and b.kind in ("file", "patch")]
    kinds = {k: sum(b.kind == k for b in blocks) for k in ("file", "patch")}
    return "\n".join([
        f"{tid}: " + ", ".join(f"{kinds[k]} {k}" for k in ("file", "patch") if kinds[k]),
        f"extract_plan: file blocks {kinds['file']}, patches {kinds['patch']}; {len({b.path for b in blocks})} paths "
        "written or patched (a later block of a path replaces an earlier one)"])


def _red_text(ctx) -> str:
    none, shell = _no_red(ctx)
    if "failing test" not in "\n".join(_lines(common.SECTIONS / "T00.md")[:20]):
        raise ValueError("T00 no longer explains why it has no red run")
    first = _task_ids(ctx)["first"]
    text = (f"{first} has no red run, because the install needs the project files, and its steps run in another order "
            "(Step 2 creates the environment and Step 3 writes the tests; its section says so)")
    if shell:
        text += f"; {_plain_list(shell)} has shell checks in place of tests"
    return text + "."


def _deleted_files(ctx) -> tuple[str, list[str]]:
    """The files that a built task deletes ('- Delete' line of its section): '`a`, `b` in T01 and `c` in T36'. Each one must
    be removed by a command of that section, which the extraction script does not run."""
    parts: list[str] = []
    found: list[str] = []
    for t in ctx.built_tasks:
        text = "\n".join(_lines(common.SECTIONS / f"{t.id}.md"))
        paths = [p for m in re.finditer(r"^- Delete[^:\n]*:(.*)$", text, re.M) for p in re.findall(r"`([^`]+)`", m.group(1))]
        if not paths:
            continue
        for path in paths:
            rel = path.removeprefix("analyst-iv-diagnose/")
            if not re.search(r"^.*\brm\b.*" + re.escape(rel), text, re.M):
                raise ValueError(f"{t.id} lists {path} under Delete and no rm command of its section names it")
        found.append(t.id)
        parts.append(f"{_plain_list([f'`{p}`' for p in paths])} in {t.id}")
    return _plain_list(parts), found


def executor(ctx) -> str:
    first, last, last_built, manual = _ids(ctx)
    plan = _plan_path()
    if ctx.n("blocks_copies").value:
        raise ValueError("the plan holds copy blocks, which the extraction script of the executor's part does not handle")
    patches, patches_n = _patch_places(ctx)
    if any(path.startswith("analyst-iv-diagnose/") for _, path in patches):
        raise ValueError("a patch of the plan changes a file inside analyst-iv-diagnose/: the executor's text says all of them are outside")
    numbers = {tuple(sorted(set(re.findall(r"^### Step (\d)", "\n".join(_lines(common.SECTIONS / f"{t.id}.md")), re.M))))
               for t in ctx.built_tasks}
    if len(numbers) != 1:
        raise ValueError(f"the task sections do not all have the same steps: {numbers}")
    task_steps = _num(ctx, "task_steps", len(next(iter(numbers))), "distinct '### Step N' headings of every task section")
    c = ctx.cut
    script = (common.TEMPLATES / "front-extract-script.md").read_text(encoding="utf-8")
    ctx.templates_used.add("front-extract-script")
    where = _plain_list([f"`{path}` in {task}" for task, path in patches])
    return ctx.fill("front-executor", {
        "first_task": first, "last_built": last_built, "manual_task": manual,
        "patches_count": _num(ctx, "blocks_patches", patches_n, "patch blocks of the task sections (replay parser)"),
        "patches_where": where,
        "rewritten_paths": _num(ctx, "rewritten_paths", _rewritten(ctx), "paths quoted by more than one file block"),
        "task_steps": task_steps, "red_text": _red_text(ctx),
        "plan_path": plan, "example_task": first, "example_expected": _extract_example(ctx, first),
        "extract_script": script.rstrip("\n"),
        "deleted_files": _deleted_files(ctx)[0],
        "tasks_built": ctx.n("tasks_built"),
        "blocks_lines": _num(ctx, "quoted_lines", _quoted_lines(ctx), "body lines of every file block of the sections (patch blocks not counted)"),
        "cut_task": _num(ctx, "cut_task", c.last_task, "last task before the cut line"),
        "cut_gives": c.gives,
    })


def _quoted_lines(ctx) -> int:
    total = 0
    for t in ctx.built_tasks:
        for b in _parsed(ctx, t.id):
            if b.kind == "file" and b.end_line - b.line > 1:
                total += b.end_line - b.line - 1
    return total


# -------------------------------------------------------------------------------------------------- 24-glossary


def _rule_origin(ctx) -> str:
    f = _facts(ctx)
    contract = "\n".join(_contract())
    m = re.search(r"`D1` to `D(\d+)` are rule ids \(D1, D2 and D4 are slice 1's V1, V2 and V6; D3 to D\d+ are new\)", contract)
    if not m or int(m.group(1)) != f["rule_last"]:
        raise ValueError("contract 1 no longer says which rule ids are slice 1's, or names another last rule")
    return "D1, D2 and D4 are slice 1's rules V1, V2 and V6; the others are new."


def _exit_text(ctx) -> str:
    exits = _facts(ctx)["exit"]
    meaning = {
        "ok": "the files were written and no sentence was dropped",
        "trimmed": "they were written and at least one sentence failed the checks and is listed under Not supported",
        "bad_input": "an input cannot be used, a flag is wrong, or `--out` holds results or cannot be written",
        "internal": "an internal error",
        "model": "the model or its replay failed (no credentials, a replay used up, an answer that stayed unusable)",
        "needs_answers": "the inputs do not give everything a diagnosis needs (the questions are in the report)",
    }
    if set(meaning) != set(exits):
        raise ValueError(f"cli.py has exit statuses {sorted(exits)}; the glossary describes {sorted(meaning)}")
    parts = [f"{_num(ctx, f'exit_{k}', exits[k], f'EXIT_{k.upper()} of cli.py')} {meaning[k]}" for k in
             sorted(meaning, key=lambda k: exits[k])]
    return "The status that `analyst-iv-diagnose diagnose` ends with: " + "; ".join(parts) + "."


def _case_seed(ctx):
    doc = (common.PROJECT_DIR / "tests/case/make_files.py").read_text(encoding="utf-8").split('"""')[1]
    m = re.search(r"\(seed (\d+),", doc)
    if not m:
        raise ValueError("tests/case/make_files.py no longer names the seed of the case")
    return _num(ctx, "case_seed", int(m.group(1)), "the seed named in the docstring of tests/case/make_files.py")


def glossary(ctx) -> str:
    f = _facts(ctx)
    c = ctx.cut
    import parts_close

    return ctx.fill("front-glossary", {
        "q_rev": parts_close.question_mark(ctx, "q_rev"),
        "steps_total": ctx.n("steps_total"), "cut_task": _num(ctx, "cut_task", c.last_task, "last task before the cut line"),
        "cut_step": ctx.n("cut_step"), "cut_gives": c.gives,
        "sections_count": _num(ctx, "sections_count", f["sections_count"], "rows of the table of contract 7.2"),
        "checks_total": _num(ctx, "checks_total", f["checks_total"], "headings '### 8.N Check N:' of the contract"),
        "repairs_max": _num(ctx, "repairs_max", f["repairs_max"], "DEFAULT_MAX_REPAIRS of repair.py"),
        "data_checks": _num(ctx, "data_checks", f["data_checks"], "rows of the table of contract 6"),
        "data_check_names": _plain_list(f["data_check_names"]),
        "word_classes": _num(ctx, "word_classes", f["word_classes"], "rows of the table of contract 8.4"),
        "gate_conditions": _num(ctx, "gate_conditions", f["gate_conditions"], "numbered rows of the table of contract 9.4"),
        "battery_total": ctx.n("battery_total"), "exit_text": _exit_text(ctx), "case_seed": _case_seed(ctx),
        "ci_job": _ci_job(), "last_task": _ids(ctx)[1],
        "origin_commit": _num(ctx, "origin_commit", f["origin_commit"], "the commit named by the Origin headers of the adapted files"),
        "rule_last": _num(ctx, "rule_last", f["rule_last"], "highest rule id Dn of the contract"),
        "rule_origin": _rule_origin(ctx),
    }, allow=("7-day", "NSDI 2014", "Tables 2 to 4", "Equation 4", "P23-186, 1993", "Example 5.1, with 13 age groups",
                  "Examples 2.1 to 2.3"))


# -------------------------------------------------------------------------------------------------- 30-index


def _rel(path: str) -> str:
    prefix = "analyst-iv-diagnose/"
    return path[len(prefix):] if path.startswith(prefix) else f"../{path}"


def _files(paths) -> str:
    return ", ".join(f"`{_rel(p)}`" for p in paths) if paths else "none"


_DELETE = re.compile(r"^- Delete[^:\n]*:(.*)$", re.M)


def _file_events(ctx) -> dict[str, dict[str, list[str]]]:
    """What each section does to the files, read from the section itself: the files it quotes whole (new when no
    earlier section quoted the path, else changed), the files it patches and the files its Delete line names."""
    def make():
        seen: set[str] = set()
        out = {}
        for t in ctx.tasks:
            blocks = _parsed(ctx, t.id)
            text = (common.SECTIONS / f"{t.id}.md").read_text(encoding="utf-8")
            files = list(dict.fromkeys(b.path for b in blocks if b.kind == "file"))
            patches = list(dict.fromkeys(b.path for b in blocks if b.kind == "patch"))
            deleted = [p for m in _DELETE.finditer(text) for p in re.findall(r"`([^`]+)`", m.group(1))]
            out[t.id] = {"creates": [p for p in files if p not in seen],
                         "changes": [p for p in files if p in seen] + [p for p in patches if p not in files],
                         "deletes": deleted}
            seen.update(files)
        return out
    return _cached(ctx, "file_events", make)


def index(ctx) -> str:
    cut = ctx.cut.last_task
    rows = ["| Task | Title | Step | Layer | Depends on | Part | Creates | Changes | Tests | Risk |",
            "| --- | --- | ---: | ---: | --- | --- | --- | --- | ---: | --- |"]
    layers = {t.id: t.layer for t in ctx.tasks}
    test_sum, changed_tests, more, fewer, final_sum = 0, 0, 0, 0, 0
    by_file = ctx.measured["tests_by_file"]
    for t in ctx.tasks:
        if any(layers[d] >= t.layer for d in t.depends_on):
            raise ValueError(f"{t.id}: a dependency is not of a lower layer")
        r = ctx.result(t.id)
        ev = _file_events(ctx)[t.id]
        creates, changes = ev["creates"], ev["changes"]
        if t.manual:
            tests = "manual"
        else:
            tests = common.fmt_int(r.tests)
            test_sum += r.tests
            own = sum(by_file.get(p.split("analyst-iv-diagnose/", 1)[1], 0) for p in creates
                      if p.startswith("analyst-iv-diagnose/tests/"))
            final_sum += own
            more, fewer = more + (own > r.tests), fewer + (own < r.tests)
        if any(p.startswith("analyst-iv-diagnose/tests/") for p in ev["changes"]):
            changed_tests += 1
        title = _cell(common.section_title(t)) + (" **The cut line is after this task.**" if t.id == cut else "")
        part = "first" if t.cut == "before" else "second"
        deps = ", ".join(t.depends_on) if t.depends_on else "none"
        change_text = _files(changes) if changes else "none"
        if ev["deletes"]:
            change_text = (change_text + "; " if changes else "") + "deletes " + _files(ev["deletes"])
        creates_text = _files(creates)
        if t.manual:  # a manual task edits files by hand, which the section lists: "none" would say it touches nothing
            creates_text = change_text = "by hand: see the task"
        rows.append(f"| {_tlink(ctx, t.id)} | {title} | {t.step} | {t.layer} | {deps} | {part} | {creates_text} | "
                    f"{change_text} | {tests} | {t.risk} |")
    if final_sum != ctx.n("tests_collected").value:
        raise ValueError(f"the test files that the sections create hold {final_sum} cases, the tree collects "
                         f"{ctx.n('tests_collected').value}: a test file is created by no section")
    return ctx.fill("front-index", {
        "tests_more": _num(ctx, "tests_final_more", more, "tasks whose own test files collect more cases in the finished tree than their record says"),
        "tests_fewer": _num(ctx, "tests_final_fewer", fewer, "tasks whose own test files collect fewer cases in the finished tree than their record says"),
        "cut_task": _num(ctx, "cut_task", cut, "last task before the cut line"),
        "tests_index_sum": _num(ctx, "tests_index_sum", test_sum, "sum of collected_tests of the result records"),
        "tests_collected": ctx.n("tests_collected"),
        "tests_changed_tasks": _num(ctx, "tests_changed_tasks", changed_tests,
                                    "tasks whose section quotes again, from an earlier section, a file under analyst-iv-diagnose/tests/"),
        "index_table": "\n".join(rows),
    })


# -------------------------------------------------------------------------------------------------- 40-how-to-review


def _proves_text(ctx) -> str:
    if ctx.replay is None:
        replay = ("The plan records no replay of the whole plan as it stands (the replays of parts of it are described under "
                  f"{anchor_link('*Replays*', 'Replays')}), so a green run of your own is the first evidence that the whole "
                  "plan as it stands, typed in order into a fresh copy, gives the tree that is quoted.")
    else:
        replay = ("A green replay says that the files and commands of the plan, typed in order into a fresh copy of the "
                  "repository, give the quoted outputs and a passing suite.")
    return (replay + " What it proves is that the plan is complete and consistent: every file is there, every command "
            "gives what is quoted, the suite and the linter pass. It does not prove that the tests guard what they "
            "should (the mutation table and the run of a tool after it are the evidence of that, and both are partial), that the design is right, that a "
            "model behaves as the replay files assume (the live run does that), that real data behaves like the synthetic "
            "case, or that the CI job works on GitHub or any platform but Linux.")


def _example_quote(ctx, tid: str) -> str:
    runs = [b for b in _parsed(ctx, tid) if b.kind == "run" and b.step and b.step.startswith("Step 4 ")]
    if not runs:
        raise ValueError(f"{tid}: no quoted run in Step 4")
    return runs[0].body


def review(ctx) -> str:
    qs = ctx.owner_questions()
    cnt = {k: _num(ctx, f"questions_{k}", sum(q["status"] == k for q in qs), f"entries of owner_questions.json with status {k}")
           for k in ("open", "answered", "default", "closed", "withdrawn")}
    first = _ids(ctx)[0]
    gate = ctx.last_gate()
    pytest_line = re.sub(r"^pytest: ", "", next(c for c in gate["checks"] if c.startswith("pytest: ")))
    return ctx.fill("front-review", {
        "questions_total": _num(ctx, "questions_total", len(qs) - cnt["withdrawn"].value, "entries of assembly/data/owner_questions.json that are not withdrawn"),
        "questions_open": cnt["open"], "questions_answered": cnt["answered"], "questions_default": cnt["default"],
        "questions_closed": cnt["closed"],
        "spec_refinements": ctx.n("spec_refinements"), "amendments": ctx.n("amendments"),
        "section_lines": ctx.n("section_lines"), "plan_path": _plan_path(),
        "quoted_lines": _num(ctx, "quoted_lines", _quoted_lines(ctx), "body lines of every file block of the sections (patch blocks not counted)"),
        "superseded_lines": _num(ctx, "superseded_lines", _superseded_lines(ctx),
                                 "body lines of the file blocks that a later block of the same path replaces or a later Delete line removes"),
        "superseded_percent": _num(ctx, "superseded_percent", round(100 * _superseded_lines(ctx) / _quoted_lines(ctx)),
                                   "the share of the quoted lines that are superseded, rounded to a whole percent"),
        "first_owner_heading": DECISIONS,
        "proves_text": _proves_text(ctx),
        "pytest_line": _num(ctx, "pytest_line", pytest_line, "the pytest line of the newest gate output"),
        "example_task": first, "example_quote": _example_quote(ctx, first),
        "replay_text": _replay_text(ctx),
        "mutations_total": ctx.n("mutations_total"), "mutations_caught": ctx.n("mutations_caught"),
        "mutations_not_caught": ctx.n("mutations_not_caught"), "mutations_equivalent": ctx.n("mutations_equivalent"),
    })


def _replay_text(ctx) -> str:
    if ctx.replay is None:
        return ("The whole plan is that task after task, in the order of the index; the order matters, because each task "
                "builds on the files of the earlier ones.")
    return (f"The record of the whole-plan replay is under [*{EVIDENCE}*](#{common.slug(EVIDENCE)}); repeating it is that, "
            "task after task, in the order of the index.")


PARTS = {
    "10-goal": goal,
    "12-for-the-owner": owner,
    "14-architecture-stack": architecture,
    "20-environment": environment,
    "22-executor": executor,
    "24-glossary": glossary,
    "30-index": index,
    "40-how-to-review": review,
}
