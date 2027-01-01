"""The closing parts of the plan document: evidence, decisions, refinements, what is not verified, owner questions.

PARTS (stem -> function of ctx; the stems are those of assemble.sh):
    60-evidence               Verification evidence: what the plan builds, the suite and the linter, the example
                              sentences, the red and green runs, the reviews made while building, the replays
    61-mutation-table         Mutation evidence: one row for each task and the list of changes that no test refuses
    62-review                 The critique of the whole plan, from data/review.json (called only when that file exists)
    70-decisions              Decisions made while planning, and the defaults taken where the contract is silent
    72-refinements            Where the design or the contract and the built code differ, one entry each
    80-not-verified           What is not verified, grouped and ranked, with the source of each item
    80-not-verified-tasks     What each task could not verify, from its result record
    90-owner-questions        Decisions for the owner; the same questions go to data/owner_questions.json

Text lives in assembly/templates/close-*.md with {{name}} marks; a mark takes its value from `_values` (a standard
number of common.STANDARD, an amendment number `am_<key>`, or one of CUSTOM below), never from the text itself. Tables
and lists made from records are built here and enter a template as a mark. Every number is registered with
ctx.num / ctx.n, so that generated/numbers.json says where it came from.

THE QUESTIONS (templates/close-questions.md). One block for each question, in the order of the document:

    ### Q<n>. <the question, as the heading of part 90 and of the owner box>
    Status: open | default | answered | closed | withdrawn
    Summary: one line, for the table of the owner box
    Answer: what the owner decided (answered), what the plan took (default), the outcome (closed: a count or a
            measurement settled it) or why there is nothing to decide (withdrawn: its premise was false; the question
            keeps its number, so that no later number and no link moves, and is not counted); absent when open
    Why: what the question is and why it matters (paragraphs allowed)
    Example: a worked case (optional)
    Options:
    - <label> :: <what it costs and what it changes>          (none for answered, closed and withdrawn)
    Recommended: <label> :: <reason>                           (none for answered, closed and withdrawn)
    Basis: recorded | planner          (recorded: a record gave the recommendation; planner: this part's own)
    Meanwhile: what the plan builds until the owner answers, and the task that builds it
    Affects: T25, T36
    Source: where the question is recorded (kept in owner_questions.json, never printed)

A key's value runs to the next key; `- ` lines under Options are one option each. The renderer makes the Markdown of
part 90 and the list that is saved as data/owner_questions.json (schema in common.py). Importing this module refreshes
that file when it is out of date, so that the front parts, which run before part 90, read the same questions; running
`python3 assembly/parts_close.py` does the same and prints what it wrote.

THE REVIEW FILE (data/review.json, written after the critique of the whole plan; schema and rules in
data/review.schema.txt): the date, a summary, the lenses and the findings with a severity and a disposition each. Part 62
counts them; it is built only when the file exists.
"""

from __future__ import annotations

import ast
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any, Callable

sys.dont_write_bytecode = True

import common  # noqa: E402  (assembly/ is on sys.path when build_parts.py or this file runs)

GLOSSARY = "Glossary and labels"
QUESTIONS_TEMPLATE = "close-questions"
REVIEW_SCHEMA = Path(common.DATA) / "review.schema.txt"

# ------------------------------------------------------------------------------------------------ small helpers


def G(label: str) -> str:
    """A link to the glossary, for the first use of a word that an analyst may not know."""
    return common.anchor_link(label, GLOSSARY)


_TOKEN = re.compile(r"(`+[^`\n]*`+|\[[^\]\n]*\]\([^)\n]*\)|<!--.*?-->)")
_TASK_ID = re.compile(r"\bT\d\d\b")


def md_safe(text: str, table: bool = False) -> str:
    """Escape what would vanish or break in Markdown (angle brackets, and the bar in a table) outside code spans."""
    parts = _TOKEN.split(text)
    for i in range(0, len(parts), 2):
        s = parts[i].replace("<", "&lt;").replace(">", "&gt;")
        parts[i] = s.replace("|", "\\|") if table else s
    out = "".join(parts)
    return out.replace("{{", "{ {").replace("}}", "} }")


def code(text: str) -> str:
    """A code span that survives a backtick inside the text."""
    run = max((len(m) for m in re.findall(r"`+", text)), default=0)
    fence = "`" * (run + 1)
    pad = " " if text.startswith("`") or text.endswith("`") else ""
    return f"{fence}{pad}{text}{pad}{fence}"


def _headings(ctx: common.Ctx) -> dict[str, str]:
    """Task id -> the heading text of its section (read from the section file; T38's differs from the others)."""
    cache = ctx.__dict__.setdefault("_close_headings", {})
    if not cache:
        for t in ctx.tasks:
            path = common.SECTIONS / f"{t.id}.md"
            first = path.read_text(encoding="utf-8").split("\n", 1)[0] if path.exists() else ""
            cache[t.id] = first[3:].strip() if first.startswith("## ") else ""
    return cache


def tlink(ctx: common.Ctx, tid: str) -> str:
    head = _headings(ctx).get(tid, "")
    return common.anchor_link(tid, head) if head else tid


def link_tasks(ctx: common.Ctx, text: str) -> str:
    """Turn every task id of the prose into a link to its section (not in code spans, links or fences or headings)."""
    out, fence = [], None
    for line in text.split("\n"):
        m = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if fence is None and m:
            fence = m.group(1)[0] * len(m.group(1))
        elif fence is not None and line.strip().startswith(fence) and set(line.strip()) <= set(fence[0]):
            fence = None
        elif fence is None and not line.startswith("#"):
            parts = _TOKEN.split(line)
            for i in range(0, len(parts), 2):
                parts[i] = _TASK_ID.sub(lambda mm: tlink(ctx, mm.group(0)), parts[i])
            line = "".join(parts)
        out.append(line)
    return "\n".join(out)


def table(header: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(header) + " |", "| " + " | ".join("---" for _ in header) + " |"]
    lines += ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join(lines)


def N(ctx: common.Ctx, name: str, value: Any, how: str, digits: int | None = None) -> common.Num:
    return ctx.num(name, value, how, digits)


# ------------------------------------------------------------------------------------------------ amendment numbers

# key -> a regex that the title of one amendment (a numbered item of the build contract's last section) matches
AM_KEYS = {
    "imports": r"^Imports from", "modules": r"^Eight modules", "model": r"^The model layer is main",
    "replayfile": r"^The replay file", "modelflag": r"^`--model` defaults", "nousage": r"^No usage",
    "nocopy": r"^No copy marker", "word": r"^The Word reader is light", "counts": r"^The counts of section 8",
    "t25": r"^Built by T25", "rev25": r"^Decided after the review of T18 to T25", "t26": r"^Built by T26",
    "t27": r"^Built by T27", "t28": r"^Built by T28", "t29": r"^Built by T29", "t31": r"^Built by T31",
    "t32": r"^Built by T32", "fix32": r"^Fix of the review of T26 to T32", "t33": r"^Built by T33",
    "t34": r"^Built by T34", "t35": r"^Built by T35", "t36": r"^Built by T36", "t37": r"^Built by T37",
    "fix37": r"^Built by the fix run for the review of T33 to T37",
    "fix2": r"^Built by the second fix run",
}


def am(ctx: common.Ctx, key: str) -> common.Num:
    pat = AM_KEYS[key]
    hits = [a for a in ctx.amendments if re.search(pat, a.title)]
    if len(hits) != 1:
        raise ValueError(f"amendment key {key!r} matches {len(hits)} amendments (pattern {pat!r}); titles: "
                         f"{[a.title for a in ctx.amendments]}")
    return N(ctx, f"amendment_{key}", hits[0].number, f"number of the amendment of the build contract whose title matches {pat!r}")


def amendment(ctx: common.Ctx, key: str):
    return next(a for a in ctx.amendments if a.number == am(ctx, key).value)


# ------------------------------------------------------------------------------------------------ the built tree

_SRC = common.PROJECT_DIR / "src" / "analyst_iv_diagnose"


def _assigned(path: Path, name: str) -> Any:
    """The literal that `name = <literal>` assigns at module level of a file of the built tree (ast, no import)."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in tree.body:
        target = node.target if isinstance(node, ast.AnnAssign) else (node.targets[0] if isinstance(node, ast.Assign) else None)
        if isinstance(target, ast.Name) and target.id == name and getattr(node, "value", None) is not None:
            return ast.literal_eval(node.value)
    raise ValueError(f"{path.name}: no module-level literal {name}")


def _has_origin(rel: str) -> bool:
    """Whether the built file `rel` (under src/analyst_iv_diagnose) starts with an origin header."""
    return (_SRC / rel).read_text(encoding="utf-8").startswith("# Origin:")


def _parameter_entries(c: common.Ctx) -> common.Num:
    """The rows of PARAMETERS in the built parameters.py (ast, no import)."""
    tree = ast.parse((_SRC / "parameters.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id == "PARAMETERS" and isinstance(node.value, ast.Tuple):
            return N(c, "parameter_entries", len(node.value.elts), "rows of PARAMETERS in the built parameters.py, counted with ast")
    raise ValueError("parameters.py: no module-level tuple PARAMETERS")


def _seg_cap(c: common.Ctx) -> common.Num:
    return N(c, "segment_value_cap", _assigned(_SRC / "readers" / "retention.py", "_MAX_SEGMENT_VALUES"),
             "readers/retention.py _MAX_SEGMENT_VALUES, read with ast from the built tree")


def _docx_cap(c: common.Ctx) -> common.Num:
    return N(c, "docx_part_cap", _assigned(_SRC / "readers" / "docx.py", "MAX_PART"),
             "readers/docx.py MAX_PART, read with ast from the built tree")


def _default_ages(c: common.Ctx) -> common.Num:
    ages = _assigned(_SRC / "header.py", "_DEFAULT_AGES")
    text = ", ".join(str(a) for a in ages[:-1]) + f" and {ages[-1]}"
    return N(c, "default_ages", text, "header.py _DEFAULT_AGES, read with ast from the built tree")


def _imported_names(c: common.Ctx) -> common.Num:
    return N(c, "imported_names", len(c.measured["slice1_imports"]),
             "names the built package imports from slice 1 (measured, ast scan of src)")


def counted(c: common.Ctx, name: str, n: int, noun: str, how: str, plural: str | None = None) -> common.Num:
    """A count with its noun in the right number: 'no dependency', 'one dependency', '3 dependencies'."""
    c.registry.record(name, n, how, c.current)
    text = f"no {noun}" if n == 0 else f"one {noun}" if n == 1 else f"{n:,} {plural or noun + 's'}"
    return common.Num(text, name, n)


def _dependencies(c: common.Ctx) -> common.Num:
    return counted(c, "dependencies", len(c.measured["pyproject"]["dependencies"]), "dependency",
                   "dependencies of the built pyproject.toml", "dependencies")


def _defaults_n(c: common.Ctx) -> common.Num:
    return N(c, "defaults_n", len(_defaults(c)), "numbered defaults of the build contract's section on defaults")


def _word_classes(c: common.Ctx) -> common.Num:
    """The count of word classes the built README states (read once from the tree, with its own phrase)."""
    text = (common.PROJECT_DIR / "README.md").read_text(encoding="utf-8")
    m = re.search(r"(\d+) word classes", text)
    if not m:
        raise ValueError("README.md of the built tree no longer says 'N word classes'")
    return N(c, "word_classes", int(m.group(1)), "the phrase 'N word classes' of the README of the built tree")


def _inflected_tried(c: common.Ctx) -> common.Num:
    return N(c, "inflected_tried", 28, "sentences with an inflected or hedged form of a listed causal word that the critique of the whole plan tried against the six checks: all passed")


def _inflected_listed(c: common.Ctx) -> common.Num:
    return N(c, "inflected_listed", 14, "listed causal forms that the same critique tried in the same frame: all were refused")


def _batteries(c: common.Ctx) -> common.Num:
    return N(c, "battery_rows", c.measured["rules_battery"], "rows of tests/data/rules with a battery tag (measured)")


def _layers(c: common.Ctx) -> common.Num:
    return N(c, "layers", max(t.layer for t in c.tasks), "greatest layer of the tasks in final.json")


def _max_chain(c: common.Ctx) -> common.Num:
    return N(c, "task_depth", _depth(c), "length of the longest chain of depends_on in final.json")


def _depth(c: common.Ctx) -> int:
    best: dict[str, int] = {}
    for t in c.tasks:
        best[t.id] = 1 + max((best[d] for d in t.depends_on), default=0)
    return max(best.values())


def _risk_high(c: common.Ctx) -> common.Num:
    return N(c, "tasks_high_risk", sum(t.risk == "high" for t in c.tasks), "tasks of final.json with risk high")


_RULES_MD = common.P2 / "rebase" / "RULES.md"


def _act_markers(c: common.Ctx) -> common.Num:
    """Count of the markers of D16 free text: draft.ACT_MARKERS is a split string, so it is read as a literal piece."""
    tree = ast.parse((_SRC / "draft.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.AnnAssign) and getattr(node.target, "id", "") == "ACT_MARKERS":
            call = node.value
            while isinstance(call, ast.Call) and not (isinstance(call.func, ast.Attribute) and call.func.attr == "split"):
                call = call.args[0] if call.args else None
            if call is None:
                break
            words = ast.literal_eval(call.func.value).split(call.args[0].value)
            return N(c, "act_markers", len(words), "draft.py ACT_MARKERS (the string that it splits), read with ast")
    raise ValueError("draft.py: ACT_MARKERS is no longer a split string")


def _seeds_seconds(c: common.Ctx) -> common.Num:
    m = re.search(r"three gate seeds \(~(\d+) s\) are kept", _notes())
    if not m:
        raise ValueError("the build notes no longer say what the three gate seeds cost")
    return N(c, "seeds_seconds", int(m.group(1)), "the build notes, owner questions of the fix run for T26 to T32 (about)")


def _swap_failed(c: common.Ctx) -> common.Num:
    m = re.search(r"the suite gave (\d+) failed, ([\d,]+) passed", _RULES_MD.read_text(encoding="utf-8"))
    if not m:
        raise ValueError("the re-base rules no longer give the result of the ledger trial")
    return N(c, "swap_failed", int(m.group(1)), "the re-base rules, decision on the ledger (trial of option B in a copy of the tree)")


def _design_decisions(c: common.Ctx) -> common.Num:
    rows = c.design_table("2.")[1:]
    names = [re.sub(r"\s*\(round \d+\)", "", re.sub(r"^\d+\.\s*", "", r[0])).strip() for r in rows]
    return N(c, "design_decisions", "; ".join(n[:1].lower() + n[1:] for n in names), "first column of the design's table of decisions")


def _gate_seeds(c: common.Ctx) -> common.Num:
    return N(c, "gate_seeds", len(_assigned(common.PROJECT_DIR / "tests" / "test_gate_seeds.py", "SEEDS")),
             "tests/test_gate_seeds.py SEEDS, read with ast from the built tree")


def _checks_total(c: common.Ctx) -> common.Num:
    text = common.CONTRACT_COMMITTED.read_text(encoding="utf-8")
    return N(c, "checks_total", len(re.findall(r"^### 8\.\d+ Check \d+:", text, re.MULTILINE)), "headings '### 8.N Check N:' of the contract")


_WORD_NUMBERS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5}


def _count_statements(c: common.Ctx, stated: int) -> common.Num:
    """Where the committed contract and design write the count that the contract states: `contract 1, design 11, ...`, read
    from the files, so that the owner question that names the edits cannot go out of step with them."""
    found = []
    for name, path in (("contract", common.CONTRACT_COMMITTED), ("design", common.DESIGN)):
        section = None
        for line in path.read_text(encoding="utf-8").splitlines():
            heading = re.match(r"## (\d+)\. ", line)
            if heading:
                section = heading.group(1)
            if section and re.search(rf"(?<![\d,.]){stated}(?![\d,]|\.\d)", line) and f"{name} {section}" not in found:
                found.append(f"{name} {section}")
    if found != ["contract 1", "design 11", "design 12", "design 15"]:
        raise ValueError(f"the committed contract and design state the count {stated} in {found}: owner question Q1 names "
                         "contract 1, design 11, design 12 and design 15")
    return N(c, "examples_statements", ", ".join(found[:-1]) + " and " + found[-1], "the sections of the committed contract and design that write the contract's count")


def _example_cells(c: common.Ctx) -> dict[str, common.Num]:
    """The two sums of the count of example sentences, read from the contract's own statement and from the tables of section 8.

    The contract's line says `169 cells: four repeat another row's cell, one is a report text, and one example ... is run but
    printed only by its twin`; the amendment on the counts says what the tables hold (cells that carry text, repeats, the two
    report texts, the one example that no cell prints). Each sum must give the count that the plan states for it."""
    line = re.search(r"\((\d+) sentences run, in \d+ rows of section 8; the tables print (\d+) cells: (\w+) repeat another row's "
                     r"cell, (\w+) is a report text, and (\w+) example", common.CONTRACT_COMMITTED.read_text(encoding="utf-8"))
    if not line:
        raise ValueError("the committed contract no longer states its count of example sentences in the form that the owner questions read")
    stated, cells, repeats, reports, hidden = (int(line.group(1)), int(line.group(2)), *(_WORD_NUMBERS[line.group(i)] for i in (3, 4, 5)))
    tables = re.search(r"give (\d+) cells that carry text \((\d+) sentence cells and the (\w+) report texts of D17\), (\d+) cells that repeat "
                       r".*? and so (\d+) sentences run \((\d+) distinct printed sentences and the D8 Pass on a `within` series",
                       amendment(c, "counts").text, re.S)
    if not tables:
        raise ValueError("the amendment on the counts no longer says what the tables of section 8 hold, in the form that the owner questions read")
    text_cells, sentence_cells, repeats_t, run, distinct = (int(tables.group(1)), int(tables.group(2)), int(tables.group(4)),
                                                          int(tables.group(5)), int(tables.group(6)))
    reports_t = _WORD_NUMBERS[tables.group(3)]
    if cells - repeats - reports + hidden != stated or stated != c.n("examples_contract").value:
        raise ValueError("the contract's own sum does not give the count that it states")
    if text_cells - repeats_t - reports_t + hidden != run or run != c.n("examples_final").value or sentence_cells - repeats_t + hidden != run \
            or distinct + hidden != run:
        raise ValueError("the sum of the tables does not give the count that the plan builds")
    how = "the contract's statement of its count (section 1) and the amendment on the counts of section 8"
    return {
        "examples_sum_contract": N(c, "examples_sum_contract", f"{cells} - {repeats} - {reports} + {hidden} = {stated}", how),
        "examples_sum_tables": N(c, "examples_sum_tables", f"{text_cells} - {repeats_t} - {reports_t} + {hidden} = {run}", how),
        "cells_sentence": N(c, "cells_sentence", sentence_cells, how),
        "repeats_contract": N(c, "repeats_contract", repeats, how),
        "repeats_tables": N(c, "repeats_tables", repeats_t, how),
        "examples_statements": _count_statements(c, stated),
    }


def _limit_of_door(c: common.Ctx) -> common.Num:
    """The size that the door allows a CSV file, from the built inputs.py (`_LIMITS`, read with ast), in whole megabytes."""
    tree = ast.parse((_SRC / "inputs.py").read_text(encoding="utf-8"))
    for node in tree.body:
        target = node.target if isinstance(node, ast.AnnAssign) else None
        if isinstance(target, ast.Name) and target.id == "_LIMITS" and isinstance(node.value, ast.Dict):
            for key, val in zip(node.value.keys, node.value.values):
                if isinstance(key, ast.Constant) and key.value == "csv" and isinstance(val, ast.Tuple):
                    size = ast.literal_eval(val.elts[0])
                    return N(c, "door_limit", f"{size // 1_000_000} MB", "inputs.py _LIMITS for a CSV file, read with ast from the built tree")
    raise ValueError("inputs.py: no _LIMITS entry for a CSV file")


def _echo_cells(c: common.Ctx) -> common.Num:
    """A refusal echoes the first problem and keeps at most _MAX_PROBLEMS problems: so many cells in one message."""
    kept = _assigned(_SRC / "readers" / "table.py", "_MAX_PROBLEMS")
    return N(c, "echo_cells", kept + 1, "readers/table.py _MAX_PROBLEMS (read with ast) and the first problem, which the message repeats")


# Numbers that were measured once, by running the built command or the built checks, and that nothing in the build can count
# again. Each is registered with the way it was measured; a new measurement replaces the value here and the text follows.
_MEASURED_ONCE: dict[str, tuple[Any, int | None, str]] = {
    "lifecycle_passing": (13, None, "words of the contract's list for the lifecycle that pass all six checks in a sentence that cites "
                                    "retention entries only (one sentence for each word, run through the built checks)"),
    "lifecycle_listed": (15, None, "words that the contract's rule D19 lists for the lifecycle (the ones that the question names)"),
    "worst_seconds": (22, None, "seconds, about, of one run of the command on a retention file at the door's size limit with the most "
                                "segment values and the most cohort days that fit (21.9 and 23.5 in two runs, one machine)"),
    "worst_gb": (0.6, 1, "gigabytes of memory of the same run (621 MB, one machine)"),
    "worst_days": (7900, None, "cohort days of the retention file of the same run (a file of 19.55 MB)"),
    "echo_cell_chars": (131072, None, "characters that Python's csv module allows in one field; no reader changes the limit"),
    "echo_mb": (2.75, 2, "megabytes of the error message of a file whose cells are each 131,000 characters long (2,752,568 bytes)"),
    "echo_seconds": (2, None, "seconds, about, to refuse that file (1.2 to 2.3 in three runs, one machine)"),
    "uncapped_minutes": (8, None, "minutes after which a table of 5,000 segment values, read with the cap taken out, had not finished (a run stopped at 500 s)"),
}


def _once(name: str) -> Callable[[common.Ctx], common.Num]:
    value, digits, how = _MEASURED_ONCE[name]
    return lambda c: N(c, name, value, how, digits)


CUSTOM: dict[str, Callable[[common.Ctx], Any]] = {
    "gate_seeds": _gate_seeds, "checks_total": _checks_total,
    "segment_value_cap": _seg_cap, "docx_part_cap": _docx_cap, "default_ages": _default_ages,
    "imported_names": _imported_names, "dependencies": _dependencies, "defaults_n": _defaults_n,
    "word_classes": _word_classes, "inflected_tried": _inflected_tried, "inflected_listed": _inflected_listed, "battery_rows": _batteries, "layers": _layers, "task_depth": _max_chain,
    "tasks_high_risk": _risk_high, "act_markers": _act_markers, "seeds_seconds": _seeds_seconds,
    "swap_failed": _swap_failed, "design_decisions": _design_decisions,
    "door_limit": _limit_of_door, "echo_cells": _echo_cells,
    **{name: _once(name) for name in _MEASURED_ONCE},
}


def values_for(ctx: common.Ctx, text: str, extra: dict[str, Any] | None = None) -> dict[str, Any]:
    """A value for every mark of a template: the caller's own, an amendment number, a standard or a custom number."""
    extra = extra or {}
    out: dict[str, Any] = {}
    for mark in sorted(set(common._MARK.findall(text))):
        if mark in extra:
            out[mark] = extra[mark]
        elif mark.startswith("am_"):
            out[mark] = am(ctx, mark[3:])
        elif mark.startswith("q_") or mark.startswith("id_"):
            out[mark] = question_mark(ctx, mark)
        elif mark.startswith("gl_"):
            out[mark] = G(mark[3:].replace("_", " "))
        elif mark in common.STANDARD:
            out[mark] = ctx.n(mark)
        elif mark in CUSTOM:
            out[mark] = CUSTOM[mark](ctx)
        elif mark in ("examples_sum_contract", "examples_sum_tables", "cells_sentence", "repeats_contract", "repeats_tables", "examples_statements"):
            out[mark] = _example_cells(ctx)[mark]
        else:
            raise KeyError(f"template mark {{{{{mark}}}}} has no source (standard number, amendment, custom number or extra)")
    return out


def render(ctx: common.Ctx, name: str, extra: dict[str, Any] | None = None) -> str:
    text = ctx.template(name)
    return ctx.fill(name, values_for(ctx, text, extra))


# ------------------------------------------------------------------------------------------------ records of the build

_WORDS = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6}


def _notes() -> str:
    return common.NOTES_MD.read_text(encoding="utf-8")


def _defaults(ctx: common.Ctx) -> list[tuple[int, str, str]]:
    """(number, title, text) of the numbered defaults of the build contract's section on defaults."""
    lines = common.CONTRACT_AMENDED.read_text(encoding="utf-8").split("\n")
    start = next((i for i, ln in enumerate(lines) if ln.startswith("## 12.")), None)
    if start is None:
        raise ValueError("the build contract has no section '## 12.'")
    items = []
    for ln in lines[start + 1:]:
        if ln.startswith("## "):
            break
        m = re.match(r"^(\d+)\. \*\*(.+?)\*\*\s*(.*)$", ln)
        if m:
            items.append((int(m.group(1)), m.group(2).strip().rstrip("."), m.group(3).strip()))
    if [i[0] for i in items] != list(range(1, len(items) + 1)) or not items:
        raise ValueError(f"the defaults are not numbered 1..n in order: {[i[0] for i in items]}")
    return items


def review_sections() -> list[dict]:
    """The reviews made while building, from the build notes: tasks, lenses, findings, confirmed, refuted, other, fix."""
    text = _notes()
    out = []
    for m in re.finditer(r"^## Review of (T\d\d)-(T\d\d)\b.*?(?=^## |\Z)", text, re.M | re.S):
        body = m.group(0)
        f = re.search(r"(\d+) findings: (\d+) confirmed(?: \((\d+) major\))?(?:, (\d+) unclear)?, (\d+) refuted(?:, (\d+) plan notes?)?", body)
        lens = re.search(r"\b(two|three|four|five|six) lenses", body)
        if not f or not lens:
            raise ValueError(f"the review of {m.group(1)}-{m.group(2)} in the build notes no longer states its findings and lenses")
        fixed = re.search(r"Fixed \((\d+) of the (\d+) confirmed\)", body)
        handled = re.search(r"(\d+) items handled: (\d+) fixed, (\d+) cut(?: \([^)]*\))?, (\d+) left on purpose", body)
        out.append({
            "first": m.group(1), "last": m.group(2), "lenses": _WORDS[lens.group(1)], "findings": int(f.group(1)),
            "confirmed": int(f.group(2)), "major": int(f.group(3) or 0), "unclear": int(f.group(4) or 0),
            "refuted": int(f.group(5)), "plan_notes": int(f.group(6) or 0),
            "fixed": int(fixed.group(1)) if fixed else (int(handled.group(2)) if handled else None),
            "cut": int(handled.group(3)) if handled else None,
            "left": (int(fixed.group(2)) - int(fixed.group(1))) if fixed else (int(handled.group(4)) if handled else None),
            "handled": sum(int(handled.group(i)) for i in (2, 3, 4)) if handled else None,
            "mostly_refuted": len(re.findall(r"mostly refuted", body)),
        })
    if len(out) < 3:
        raise ValueError("the build notes hold fewer than three reviews")
    return out


def early_review() -> dict:
    """The early review of two tasks that the notes list among the defects found on the way (counts only)."""
    text = _notes()
    m = re.search(r"Early review \((\w+) lenses\) of (T\d\d)/(T\d\d): (\d+) findings, (\d+) confirmed(?: \([^)]*\))?, "
                  r"(\d+) refuted, (\d+) nits; dispositions in (\S+?)[.;]?$", text, re.M)
    if not m:
        raise ValueError("the build notes no longer hold the early review of two tasks in the form this part reads")
    return {"lenses": _WORDS[m.group(1)], "first": m.group(2), "last": m.group(3), "findings": int(m.group(4)),
            "confirmed": int(m.group(5)), "refuted": int(m.group(6)), "nits": int(m.group(7)),
            "record_exists": (common.WORK.parent / m.group(8)).exists() or (common.WORK / m.group(8).removeprefix("work/")).exists()}


def partial_replay() -> dict | None:
    """The newest replay of a part of the plan whose log is finished: counts, tasks and whether its digest is this text's."""
    logs = []
    for log in common.WORK.glob("partial-*/log.txt"):
        text = log.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"^replayed: (\d+) files written, (\d+) files copied, (\d+) patches applied, (\d+) commands run, "
                      r"(\d+) output difference\(s\), (\d+) fatal problem\(s\); whole suite at the end: (\d+) passed; "
                      r"blocks digest ([0-9a-f]+)", text, re.M)
        p = re.search(r"^parsed (\d+) blocks: .*?tasks: \[([^\]]*)\]", text, re.M)
        if m and p:
            logs.append((log.stat().st_mtime, log, m, p))
    if not logs:
        return None
    _, log, m, p = max(logs, key=lambda x: x[0])
    tasks = re.findall(r"T\d\d", p.group(2))
    return {"dir": log.parent.name, "blocks": int(p.group(1)), "tasks": tasks, "files": int(m.group(1)),
            "patches": int(m.group(3)), "commands": int(m.group(4)), "differences": int(m.group(5)),
            "fatal": int(m.group(6)), "suite": int(m.group(7)), "digest": m.group(8)}


def _sections_digest() -> tuple[int, str]:
    """(blocks, digest) that the replay tool computes over the sections T00 to the last built task, as they are now."""
    rp = common._tool("replay_plan")
    text = "".join((common.SECTIONS / f"{tid}.md").read_text(encoding="utf-8") for tid in _built_ids())
    blocks = rp.parse(text)
    return len(blocks), rp.block_digest(blocks)


def _built_ids() -> list[str]:
    return [t["id"] for t in common.read_json(common.FINAL_JSON)["tasks"] if not t["title"].rstrip().endswith("(manual)")]


def gate_facts(ctx: common.Ctx) -> dict:
    gate = ctx.last_gate()
    if not gate or gate["passed"] is None or not gate["gate_pass"]:
        raise ValueError("the newest gate output is missing or did not pass")
    imports = [re.search(r"check_imports: (\d+) imports, (\d+) problems", c) for c in gate["checks"] if c.startswith("check_imports")]
    headers = [re.search(r": (\d+) problems$", c) for c in gate["checks"] if c.startswith("check_headers")]
    copies = [re.search(r"copy markers in sections: (\d+)", c) for c in gate["checks"] if c.startswith("copy markers")]
    if len(imports) != 1 or not imports[0] or not headers or not all(headers) or len(copies) != 1 or not copies[0]:
        raise ValueError(f"the gate output {gate['name']} no longer has the lines of check_imports, check_headers and copy markers")
    return {"passed": gate["passed"], "seconds": gate["seconds"], "ruff": gate["ruff_clean"],
            "imports": int(imports[0].group(1)), "imports_problems": int(imports[0].group(2)),
            "headers": len(headers), "headers_problems": sum(int(h.group(1)) for h in headers),
            "copies": int(copies[0].group(1))}


# ------------------------------------------------------------------------------------------------ 61-mutation-table


def _heavy_range(ctx: common.Ctx) -> tuple[list[str], list[str]]:
    """Tasks whose changes were tried on the earlier, larger base, and those of them that were run again."""
    text = _notes()
    m = re.search(r"Mutation records of (T\d\d)-(T\d\d) were measured on the heavy base; only the changes the writers named "
                  r"were re-run \(([^)]*)\)", text)
    if not m:
        raise ValueError("the build notes no longer say which mutation records were measured on the earlier base")
    ids = [t.id for t in ctx.tasks]
    span = ids[ids.index(m.group(1)): ids.index(m.group(2)) + 1]
    again = sorted(set(re.findall(r"T\d\d", m.group(3))))
    return span, again


def _requoted(ctx: common.Ctx, span: list[str]) -> dict[str, list[str]]:
    """Tasks tried at their own build (not on the earlier base) that created a source file which a later task changes."""
    import parts_front  # the reading of the sections that part 14 uses for the index

    events = parts_front._file_events(ctx)
    order = [t.id for t in ctx.tasks]
    out: dict[str, list[str]] = {}
    for t in ctx.built_tasks:
        if t.id in span:
            continue
        later = {u for p in events[t.id]["creates"] if "/src/" in p
                 for u in order[order.index(t.id) + 1:] if p in events[u]["changes"]}
        if later:
            out[t.id] = sorted(later)
    return out


def _requoted_n(ctx: common.Ctx, requoted: dict[str, list[str]]) -> common.Num:
    return N(ctx, "mutation_requoted_n", len(requoted),
             "tasks tried at their own build that created a source file which a later task changes (the sections' file blocks and patches)")


def part_mutation_table(ctx: common.Ctx) -> str:
    totals = ctx.mutation_totals()
    span, again = _heavy_range(ctx)
    requoted = _requoted(ctx, span)
    rows, listing = [], []
    for t in ctx.built_tasks:
        r = ctx.results[t.id]
        low = t.id.lower()
        tried = N(ctx, f"mut_{low}_tried", len(r.mutations), f"entries of work/{t.id}/mutations.json")
        refused = N(ctx, f"mut_{low}_refused", r.mutations_caught, f"entries of work/{t.id}/mutations.json with caught true")
        not_refused = N(ctx, f"mut_{low}_not", r.mutations_not_caught, f"entries of work/{t.id}/mutations.json with caught false")
        base = ("earlier base, some repeated here" if t.id in again else "earlier base") if t.id in span else "its own build"
        rows.append([tlink(ctx, t.id), md_safe(common.section_title(t), table=True), str(tried), str(refused), str(not_refused), base])
        if r.mutations_not_caught:
            items = [f"- {code(m.change)}: {md_safe(m.note)}" for m in r.mutations if not m.caught]
            listing.append(f"**{t.id}** ({not_refused} of {tried}):\n\n" + "\n".join(items))
    rows.append(["", "**All tasks**", f"**{ctx.n('mutations_total')}**", f"**{ctx.n('mutations_caught')}**",
                 f"**{ctx.n('mutations_not_caught')}**", ""])
    again_links = ", ".join(tlink(ctx, t) for t in again)
    extra = {
        "mutation_table": table(["Task", "Title", "Changes tried", "Refused", "Not refused", "Tried on"], rows),
        "not_refused_list": "\n\n".join(listing),
        "tasks_with_records": N(ctx, "tasks_with_records", totals["tasks"], "tasks with a result record and a mutation record"),
        "tasks_not_refused": N(ctx, "tasks_with_unrefused", sum(1 for t in ctx.built_tasks if ctx.results[t.id].mutations_not_caught),
                               "tasks with at least one entry that has caught false"),
        "requoted_n": _requoted_n(ctx, requoted),
        "own_build_n": N(ctx, "mutation_own_build_n", sum(1 for t in ctx.built_tasks if t.id not in span),
                         "built tasks that are not on the earlier base"),
        "requoted_tasks": ", ".join(tlink(ctx, t) for t in requoted),
        "earlier_base_first": tlink(ctx, span[0]), "earlier_base_last": tlink(ctx, span[-1]), "run_again": again_links,
        "tool_run_link": common.anchor_link("_" + _RUN_HEADING + "_", _RUN_HEADING),
    }
    text = render(ctx, "close-mutation", extra)
    if common.MUTATION_RUN_JSON.exists():
        text += "\n\n" + part_mutation_run(ctx)
    return text


# The run of a mutation tool over the finished package (data/mutation_run.json, made by the builder of the build's scratch
# tools): the counts, a table for each module and every change that no test refuses, grouped by the kind of the verdict.
_KIND_TEXT = {
    "equivalent": "Equivalent: no input and no caller can tell the change from the original.",
    "unreachable": "Unreachable: the changed line runs only under a guard that no entry point of the package can make true.",
    "unpinned_text": "Unpinned text: a sentence of the prompt that the command sends to a model, which no test reads on purpose.",
    "evidence_other": "Gap with no test: behaviour that no test executes, left untested because a test could only pin a detail that the contract does not fix.",
    "evidence_record": "Gap with no test: a flag of a record class (`frozen`, `kw_only`, `slots`) changed; what it changes is the error of an assignment that nothing in the package makes.",
}
_KIND_ORDER = ("equivalent", "unreachable", "unpinned_text", "evidence_other", "evidence_record")


def _squeeze(text: str, width: int) -> str:
    one = re.sub(r"\s+", " ", text).strip().replace("{{", "{ {").replace("}}", "} }")
    return one if len(one) <= width else one[: width - 3] + "..."


def _fence_of(text: str) -> str:
    run = max((len(m) for m in re.findall(r"`+", text)), default=0)
    return "`" * max(3, run + 1)


def _fenced(text: str) -> str:
    fence = _fence_of(text)
    return f"{fence}text\n{text}\n{fence}"


_RUN_HEADING = "Mutation run over the finished tree"


def _run_marks(ctx: common.Ctx) -> dict[str, Any]:
    """The link to the tool-made run and the counts that other parts quote (registered under the same names as part 61's)."""
    data = common.read_json(common.MUTATION_RUN_JSON)
    how = " (data/mutation_run.json)"
    return {
        "tool_run_link": common.anchor_link("_" + _RUN_HEADING + "_", _RUN_HEADING),
        "run_recorded_n": N(ctx, "mrun_recorded", data["recorded"], "changes recorded" + how),
        "run_error_n": N(ctx, "mrun_error", data["error"], "changes after which the selected test files could not be imported" + how),
        "run_timeout_n": N(ctx, "mrun_timeout", data["timeout"], "changes that made the selected tests run into the time limit" + how),
        "run_left_n": N(ctx, "mrun_left", len(data["left"]), "survivors with no test after the pins" + how),
        "run_equivalent_n": N(ctx, "mrun_equivalent", data["equivalent"], "survivors judged equivalent" + how),
    }


def part_mutation_run(ctx: common.Ctx) -> str:
    data = common.read_json(common.MUTATION_RUN_JSON)
    by_file = ctx.measured["tests_by_file"]
    pins = {f: n for f, n in by_file.items() if re.fullmatch(r"tests/test_pins_[a-z_]+\.py", f)}
    if not pins:
        raise ValueError("data/mutation_run.json exists but the built tree has no tests/test_pins_*.py: add the pin files to the "
                         "sandbox before the plan is assembled")
    pin_task = "T36"
    quoted = (common.SECTIONS / f"{pin_task}.md").read_text(encoding="utf-8")
    if missing := sorted(f for f in pins if f.split("/")[-1] not in quoted):
        raise ValueError(f"{pin_task} does not quote the pin files {missing}; add them to its template before the plan is assembled")
    mods = data["modules"]
    killed = data["first_pass_killed"] + data["confirm_killed"] + data["suite_killed"]
    weak = data["timeout"] + data["error"]
    gaps = data["pinned"] + data["evidence_record"] + data["evidence_other"]
    left = len(data["left"])
    if data["survivors"] != data["pinned"] + left or data["survivors"] != data["equivalent"] + data["unreachable"] + data["unpinned_text"] + gaps:
        raise ValueError("data/mutation_run.json: the survivors do not add up")
    if sum(data["gap_by_severity"].values()) != gaps:
        raise ValueError("data/mutation_run.json: the gaps by severity do not add up")
    if data["recorded"] != killed + weak + data["survivors"]:
        raise ValueError("data/mutation_run.json: the end states do not add up to the changes recorded")
    a = lambda name, value, how, digits=None: N(ctx, f"mrun_{name}", value, f"{how} (data/mutation_run.json)", digits)  # noqa: E731
    strict_before = 100 * killed / data["recorded"]
    strict_after = 100 * (killed + data["pinned"]) / data["recorded"]
    loose_after = 100 * (killed + data["pinned"] + weak) / data["recorded"]
    headline = table(
        ["End state of a change", "Changes"],
        [["Refused by a failing test (the first run of the selected tests, the run of the whole suite, or a whole-suite run of a line no test reaches alone)", str(a("killed", killed, "changes killed by a test"))],
         ["Refused by a time-out of the selected tests (a loop that never ends)", str(a("timeout", data["timeout"], "changes that made the selected tests run into the time limit"))],
         ["Refused by an import error (no test file of the selected tests could be imported)", str(a("error", data["error"], "changes after which the selected test files could not be imported"))],
         ["Survived, judged a gap, and now pinned by a new test", str(a("pinned", data["pinned"], "gaps that a test of the pin files kills"))],
         ["Survived, judged equivalent", str(a("equivalent", data["equivalent"], "survivors judged equivalent"))],
         ["Survived, judged unreachable", str(a("unreachable", data["unreachable"], "survivors judged unreachable"))],
         ["Survived, judged unpinned text", str(a("unpinned_text", data["unpinned_text"], "survivors judged unpinned text"))],
         ["Survived, judged a gap, and left without a test", str(a("gaps_left", data["evidence_record"] + data["evidence_other"], "gaps with no test"))],
         ["**All changes tried**", f"**{a('recorded', data['recorded'], 'changes recorded')}**"]])
    mod_lines = [f"{'module':<24}{'tried':>7}{'killed':>8}{'time-out':>9}{'error':>7}{'survived':>9}{'pinned':>8}{'left':>6}"]
    for m, c in mods.items():
        kd = c.get("killed_first", 0) + c.get("killed_confirm", 0) + c.get("killed_suite", 0)
        lf = c.get("equivalent", 0) + c.get("unreachable", 0) + c.get("unpinned_text", 0) + c.get("evidence_other", 0) + c.get("evidence_record", 0)
        mod_lines.append(f"{m:<24}{c['mutants']:>7}{kd:>8}{c.get('timeout', 0):>9}{c.get('error', 0):>7}{c.get('survived', 0):>9}"
                         f"{c.get('pinned', 0):>8}{lf:>6}")
    tot = {k: sum(c.get(k, 0) for c in mods.values()) for k in ("mutants", "timeout", "error", "survived", "pinned")}
    mod_lines.append(f"{'all':<24}{tot['mutants']:>7}{killed:>8}{tot['timeout']:>9}{tot['error']:>7}{tot['survived']:>9}{tot['pinned']:>8}{left:>6}")
    lists = []
    for kind in _KIND_ORDER:
        rows = [x for x in data["left"] if x["kind"] == kind]
        if not rows:
            continue
        lines = [f"{x['module']}:{x['line']}:{x['col']} {x['operator']} {x['variant']}   {_squeeze(x['original'], 70)}  ->  {_squeeze(x['mutated'], 70)}"
                 for x in rows]
        lists.append(f"**{_KIND_TEXT[kind]}** ({len(rows)} changes.)\n\n" + _fenced("\n".join(lines)))
    sev = data["pinned_by_severity"]
    gap_sev = data["gap_by_severity"]
    rec = data["record_flags"]
    extra = {
        "run_modules": a("modules", len(mods), "modules of the package with at least one change"),
        "run_generated": a("generated", data["generated"], "changes the tool generated"),
        "run_recorded": a("recorded", data["recorded"], "changes recorded"),
        "run_dropped": a("dropped", data["dropped_by_line_cap"], "changes left out by the limit on one line"),
        "run_headline": headline,
        "run_pin_task": tlink(ctx, pin_task),
        "run_suite_killed": a("suite_killed", data["suite_killed"], "changes killed by a whole-suite run on a line that no selected test reaches"),
        "run_survivors": a("survivors", data["survivors"], "changes that no selected test refused, each then run against the whole suite"),
        "run_equivalent_text": a("equivalent_text", data["equivalent"], "survivors judged equivalent"),
        "run_unreachable_text": a("unreachable_text", data["unreachable"], "survivors judged unreachable"),
        "run_unpinned_text": a("unpinned_text_text", data["unpinned_text"], "survivors judged unpinned text"),
        "run_gaps": a("gaps", gaps, "survivors judged a gap"),
        "run_gap_result": a("gap_result", gap_sev["result"], "gaps of severity result"),
        "run_gap_format": a("gap_format", gap_sev["format"], "gaps of severity format"),
        "run_gap_minor": a("gap_minor", gap_sev["minor"], "gaps of severity minor"),
        "run_pinned_text": a("pinned_text", data["pinned"], "gaps pinned by a test"),
        "run_pin_files": a("pin_files", len(pins), "test files tests/test_pins_*.py of the built tree"),
        "run_pin_tests": a("pin_tests", sum(pins.values()), "tests collected in those files"),
        "run_pinned_result": a("pinned_result", sev["result"], "pinned gaps of severity result"),
        "run_pinned_format": a("pinned_format", sev["format"], "pinned gaps of severity format"),
        "run_pinned_minor": a("pinned_minor", sev["minor"], "pinned gaps of severity minor"),
        "run_gaps_left": a("gaps_left_text", data["evidence_record"] + data["evidence_other"], "gaps with no test"),
        "run_record_gap": a("record_gap", data["evidence_record"], "gaps left without a test on the line of a record flag"),
        "run_evidence_other": a("evidence_other", data["evidence_other"], "other gaps left without a test"),
        "run_record_all": a("record_all", rec["all"], "survivors on the line of a record class with frozen, kw_only or slots"),
        "run_record_equivalent": a("record_equivalent", rec["equivalent"], "of those, judged equivalent"),
        "run_record_unreachable": a("record_unreachable", rec["unreachable"], "of those, judged unreachable"),
        "run_share_strict_before": a("share_strict_before", round(strict_before, 1), "killed / recorded, in percent", 1),
        "run_share_strict_after": a("share_strict_after", round(strict_after, 1), "(killed + pinned) / recorded, in percent", 1),
        "run_share_loose_after": a("share_loose_after", round(loose_after, 1), "(killed + pinned + time-out + error) / recorded, in percent", 1),
        "run_left": a("left", left, "survivors with no test after the pins"),
        "run_module_table": _fenced("\n".join(mod_lines)),
        "run_left_lists": "\n\n".join(lists),
    }
    return render(ctx, "close-mutation-run", extra)


# ------------------------------------------------------------------------------------------------ the questions

Q_KEYS = ("Key", "Status", "Summary", "Answer", "Why", "Example", "Options", "Recommended", "Basis", "Built",
          "Meanwhile", "Affects", "Source")
_REQUIRED = ("Key", "Status", "Summary", "Why", "Options", "Recommended", "Basis", "Meanwhile", "Affects", "Source")
_KEYLINE = re.compile(r"^(" + "|".join(Q_KEYS) + r"):[ \t]?(.*)$")


def _sub(text: str, values: dict[str, str]) -> str:
    """Replace the marks of a short text (a heading) by their values; a mark without a value is an error."""
    return common._MARK.sub(lambda m: values[m.group(1)], text)


def parse_question_blocks(text: str) -> list[dict[str, str]]:
    """The question blocks of close-questions.md as dicts of key -> text (heading too); the order of the file."""
    head, *blocks = re.split(r"(?m)^### Q\. ", text)
    if head.strip():
        raise ValueError("close-questions.md: text before the first question")
    out = []
    for block in blocks:
        heading, _, rest = block.partition("\n")
        parts: dict[str, list[str]] = {}
        key = None
        for line in rest.split("\n"):
            m = _KEYLINE.match(line)
            if m:
                key = m.group(1)
                if key in parts:
                    raise ValueError(f"close-questions.md: key {key} twice in the question {heading!r}")
                parts[key] = [m.group(2)]
            elif key is not None:
                parts[key].append(line)
            elif line.strip():
                raise ValueError(f"close-questions.md: text before the first key in the question {heading!r}")
        q = {k: "\n".join(v).strip() for k, v in parts.items()}
        missing = [k for k in _REQUIRED if k not in q]
        if missing:
            raise ValueError(f"close-questions.md: the question {heading!r} lacks {missing}")
        q["heading"] = heading.strip()
        out.append(q)
    keys = [q["Key"] for q in out]
    if len(set(keys)) != len(keys) or not all(re.fullmatch(r"[a-z][a-z_]*", k) for k in keys):
        raise ValueError(f"close-questions.md: Key must be unique lower_snake words, got {keys}")
    return out


def _marks_of(text: str) -> set[str]:
    return set(common._MARK.findall(text))


def question_links(ctx: common.Ctx) -> dict[str, tuple[str, str]]:
    """key -> (id, heading) of every question, in the order of the template (headings are filled with their numbers)."""
    cache = ctx.__dict__.setdefault("_close_qlinks", {})
    if not cache:
        raw = ctx.template(QUESTIONS_TEMPLATE)
        for i, q in enumerate(parse_question_blocks(raw), 1):
            vals = {m: v for m, v in values_for(ctx, q["heading"]).items()}
            cache[q["Key"]] = (f"Q{i}", f"Q{i}. {_sub(q['heading'], vals)}")
    return cache


def question_mark(ctx: common.Ctx, mark: str) -> str:
    """{{q_<key>}}: a link to the question; {{id_<key>}}: its id."""
    links = question_links(ctx)
    kind, _, key = mark.partition("_")
    if key not in links:
        raise KeyError(f"mark {{{{{mark}}}}}: no question with the Key {key!r}")
    qid, heading = links[key]
    return common.anchor_link(qid, heading) if kind == "q" else qid


def _options(text: str, qid: str) -> list[dict[str, str]]:
    out = []
    for line in text.split("\n"):
        if not line.strip():
            continue
        m = re.match(r"^- (.+?) :: (.+)$", line)
        if not m:
            raise ValueError(f"{qid}: an option line is '- <label> :: <effect>', got {line!r}")
        out.append({"label": m.group(1).strip(), "effect": m.group(2).strip()})
    return out


def questions(ctx: common.Ctx) -> list[dict]:
    """Every question of the plan, filled: the items of owner_questions.json plus the fields only the Markdown needs."""
    cache = ctx.__dict__.get("_close_questions")
    if cache is not None:
        return cache
    raw = ctx.template(QUESTIONS_TEMPLATE)
    filled = ctx.fill(QUESTIONS_TEMPLATE, values_for(ctx, raw))
    ids = {key: qid for key, (qid, _) in question_links(ctx).items()}
    items = []
    for q in parse_question_blocks(filled):
        qid = ids[q["Key"]]
        heading = question_links(ctx)[q["Key"]][1]
        if f"Q{len(items) + 1}" != qid:
            raise ValueError(f"{qid}: out of order")
        status = q["Status"]
        if status not in ("open", "default", *common.NO_OPTIONS):
            raise ValueError(f"{qid}: Status is open, default, answered, closed or withdrawn")
        options = _options(q["Options"], qid)
        labels = [o["label"] for o in options]
        if status in common.NO_OPTIONS:
            if options or q["Recommended"]:
                raise ValueError(f"{qid}: a question with status {status} lists no options and no recommendation")
            recommended, reason, built = "", "", ""
            if q.get("Built"):
                raise ValueError(f"{qid}: a question with status {status} has no Built")
        else:
            rec_label, sep, reason = q["Recommended"].partition(" :: ")
            if not sep or rec_label.strip() not in labels:
                raise ValueError(f"{qid}: Recommended must be '<label of an option> :: <reason>', got {q['Recommended']!r}")
            recommended, reason = rec_label.strip(), reason.strip()
            if len(options) < 2:
                raise ValueError(f"{qid}: at least two options")
            built = recommended if q.get("Built") == "recommended" else q.get("Built", "")
            if built not in labels:
                raise ValueError(f"{qid}: Built is 'recommended' or the label of an option, got {q.get('Built')!r}")
            marked = [lab for lab in labels if lab.endswith("(as built)")]
            if marked and marked != [built]:
                raise ValueError(f"{qid}: the option marked (as built) is {marked}, Built says {built!r}")
        if (status == "open") == bool(q.get("Answer")):
            raise ValueError(f"{qid}: Answer is empty exactly when the question is open")
        if q["Basis"] not in ("recorded", "planner"):
            raise ValueError(f"{qid}: Basis is recorded or planner")
        affects = [a.strip() for a in q["Affects"].split(",") if a.strip()]
        items.append({
            "id": qid, "heading": heading, "summary": q["Summary"], "status": status,
            "answer": q.get("Answer") or None, "recommended": recommended, "built": built, "options": options,
            "affects": affects, "source": q["Source"],
            "_why": q["Why"], "_example": q.get("Example", ""), "_reason": reason, "_basis": q["Basis"],
            "_meanwhile": q["Meanwhile"],
        })
    ctx.__dict__["_close_questions"] = items
    return items


def question_items(ctx: common.Ctx) -> list[dict]:
    """The items as owner_questions.json holds them (no private fields)."""
    return [{k: v for k, v in q.items() if not k.startswith("_")} for q in questions(ctx)]


def refresh_owner_questions(ctx: common.Ctx | None = None) -> bool:
    """Write data/owner_questions.json when it differs from the template's questions. True when it was written."""
    ctx = ctx or common.make_ctx()
    items = question_items(ctx)
    common.validate_owner_questions(items, [t.id for t in ctx.tasks])
    new = json.dumps(items, indent=2, ensure_ascii=False) + "\n"
    old = common.OWNER_QUESTIONS.read_text(encoding="utf-8") if common.OWNER_QUESTIONS.exists() else None
    if old == new:
        return False
    common.save_owner_questions(items)
    return True


def _task_links(ctx: common.Ctx, ids: list[str]) -> str:
    return ", ".join(tlink(ctx, t) for t in ids) if ids else "none"


def render_question(ctx: common.Ctx, q: dict) -> str:
    out = [f"### {q['heading']}", ""]
    status = {"open": "open: the owner decides", "default": "a default that the plan took; the owner may veto it",
              "answered": "answered by the owner", "closed": "closed: a count settles it and nothing is asked",
              "withdrawn": "withdrawn: its premise was false and nothing is asked"}[q["status"]]
    out.append(f"**Status:** {status}. **Tasks affected:** {_task_links(ctx, q['affects'])}.")
    out.append("")
    if q["answer"]:
        label = {"answered": "The answer.", "closed": "How it is closed.", "withdrawn": "Why it is withdrawn.",
                 "default": "What the plan took."}[q["status"]]
        out += [f"**{label}** " + md_safe(q["answer"]), ""]
    out += [md_safe(q["_why"]), ""]
    if q["_example"]:
        out += ["**Example.** " + md_safe(q["_example"]), ""]
    if q["options"]:
        out += ["**Options.**", ""]
        out += [f"{i}. **{md_safe(o['label'])}.** {md_safe(o['effect'])}" for i, o in enumerate(q["options"], 1)]
        out.append("")
        who = "the planner's recommendation; no record gave one" if q["_basis"] == "planner" else "as the planning record recommends"
        out += [f"**Recommended: {md_safe(q['recommended'])}** ({who}). {md_safe(q['_reason'])}", ""]
    if q["status"] in common.NO_OPTIONS:
        lead = "What the plan builds."
    elif q["built"] == q["recommended"]:
        lead = "Until it is decided the plan builds the recommended option."
    else:
        lead = f"Until it is decided the plan builds an option other than the recommended one: {md_safe(q['built'])}."
    out += [f"**{lead}** {md_safe(q['_meanwhile'])}"]
    return "\n".join(out)


def part_owner_questions(ctx: common.Ctx) -> str:
    if refresh_owner_questions(ctx):
        raise ValueError("data/owner_questions.json was out of date and has been rewritten; "
                         "run `python3 assembly/parts_close.py` and then build again, so that the front parts read it")
    qs = questions(ctx)
    n = {k: sum(q["status"] == k for q in qs) for k in ("open", "default", "answered", "closed", "withdrawn")}
    cnt = {k: N(ctx, f"questions_{k}", v, f"entries of owner_questions.json with status {k}") for k, v in n.items()}
    total = N(ctx, "questions_total", len(qs) - n["withdrawn"], "entries of assembly/data/owner_questions.json that are not withdrawn")
    rows = []
    for q in qs:
        if q["status"] == "answered":
            continue
        if q["status"] in common.NO_OPTIONS:  # closed, withdrawn: nothing is recommended or built beyond what the question states
            rows.append([common.anchor_link(q["id"], q["heading"]), q["status"], md_safe(q["summary"], table=True), "none", "as stated"])
            continue
        rows.append([common.anchor_link(q["id"], q["heading"]), q["status"], md_safe(q["summary"], table=True),
                     md_safe(q["recommended"], table=True),
                     "the same" if q["built"] == q["recommended"] else md_safe(q["built"], table=True)])
    differ = [q for q in qs if q["status"] not in common.NO_OPTIONS and q["built"] != q["recommended"]]
    n_differ = N(ctx, "questions_differ", len(differ), "questions of owner_questions.json whose built option is not the recommended one")
    def listed(status: str) -> str:
        return ", ".join(common.anchor_link(q["id"], q["heading"]) for q in qs if q["status"] == status) or "none"

    answered = listed("answered")
    extra = {
        "questions_total": total, "questions_open": cnt["open"], "questions_default": cnt["default"],
        "questions_answered": cnt["answered"], "questions_closed": cnt["closed"], "closed_list": listed("closed"),
        "withdrawn_list": listed("withdrawn"),
        "questions_differ": n_differ,
        "differ_list": ", ".join(common.anchor_link(q["id"], q["heading"]) for q in differ),
        "question_table": table(["Question", "Status", "In short", "Recommended", "The plan builds"], rows),
        "answered_list": answered,
        "question_blocks": "\n\n".join(render_question(ctx, q) for q in qs),
    }
    return link_tasks(ctx, render(ctx, "close-owner-questions", extra))


# ------------------------------------------------------------------------------------------------ 60-evidence


def _gate_text(ctx: common.Ctx) -> str:
    g = gate_facts(ctx)
    passed = ctx.n("gate_passed")
    seconds = N(ctx, "gate_seconds", g["seconds"], "pytest line of the newest gate output", digits=2)
    imports = N(ctx, "gate_imports", g["imports"], "check_imports line of the newest gate output")
    imp_problems = N(ctx, "gate_import_problems", g["imports_problems"], "check_imports line of the newest gate output")
    headers = N(ctx, "gate_header_files", g["headers"], "check_headers lines of the newest gate output")
    head_problems = N(ctx, "gate_header_problems", g["headers_problems"], "check_headers lines of the newest gate output")
    copies = N(ctx, "gate_copy_markers", g["copies"], "the copy-marker line of the newest gate output")
    collected = ctx.n("tests_collected")
    names = _imported_names(ctx)
    same = (f"A collection of the tree as it stands gives the same {collected} tests." if g["passed"] == collected.value
            else f"A collection of the tree as it stands gives {collected} tests, which is not the count of the gate: the "
                 "gate ran on an earlier state of the tree.")
    ruff = "`ruff check` reported nothing" if g["ruff"] else "`ruff check` reported problems"
    return (
        f"The newest run of the plan's gate, on the tree after the last built task, passed. It ran {passed} tests in "
        f"{seconds} seconds and {ruff}. The plan's import tool found {imp_problems} problems in {imports} imports from "
        f"slice 1 (the plan may import {names} names), its header tool found {head_problems} problems in {headers} files "
        f"derived from slice 1's plan tree, and {copies} copy markers stand in the sections. {same}\n\n"
        "Two limits of this evidence. The header tool, `check_headers.py`, belongs to the plan and is not delivered with the repository (the "
        "tree it compares with is not a folder of the repository: only the plan that quotes its files is, on the branch `main-88v6ax`, not on main); the import tool is delivered as a test: `tests/test_independence.py` refuses "
        "any name of slice 1 beyond the nine, in `src` and `tests`, as an import statement. And the gate runs `ruff check` only: "
        "`ruff format --check` is not part of it, and two test files, "
        "`tests/test_parameters.py` and `tests/test_reasons_step5.py`, were found not to be format-clean."
    )



def _review_text(ctx: common.Ctx, reviews: list[dict]) -> tuple[str, str]:
    rows = []
    for r in reviews:
        key = f"review_{r['first'].lower()}_{r['last'].lower()}"
        rows.append([f"{tlink(ctx, r['first'])} to {tlink(ctx, r['last'])}",
                     str(N(ctx, key + "_lenses", r["lenses"], f"lenses of the review of {r['first']} to {r['last']} in the build notes")),
                     str(N(ctx, key + "_findings", r["findings"], "findings of that review in the build notes")),
                     str(N(ctx, key + "_confirmed", r["confirmed"], "confirmed findings of that review in the build notes")),
                     str(N(ctx, key + "_refuted", r["refuted"], "refuted findings of that review in the build notes")),
                     str(N(ctx, key + "_fixed", r["fixed"], "fixed findings of that review in the build notes")) if r["fixed"] is not None else "not recorded",
                     str(N(ctx, key + "_cut", r["cut"], "items cut by the fix run of that review in the build notes")) if r["cut"] is not None else "not recorded",
                     str(N(ctx, key + "_left", r["left"], "findings left on purpose in the build notes")) if r["left"] is not None else "not recorded"])
    tab = table(["Tasks reviewed", "Lenses", "Findings", "Confirmed", "Refuted", "Fixed", "Cut", "Left on purpose"], rows)
    tot = {k: sum(r[k] for r in reviews) for k in ("findings", "confirmed", "refuted", "unclear", "plan_notes")}
    done = _built_ids()
    covered = {t for r in reviews for t in done[done.index(r["first"]): done.index(r["last"]) + 1]}
    outside = [t for t in done if t not in covered]
    if outside != done[: len(outside)]:
        raise ValueError(f"the tasks outside the reviews are not a first range: {outside}")
    extra = ""
    if tot["unclear"]:
        extra += f", {N(ctx, 'reviews_unclear', tot['unclear'], 'findings left unclear in the build notes')} left unclear"
    if tot["plan_notes"]:
        extra += f" and {N(ctx, 'reviews_plan_notes', tot['plan_notes'], 'findings that were notes on the plan in the build notes')} were notes on the plan itself"
    odd = [r for r in reviews if r["handled"] is not None and r["handled"] != r["confirmed"]]
    for r in odd:
        if r["handled"] < r["confirmed"] or r["mostly_refuted"] < r["handled"] - r["confirmed"]:
            raise ValueError(f"the review of {r['first']} to {r['last']} handled {r['handled']} items for {r['confirmed']} confirmed "
                             "findings and its notes do not say why (a finding 'mostly refuted' that the fix run cut)")
    handled = "".join(
        f" In the review of {tlink(ctx, r['first'])} to {tlink(ctx, r['last'])} the fixed, cut and left items add up to "
        f"{N(ctx, f'review_{r['first'].lower()}_handled', r['handled'], 'fixed, cut and left items of that review in the build notes')}, "
        f"more than its {r['confirmed']} confirmed findings: the notes say that a cut item was a finding that the skeptic had mostly refuted."
        for r in odd)
    early = early_review()
    done_ids = _built_ids()
    early_n = {k: N(ctx, f"early_review_{k}", early[k], f"early review of two tasks in the build notes: {k}")
               for k in ("lenses", "findings", "confirmed", "refuted", "nits")}
    early_text = (
        f" Two of those tasks, {tlink(ctx, early['first'])} and {tlink(ctx, early['last'])}, had an earlier review of their own: "
        f"{early_n['lenses']} lenses, {early_n['findings']} findings, of which {early_n['confirmed']} were confirmed, "
        f"{early_n['refuted']} refuted and {early_n['nits']} were nits. The notes place it in the first build, on the earlier base, and "
        "say nothing of a second reading after the tasks were moved onto slice 1 as it stands on main"
        + ("" if early["record_exists"] else "; the file that the notes name for its dispositions was not found when this plan was assembled")
        + ".")
    text = (
        f"The {N(ctx, 'reviews_made', len(reviews), 'reviews in the build notes')} reviews made "
        f"{N(ctx, 'reviews_findings', tot['findings'], 'sum of the findings of the reviews')} findings; "
        f"{N(ctx, 'reviews_confirmed', tot['confirmed'], 'sum of the confirmed findings')} were confirmed and "
        f"{N(ctx, 'reviews_refuted', tot['refuted'], 'sum of the refuted findings')} refuted{extra}.{handled} The tasks "
        f"{tlink(ctx, outside[0])} to {tlink(ctx, outside[-1])} ({N(ctx, 'tasks_unreviewed', len(outside), 'built tasks outside the ranges of the reviews')} tasks) "
        f"were not read in this way.{early_text} The notes record no second review of a range after its fixes: what showed the "
        "fixes right were the suite and the replays. The counts show that the ranges were read critically; they do not "
        "show that no fault remains, because a lens finds what it looks for and the skeptics are agents of the same kind as "
        "the reviewers."
    )
    return tab, text


def _replay_text(ctx: common.Ctx) -> str:
    whole = ctx.replay
    parts = []
    if whole:
        parts.append(
            f"On {whole['date']} the whole plan was replayed: {N(ctx, 'replay_tasks', whole['tasks'], 'tasks of data/replay.json')} tasks, "
            f"{N(ctx, 'replay_blocks', whole['blocks'], 'blocks of data/replay.json')} blocks, "
            f"{N(ctx, 'replay_files', whole['files'], 'files of data/replay.json')} files written, "
            f"{N(ctx, 'replay_patches', whole['patches'], 'patches of data/replay.json')} patches applied and "
            f"{N(ctx, 'replay_commands', whole['commands'], 'commands of data/replay.json')} commands run. It found "
            f"{N(ctx, 'replay_fatal', whole['fatal'], 'fatal problems of data/replay.json')} fatal problems and "
            f"{N(ctx, 'replay_soft', whole['soft_differences'], 'output differences of data/replay.json')} output differences, and the whole suite "
            f"ended with {N(ctx, 'replay_suite', whole['suite_passed'], 'suite result of data/replay.json')} tests passed. The manual task "
            f"{tlink(ctx, _manual_id(ctx))} is not replayed: it needs the owner's key.")
        parts.append(f"This is {N(ctx, 'replays_whole', 1, 'whole-plan replays recorded in data/replay.json')} whole-plan replay, on the one machine where the plan was prepared.")
    else:
        N(ctx, "replays_whole", 0, "whole-plan replays recorded: data/replay.json does not exist")
        parts.append("No whole-plan replay is recorded for this text. The plan was replayed in parts, and the manual task is not "
                     "replayed at all, because it needs the owner's key.")
    part = partial_replay()
    if part:
        same = part["digest"] == _sections_digest()[1]
        tasks = part["tasks"]
        parts.append(
            f"The newest finished replay of a part of the plan typed {tlink(ctx, tasks[0])} to {tlink(ctx, tasks[-1])} "
            f"({N(ctx, 'partial_blocks', part['blocks'], 'blocks parsed by the newest finished partial replay')} blocks) "
            f"on the one machine where the plan was prepared: {N(ctx, 'partial_files', part['files'], 'files written by that replay')} files written, "
            f"{N(ctx, 'partial_patches', part['patches'], 'patches applied by that replay')} patches, "
            f"{N(ctx, 'partial_commands', part['commands'], 'commands run by that replay')} commands, "
            f"{N(ctx, 'partial_differences', part['differences'], 'output differences reported by that replay')} output differences and "
            f"{N(ctx, 'partial_fatal', part['fatal'], 'fatal problems reported by that replay')} fatal problems, and "
            f"{N(ctx, 'partial_suite', part['suite'], 'tests passed at the end of that replay')} tests passed at the end. "
            + ("Its digest of the blocks is the digest of the text of these tasks as it stands, so it covers this text."
               if same else
               "The text of these tasks has changed since (the digest of its blocks differs), so that replay does not cover "
               "this text as it stands."))
        parts.append("The tool reports an output difference without stopping; each difference that the replays found was "
                     "corrected in the section where it arose, and a corrected section is proved only by the next replay.")
    return "\n\n".join(parts)


def _manual_id(ctx: common.Ctx) -> str:
    return next(t.id for t in ctx.tasks if t.manual)


def part_evidence(ctx: common.Ctx) -> str:
    built = ctx.built_tasks
    red = [t.id for t in built if not ctx.results[t.id].red_confirmed]
    if red != ["T00"]:
        raise ValueError(f"the tasks without a confirmed red run are {red}; the text of part 60 says that only T00 has none, by design")
    final = ctx.n("examples_final").value
    last_example = next(t.id for t in built if ctx.results[t.id].examples == final)
    reviews = review_sections()
    tab, rtext = _review_text(ctx, reviews)
    extra = {
        "gate_text": _gate_text(ctx),
        "manual_task": tlink(ctx, _manual_id(ctx)),
        "red_tasks": N(ctx, "red_tasks", sum(1 for t in built if ctx.results[t.id].red_confirmed), "result records with red_confirmed true"),
        "green_tasks": N(ctx, "green_tasks", sum(1 for t in built if ctx.results[t.id].green), "result records with green true"),
        "red_exception": ("The exception is " + tlink(ctx, red[0]) + ", which has no red run by design: its only step is the environment, "
                          "and its mutation check below shows that its tests can fail."),
        "ruff_tasks": N(ctx, "ruff_tasks", sum(1 for t in built if ctx.results[t.id].ruff_clean), "result records with ruff_clean true"),
        "quote_tasks": N(ctx, "quote_tasks", sum(1 for t in built if ctx.results[t.id].quote_check_clean), "result records with quote_check_clean true"),
        "last_example_task": tlink(ctx, last_example),
        "review_table": tab, "review_text": rtext, "replay_text": _replay_text(ctx),
    }
    return link_tasks(ctx, render(ctx, "close-evidence", extra))



# ------------------------------------------------------------------------------------------------ 62-review

_SEVERITIES = ("blocker", "major", "minor", "nit")
_DISPOSITIONS = {"fixed": "fixed", "left_on_purpose": "left on purpose", "refuted": "refuted", "owner_question": "for the owner"}


def read_review(ctx: common.Ctx) -> dict:
    """data/review.json, checked against data/review.schema.txt; every break names its field."""
    data = common.read_json(common.REVIEW_JSON)
    here = "data/review.json"

    def need(cond: bool, what: str) -> None:
        if not cond:
            raise ValueError(f"{here}: {what} (see data/review.schema.txt)")

    need(isinstance(data, dict), "the file is not an object")
    need(isinstance(data.get("date"), str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", data["date"]), "date must be YYYY-MM-DD")
    need(isinstance(data.get("summary"), str) and data["summary"].strip(), "summary is missing")
    lenses = data.get("lenses")
    need(isinstance(lenses, list) and lenses and all(isinstance(x, dict) and set(x) == {"name", "checked", "not_checked"}
                                                     and all(isinstance(v, str) and v.strip() for v in x.values()) for x in lenses),
         "lenses must be a list of {name, checked, not_checked}, at least one")
    findings = data.get("findings")
    need(isinstance(findings, list), "findings must be a list")
    ids = [f.get("id") for f in findings if isinstance(f, dict)]
    need(len(ids) == len(findings) and len(set(ids)) == len(ids) and all(isinstance(i, str) and i for i in ids), "finding ids must be unique strings")
    task_ids = {t.id for t in ctx.tasks}
    questions = {q["id"] for q in ctx.owner_questions()}
    for f in findings:
        need({"id", "severity", "area", "claim", "disposition", "note", "tasks"} <= set(f) <= {"id", "severity", "area", "claim", "disposition", "note", "tasks", "question"},
             f"finding {f['id']} has other keys than the schema's")
        need(f["severity"] in _SEVERITIES, f"finding {f['id']}: severity must be one of {_SEVERITIES}")
        need(f["disposition"] in _DISPOSITIONS, f"finding {f['id']}: disposition must be one of {tuple(_DISPOSITIONS)}")
        need(all(isinstance(f[k], str) and f[k].strip() for k in ("area", "claim", "note")), f"finding {f['id']}: area, claim and note are text")
        need(isinstance(f["tasks"], list) and set(f["tasks"]) <= task_ids, f"finding {f['id']}: tasks must be ids of the plan")
        need(("question" in f) == (f["disposition"] == "owner_question"), f"finding {f['id']}: question goes with the disposition owner_question, and only with it")
        need(f.get("question", "Q?") in questions | {"Q?"}, f"finding {f['id']}: {f.get('question')} is not a question of owner_questions.json")
    texts = [data["summary"]] + [v for x in lenses for v in x.values()] + [f[k] for f in findings for k in ("area", "claim", "note")]
    typed = [(d, t[:40]) for t in texts for _, d in common.typed_numbers(t)]
    need(not typed, f"a number is typed in a text: {typed[:4]} (counts are made by the generator; a value of the plan goes in backticks)")
    return data


def part_review(ctx: common.Ctx) -> str:
    data = read_review(ctx)
    findings = data["findings"]
    qlinks = {q["id"]: common.anchor_link(q["id"], q["heading"]) for q in ctx.owner_questions()}
    rank = {s: i for i, s in enumerate(_SEVERITIES)}
    findings = sorted(findings, key=lambda f: (rank[f["severity"]], f["id"]))
    lens_rows = [[md_safe(x["name"], True), md_safe(x["checked"], True), md_safe(x["not_checked"], True)] for x in data["lenses"]]
    counts = {d: sum(1 for f in findings if f["disposition"] == d) for d in _DISPOSITIONS}
    sev_rows = []
    for sev in _SEVERITIES:
        row = [sev]
        for d in _DISPOSITIONS:
            row.append(str(N(ctx, f"critique_{sev}_{d}", sum(1 for f in findings if f["severity"] == sev and f["disposition"] == d),
                             f"findings of data/review.json with severity {sev} and disposition {d}")))
        sev_rows.append(row)
    items = []
    for f in findings:
        where = ", ".join(f["tasks"])
        tail = f" Tasks: {where}." if where else ""
        if f["disposition"] == "owner_question":
            tail += f" Question: {qlinks[f['question']]}."
        items.append(f"- **{md_safe(f['id'])}** ({f['severity']}, {md_safe(f['area'])}; {_DISPOSITIONS[f['disposition']]}): "
                     f"{md_safe(f['claim'].rstrip('.'))}. {md_safe(f['note'].rstrip('.'))}.{tail}")
    parts = [f"{N(ctx, 'critique_' + d, counts[d], f'findings of data/review.json with disposition {d}')} {_DISPOSITIONS[d]}" for d in _DISPOSITIONS]
    extra = {
        "review_date": data["date"],
        "lens_count": N(ctx, "critique_lenses", len(data["lenses"]), "lenses of data/review.json"),
        "review_summary": md_safe(data["summary"].strip()),
        "lens_table": table(["Lens", "What it checked", "What it did not check"], lens_rows),
        "finding_count": N(ctx, "critique_findings", len(findings), "findings of data/review.json"),
        "counts_text": ", ".join(parts[:-1]) + " and " + parts[-1],
        "severity_table": table(["Severity"] + [_DISPOSITIONS[d].capitalize() for d in _DISPOSITIONS], sev_rows),
        "finding_list": "\n".join(items),
    }
    return link_tasks(ctx, render(ctx, "close-review", extra))



# ------------------------------------------------------------------------------------------------ 70-decisions

_PKG = "analyst-iv-diagnose/"
_MOD = _PKG + "src/analyst_iv_diagnose/"


def made_by(ctx: common.Ctx, rel: str) -> str:
    """The id of the one task that creates the file `rel` (a path under analyst-iv-diagnose/)."""
    ids = [t.id for t in ctx.tasks if (_PKG + rel) in t.files_created]
    if len(ids) != 1:
        raise ValueError(f"{rel} is created by {ids}; the closing parts name the one task that creates it")
    return ids[0]


def _mod(ctx: common.Ctx, name: str) -> str:
    return made_by(ctx, "src/analyst_iv_diagnose/" + name)


# default number -> (regex of its title in the build contract, the reason, the files that build it, other tasks)
DEFAULT_ROWS: dict[int, tuple[str, str, tuple[str, ...], tuple[str, ...]]] = {
    1: (r"^The two `gate.state` texts", "The contract pins both texts, with the reference, in its own gate lines, and the reference names contract 9.1, its "
        "cause table, and the contract is to be deleted with the design. The plan follows the contract's lines; dropping the reference later is one edit in the code and one in each "
        "test that pins it. The owner may change this ({q_nine_one}).", (), ("T28", "T35")),
    2: (r"^The \d+ blocker texts", "The contract gives the code, the condition and the clearing input of each blocker and not the printed text; "
        "one table of texts keeps a change of wording to one edit.", ("gates.py", "tables.py"), ()),
    3: (r"^The layout of `diagnosis.md`", "The contract fixes the sections and what each holds but not the lines; the plan takes the design's order "
        "and pins each line on the case by one expected string.", ("report.py",), ()),
    4: (r"^The layout of `diagnosis.json`", "The contract fixes what the file holds but not its serialisation; the plan fixes one: exact fractions as "
        "`n/d` strings, no ASCII escapes, the raw answers kept verbatim and `null` for what is unknown.", ("report.py",), ()),
    5: (r"^The words of the gate", "The contract names the states and the seven lines of a gate line but not the order of the states or the words "
        "of every reason; the plan words them so that the contract's own gate lines are reproduced exactly where it prints them. The order is "
        "open to the owner ({q_gate_order}).",
        ("gates.py",), ("T28",)),
    6: (r"^The words of entries the contract leaves open", "The table of entry families names these entries and leaves their text open; each text "
        "is worded where the entry is built.", ("computed_table.py",), ()),
    7: (r"^The funnel family is withheld", "A failed check withholds every family that depends on it. A funnel headline is a family that the contract "
        "does not list, so it follows the others and cannot leak a figure that a failed check should hide.", ("quality.py",), ()),
    8: (r"^Ids, labels, order and limits", "The contract gives the grammar of ids and locations; the plan fixes what it leaves open: the remainder after the top "
        "segments is `(other)`, the crossed split is `(crossed)`, location values are written without ASCII escapes, and "
        "`diagnose.prepare` checks the limit of the ledger.", ("ledger.py", "locations.py"), ("T10",)),
    9: (r"^Refusal phrases and the header grammar", "The contract lists what a reader refuses, not the words of the message; the plan words each reason "
        "once, in the readers.", ("header.py", "readers/table.py"), ()),
    10: (r"^Stopped runs", "The contract gives the exit statuses and the flow of `prepare`; it does not say what the report of a stopped run holds "
         "or that the second `prepare` reads the files again, so the plan fixes both.", ("diagnose.py",), ()),
    11: (r"^Flags and stderr", "The contract names the flags; the plan fixes the pairs of flags that exclude or void one another, when `--header` is "
         "needed, and the forms of stderr and of `--help`.", ("cli.py",), ()),
    12: (r"^The texts of the seven checks", "The contract names the seven data checks and their states; the plan words the reason of each state once.",
         ("quality.py",), ()),
    13: (r"^The premise", "The contract describes the premise task; the plan fixes the order (every input is read before the model is called, so that "
        "a refused input never costs a call) and what happens to a quotation that is not found.", ("premise.py", "quotes.py"), ()),
    14: (r"^The `expect` object", "The contract lists the fields of `expect` and the values of its enum, and not which value each action takes; "
         "the plan fixes the rule (for example `relation` is `inside_range` for a rollback and a pause).", ("hypotheses.py",), ()),
    15: (r"^Where each rule is checked", "The contract lists the rules and the checks; the plan fixes the module of each rule and how a message "
         "starts, so that the Fail phrase of a row is the start of the message.", ("draft.py",), ()),
}


def defaults_table(ctx: common.Ctx) -> str:
    items = _defaults(ctx)
    if sorted(DEFAULT_ROWS) != [n for n, _, _ in items]:
        raise ValueError(f"the defaults of the build contract are numbered {[n for n, _, _ in items]}, "
                         f"the table of part 70 describes {sorted(DEFAULT_ROWS)}")
    rows = []
    for n, title, _ in items:
        pattern, reason, files, tasks = DEFAULT_ROWS[n]
        if not re.search(pattern, title):
            raise ValueError(f"default {n} is now titled {title!r}; part 70 describes {pattern!r}")
        where = [tlink(ctx, _mod(ctx, f)) for f in files] + [tlink(ctx, t) for t in tasks]
        reason = reason.format(q_nine_one=question_mark(ctx, "q_nine_one"), q_gate_order=question_mark(ctx, "q_gate_order"))
        rows.append([md_safe(title, table=True), md_safe(reason, table=True), ", ".join(dict.fromkeys(where))])
    return table(["Default", "Why the plan takes it", "Built by"], rows)


def part_decisions(ctx: common.Ctx) -> str:
    extra = {
        "t_harness": tlink(ctx, made_by(ctx, "tests/rules_harness.py")),
        "t_completeness": tlink(ctx, made_by(ctx, "tests/test_completeness.py")),
        "t_eachform": tlink(ctx, made_by(ctx, "tests/test_each_form.py")),
        "t_verify": tlink(ctx, _mod(ctx, "verify.py")),
        "t_case": tlink(ctx, made_by(ctx, "tests/test_case_files.py")),
        "t_seeds": tlink(ctx, made_by(ctx, "tests/test_gate_seeds.py")),
        "t_intervals": tlink(ctx, _mod(ctx, "cohorts.py")),
        "t_ratio": tlink(ctx, made_by(ctx, "tests/test_decompose_ratio.py")),
        "t_retention_split": tlink(ctx, "T34"),
        "t_readme": tlink(ctx, made_by(ctx, "README.md")),
        "manual_task": tlink(ctx, _manual_id(ctx)),
        "defaults_table": defaults_table(ctx),
    }
    return link_tasks(ctx, render(ctx, "close-decisions", extra))



# ------------------------------------------------------------------------------------------------ 72-refinements


def _plain(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace("**", "").replace("<br>", " "))


def _headed(path: Path, pattern: str) -> list[tuple[int, str]]:
    """(line index, section number) of every heading of a committed document that has a number."""
    return [(i, m.group(2)) for i, ln in enumerate(path.read_text(encoding="utf-8").split("\n"))
            if (m := re.match(pattern, ln))]


_CONTRACT_HEAD = r"^(#{2,3}) (\d+(?:\.\d+)?)[. ]"
_DESIGN_HEAD = r"^(##) (\d+)[. ]"


def quote(which: str, needle: str) -> str:
    """A committed sentence as '<document> <section>: “<text>”', or an error when the text is no longer there."""
    path, pattern, name = ((common.CONTRACT_COMMITTED, _CONTRACT_HEAD, "contract") if which == "contract"
                           else (common.DESIGN, _DESIGN_HEAD, "design"))
    lines = path.read_text(encoding="utf-8").split("\n")
    for n, ln in enumerate(lines):
        if needle in _plain(ln):
            section = [num for i, num in _headed(path, pattern) if i <= n][-1]
            return f"{name} {section}: “{needle}”"
    raise ValueError(f"the committed {name} no longer holds the text {needle!r}")


def _built(ctx: common.Ctx, ids: list[str]) -> str:
    return ", ".join(tlink(ctx, t) for t in dict.fromkeys(ids))


def lint_found(ctx: common.Ctx) -> common.Num:
    text = (common.SECTIONS / "T01.md").read_text(encoding="utf-8")
    m = re.search(r"\((\d+) findings as committed, all fixed here", text)
    if not m:
        raise ValueError("T01 no longer says how many lint findings the case scripts have as committed")
    return N(ctx, "case_lint_findings", int(m.group(1)), "the sentence of T01 that counts the lint findings of the case scripts")


def refinements(ctx: common.Ctx) -> list[str]:
    q = lambda key: question_mark(ctx, "q_" + key)  # noqa: E731
    step4 = re.search(r"(\d+) of the (\d+) sentences and (\d+) of the (\d+) battery rows",
                      _plain(common.DESIGN.read_text(encoding="utf-8")))
    if not step4:
        raise ValueError("the committed design no longer counts the sentences that pass at step 4")
    design_step4 = N(ctx, "design_step4_sentences", int(step4.group(1)), "the committed design, section 12, step 4")
    if design_step4.value - 2 != ctx.n("cut_examples").value:
        raise ValueError(f"the design counts {design_step4.value} sentences at step 4 and the entry below names two that pass later: "
                         f"the cut line should hold {design_step4.value - 2}, the record of the cut task says {ctx.n('cut_examples').value}")
    mod = lambda f: _mod(ctx, f)  # noqa: E731
    R = [
        ("The sentences that pass at each step",
         [quote("design", f"{step4.group(1)} of the {step4.group(2)} sentences and {step4.group(3)} of the {step4.group(4)} battery rows, those whose entries exist at step 4")],
         f"At the cut line the test passes {ctx.n('cut_examples')} example sentences, not the design's {design_step4}. Some sentences pass later "
         "than the design's split puts them: the counted sentence of D2 (`3 checks could not be run: ...`) holds only when the players tie-out "
         "is checkable, so it passes at step 6, and the last Fail of the `D16, free text` row (`Pull iOS 3.4.` for the event `ev5`) needs the "
         "change log and the gate, which come at step 5. The tasks after the cut line add the other sentences.",
         [ctx.n("cut_task"), "T29", "T32"], None),
        ("The number of tasks", [quote("design", "Task sections: 30 to 34")],
         f"{ctx.n('tasks_total')} tasks, {ctx.n('tasks_built')} built and the manual live run, in {ctx.n('steps_total')} steps. Splitting by module keeps "
         "each task near the size of a review, and the first and fourth steps hold the most tasks. The design's figure is an estimate, not a promise.",
         ["T00", _manual_id(ctx)], None),
        ("The sizes", [quote("design", "about 8,250 of 10,770 lines (77%)")],
         f"The plan's own estimates, made from the module table of the real code, are {ctx.n('est_source_lines_total')} source lines in all and "
         f"{ctx.n('est_source_lines_before_cut')} before the cut line. The built tree has {ctx.n('source_lines')} lines in {ctx.n('source_files')} "
         "modules, so both estimates ran low. Every size in the plan is an estimate, and no task depends on one.",
         ["T00"], None),
        ("The modules", [quote("design", "Markdown and JSON, the tables printed by code, the final-text check")],
         "The tables printed by code are in `tables.py` and `report.py` holds the Markdown and the JSON. `parameters.py` and `tables.py` appear in no "
         "row of the design's table of modules and the package needs both. `inputs.py` returns tables and parsed facts only and `diagnose.py` does "
         "the typed reading, so the door needs neither `header.py` nor `figures.py`.",
         [mod("parameters.py"), mod("tables.py"), mod("report.py"), mod("inputs.py"), mod("diagnose.py")], None),
        ("Where rule D17 is checked", [quote("design", "gates (`verify_gates`) | D7, D8, D17, D18")],
         "D17 is a rule about the rendered text (a text that holds every printed blocker line), not about one sentence. It is built in "
         "`report.missing_blockers`, slice 1's final-text check, and tested with the report; `verify_gates` holds D7, D8 and D18.",
         [mod("report.py"), mod("verify_gates.py")], None),
        ("One test for every row", [quote("design", "One parametrized test per row of contract 8 with its passing and failing sentence")],
         "One parametrized test runs all the rows, which are kept in JSON files, one for each theme. It asserts the problem code and the whole Fail "
         "phrase (the code, a space and the start of the message equal the row's phrase), because a wrapper for each check would repeat one code path.",
         [made_by(ctx, "tests/rules_harness.py")], None),
        ("The range table before the change log", [quote("design", "`looks` m 4, k 2")],
         "Until the change log is read (step 5) the command has no series for the scopes of events, so it prints the `looks` of the total series "
         "only. A test that hands a scope list to `rank` reaches the design's m and k and the onset of iOS; with the log, step 5 prints them.",
         [made_by(ctx, "tests/test_rank.py"), "T27"], None),
        ("The gate line of ev5", [quote("design", "(seeds 44, 1 and 2, no retention table: file set A)")],
         "The contract prints the gate line of `ev5` for file set B, and on set A the first, sixth and seventh lines of it differ: the first also "
         "names the players tie-out, the sixth reads `cannot_say (retention was not read)` and the seventh `cannot_say (new players were not read)`. "
         "The plan pins the contract's own lines on set B and on the six-week table, and the order rule on set A.",
         [made_by(ctx, "tests/test_gate_states.py"), "T35"], None),
        ("The order of the states of `gate.state`",
         [quote("contract", "`state` (words: `open` when the cause kind has a product test (9.1)")],
         "The contract's own ratio fixture says that every `gate.state` reads `closed: relations are computed for additive headlines`, which needs that "
         "state first, while its gate row lists it third. The plan reads it first; only the state of `ev3` (Halloween) on the two retention file sets "
         f"depends on it, and no example sentence does. The owner decides: {q('gate_order')}.",
         [made_by(ctx, "tests/test_gate_states.py")], None),
        ("When the design and the contract are deleted", [quote("design", "this design and the contract are deleted (the case files already live in `tests/`)")],
         "Every task cites the contract by section and the live run is described by the design, so the plan stays until the live run is recorded and "
         f"the three documents are deleted in one commit. The owner decides: {q('design_stay')}.",
         ["T37", _manual_id(ctx)], None),
        ("The case files", [quote("design", "reformatted there for slice 1's lint, about 150 findings, so the counts change")],
         f"The lint of slice 1 finds {lint_found(ctx)} findings in the scripts as committed, and {tlink(ctx, 'T01')} fixes all of them. The md5 sums of the "
         "files that the scripts generate are the guard that no byte of the case moved.",
         [made_by(ctx, "tests/test_case_files.py")], None),
        ("The install command", [quote("design", "`pip install -e \"../analyst-iv[llm]\" -e .`")],
         "The `dev` extra of the new package brings pytest and ruff, so the plan installs the package with that extra and not bare.",
         ["T00"], None),
        ("The `parameters` family",
         [quote("contract", "every parameter of section 5 and the registered lists of 7.4"),
          quote("contract", "Every parameter is printed in the `parameters` entries")],
         f"The plan prints {_parameter_entries(ctx)} entries: the single-value rows of the table of section 5 in the order of that table, then the "
         "registered lists of 7.4 in their order. Three names of that table, `retention.lag_days`, `retention.ages` and the interval levels, are "
         "read by the header or printed by the retention entries, so they are not `parameters` entries. The contract does not say in which order "
         "the entries stand.",
         [mod("parameters.py")], None),
        ("Header keys without their file, the day pair and the ledger limit",
         [quote("contract", "`week_over_week` (7-day windows) or `day_vs_week_earlier` (1-day windows)"),
          quote("contract", "above it the run stops with a question naming what to collapse")],
         "A `retention.*` or `players.*` header key without its file is accepted and unused. A day pair is given by `basis: day_vs_week_earlier` in the "
         "header with `--current` and `--base`; there is no flag for `basis`. The limit of the rendered ledger is checked in `diagnose.py`.",
         [mod("header.py"), mod("diagnose.py")], None),
        ("The printed texts of blockers and the layout of the two files",
         [quote("contract", "Not model sentences; each is written from the entries and the `Gates` object."),
          quote("contract", "none: relations, the gate and product actions need an additive headline on 7-day windows (4.3, 4.9)")],
         "The contract fixes the codes and the clearing inputs of the blockers and not their printed text, and it fixes neither the layout of "
         "`diagnosis.md` nor that of `diagnosis.json`. The clearing inputs are the contract's but for the section references that its table of 9.5 "
         "adds to the input of `relations_not_computed` (`(4.3, 4.9)`): the printed input leaves them out, since a section number means nothing in "
         "a report. The texts sit in one table in `gates.py` and the layouts in `tables.py` and `report.py`, as "
         f"the plan's proposals (the defaults *the blocker texts* and *the layout* of each file in the table of {common.anchor_link('Decisions made while planning', 'Decisions made while planning')}); "
         "each is pinned on the case by an expected string.",
         [mod("gates.py"), mod("tables.py"), mod("report.py")], None),
        ("The `cuts` of a ratio dimension and the reversal of the crossed cells",
         [quote("contract", "per dimension (`seg` `all`): `residual` (val; with a `(total)` row), `cuts` (cnt), `shares_withheld` (words)"),
          quote("contract", "the overall rate moves against every segment's rate (per dimension)")],
         "The contract lists `cuts` among the statistics of an additive dimension and not of a ratio one. The plan writes `cuts`, the number of "
         "values beyond the top, for the whole of a ratio dimension too, because the blocker `segments_outside_top` of 9.5 reads it; the crossed "
         "cells of a ratio write the effects and no segment row, so they have no cut and no `cuts`. The contract lists the flag `reversal` for the "
         "crossed cells and words the blocker `reversal` for a dimension; the plan raises the blocker for the crossed cells as it does for a "
         f"dimension. {q('ratio_rest')} records the owner's answer that the defaults of the ratio split stand.",
         ["T12"], None),
        ("What `rows_complete` finds in a ratio or funnel table besides the contract's list",
         [quote("contract", "no missing period between the first and the last, no duplicate row, every cell present in every period (history included), funnel steps nested")],
         "The plan adds two things to what the contract lists: a row that has a numerator and no denominator, which has no rate, and a step that "
         "the header names and no period holds (a cell that every period lacks). The count of problems of the check includes both, so a table with "
         "either one fails it.",
         ["T11"], None),
        ("The reversal of a ratio split",
         [quote("contract", "Reversal: `yes` when `R` moves against the rate of every segment with a non-zero base denominator")],
         "The plan reads the rule as `yes` when at least two segments have a denominator in both windows and the overall rate moves against the "
         "rate of every one of them (a rate that does not move is not against). Read to the letter, the contract's wording would include a segment "
         "that leaves, whose rate change is 0 by the entry and exit rule of the same section, and so would never find a reversal beside one; the plan "
         "does not compare the segments of one window only, and one compared segment is not a reversal. This reading is the plan's own and has not "
         f"been confirmed with the owner: {q('rev')} asks which of the three statements of the rule (the code's, the contract's, the glossary's) stands.",
         ["T11"], None),
        ("A day with no denominator in a rate series",
         [quote("contract", "ratio, the sum of the numerators over the sum of the denominators")],
         "A day whose denominator is 0 has no rate. Read literally, the sums of 4.1 keep such a day in its window. The plan withholds the range "
         "instead, so that no figure rests on a day that has no rate: a window that holds such a day is not whole, a pair of windows with one has "
         "no range, and the history of the series stops at the first window that has one. No blocker of 9.5 names this case, and the report does "
         f"not say that the range was withheld: {q('zero')} asks whether to keep the day, withhold silently as built, or name the withhold in a blocker.",
         ["T14"], None),
        ("Where the two schemas are checked",
         [quote("contract", "the schema passes `schemas.py`"), quote("design", "`schemas.py` on the premise and draft schemas")],
         "No `tests/schemas.py` is kept: only the two schema tests used it, and the comparison of each closed schema with its expected text refused "
         "every mutant of the schema that was tried. That the provider accepts both schemas is checked only by the first call of the live run.",
         ["T16", "T17", _manual_id(ctx)], None),
        ("The words of condition 4 for an onset that is `none`",
         [quote("contract", "an onset that is `not_located` reads \"the onset is not located\" in the gate line and `gate.state`")],
         "The contract gives the words `the onset is not located` to an onset that is `not_located` (the move began on or before the base window's "
         "first day) and none to an onset that is `none` (no day of the pair qualifies), which closes condition 4 as well. The plan keeps the "
         "contract's words for `not_located` and says `no onset was found: no day of the pair is shown to start a move in the headline's "
         "direction that lasts to the end of the current window` for `none`, in the gate line and in `gate.state`, so that an event on a series "
         "that never fell, or that fell and recovered, is not told to move the windows, which only a `not_located` onset asks for (the blocker "
         "`onset_not_located`). The words hold whichever way a series gets `none`: it moves only the other way, it moves and recovers before "
         "the last day, or no onset can be searched for it. Both close condition 4, and the words of `none` sit in one place in `gates.py`.",
         ["T28", "T35"], None),
        ("A window that the table does not reach, and a cohort with no row",
         [quote("contract", "no missing period between the first and the last")],
         "The contract says nothing of a window that the table does not reach, or of a retention cohort that has no row. A table that stops inside "
         "the current window, or starts inside the base window, has no period missing between its first and its last, and read as it stood it was "
         "valued on the days that it holds, with the others read as nobody. The plan values a window only when the table holds all of its days: "
         "`rows_complete` fails a table that lacks a day (for a table of weeks, the week) of the current or the base window, names the earliest "
         "one and the side it lies on, and does so whatever `data_through` says; a window before the base is not required. A cohort with no row "
         "is a size that is not known and never 0 installs: the installs of its row and the size of its window are not said, `parts_sum_to_total` "
         "names the row that is not there unless the cohort is not yet due, which is then left out of the sum, and a retention headline's "
         "`partial_window` reads a cohort with no row as a blank cell, which is not yet observable while the cohort is not due.",
         [mod("quality.py"), mod("cohorts.py"), "T34"], None),
        ("The 500-character cap of a `coincides` sentence",
         [quote("contract", "500 for a `coincides` sentence with the frame F4")],
         "The contract gives the 500 characters to a `coincides` sentence with the frame F4 (the frame that lists events) and 400 to any other. "
         "The check of the cap reads the kind of a sentence and not the frame it holds, and no other check reads the frame for the cap. The "
         "plan's default is that every `coincides` sentence has the 500, whatever its frame, and the prompt tells the model so (`500 for a "
         "coincides sentence`). A sentence of the frame F3 or F6 can therefore run to 500 characters where the contract allows 400. To give the 500 to the frame F4 only, `_cap` in `verify_evidence.py` looks for the "
         "clause `is one of N listed events` in the text, `CAPS` in `tests/test_verify_evidence.py` holds one `coincides` row of another frame at "
         "400 and one row of the frame F4 at 500, and the prompt says `a coincides sentence that lists events`.",
         [mod("parameters.py"), mod("draft.py"), mod("verify_evidence.py")], None),
        ("The twelve generators of planted causes",
         [quote("design", "twelve generators; entries and gate states asserted")],
         "The design lists twelve generators of planted causes. The plan builds the cases that its tasks list and not twelve generators: a mix shift "
         "with no rate change is not a planted case of its own (the test of the Das Gupta formula would still refuse a broken mix effect), and a "
         "retention drop from cohort quality is not a case apart from the cohort step and the period step that the tests plant. No test asserts "
         "that a retention drop offers only hypotheses with `predicts` `none` and `break_location_by_age`, beyond the test of the rows of the cause "
         "table (`tests/test_hypotheses.py`). A twelfth generator would guard nothing that those tests do not, so the design's number is not "
         "built and not edited here.",
         ["T35"], None),
        ("The two scripts of the independence rule",
         [quote("design", "a script lists every `analyst_iv` import of `src/` and `tests/` and refuses any name outside these 9"),
          quote("design", "a script run in the gate (`check_headers.py`) checks that every name listed as kept is a definition with the origin's text")],
         "The design promises two scripts, neither of them a test of the package. The first is delivered as a test, `tests/test_independence.py`: it "
         "reads every `.py` file of `src` and `tests`, collects the names imported from `analyst_iv` (`from analyst_iv… import x`, a lazy import, a star "
         "import, `import analyst_iv.x`) and refuses any that is not one of the nine; it runs with the suite, so in the gate too. The second cannot "
         "be delivered: `check_headers.py` compares each name that a header lists as kept with the origin's text, and the origin, slice 1's plan tree at "
         "the commit the headers name, is not a folder of the repository (only the plan that quotes its files is, on the branch `main-88v6ax`, not on main). The headers are checked against it by a tool of the plan while the plan is built, and by "
         "nothing once the plan is applied (the test headers by no tool at all), so the lists of what is kept as written can no longer be told from the "
         "origin by a delivered check. Both scans read import statements and text, not imports made at run time, and `import anthropic` is checked only "
         "by the load test. The design's two sentences are not edited here: the first now describes a test, the second a script that the repository does not hold.",
         ["T00", "T37"], None),
        ("The cited line under a sentence of `diagnosis.md`",
         [quote("design", "Core kept (escaping, entry cuts, provenance, attempts, atomic write, V8's final-text check)")],
         "Under each sentence the report prints one line for each entry that the sentence cites, and cuts the text of the entry at "
         "`ENTRY_TEXT_CHARS` (`300` characters) with `...`, whatever the text holds. The design keeps the entry cuts of slice 1's report. "
         "Slice 1's cut, as its plan tree wrote it, keeps the sentences that hold the figures of the citing sentence (the three definitions "
         "`_passages`, `_around` and `_held`, with `_entry` taking the figures that the sentence states) and ends with a longer note; those "
         "definitions are not carried, `_entry` takes no figures and `_CUT` is the three dots. So a figure that a sentence cites can lie past "
         "the cut and not be on the page: a brief paragraph of `395` characters that holds `7.99%` only at its end prints without it (run on "
         "the built code). Only the Markdown is cut: the check of figures (D2) reads the whole text of the ledger entry, and `diagnosis.json` "
         "writes every entry whole. On the case's input three entries are longer than the cut, a brief paragraph and two gate entries; whether "
         "a model's sentence cites a figure that lies past the cut is not known before the live run. To go back, raise the constant (believed to "
         "change the test of the cut in T24 and the pages recorded after it; not run) or carry slice 1's cut: the three definitions, the figures "
         "passed to `_entry` and the test rows that slice 1's plan holds for them.",
         ["T24"], None),
        ("The line 4 of an event whose onset is withheld",
         [quote("contract", "an onset that is `not_located` reads \"the onset is not located\" in the gate line and `gate.state`")],
         "The contract gives the words `the onset is not located` to an onset that is `not_located`, an onset that was read, and says nothing of an "
         "event whose onset was not read. A failed data check (the check of rows, the sums of the parts, a partial last day) withholds every entry of "
         "every relation, so the onset entry of each event has no text. The plan does not read that empty text as `not_located`, which would print "
         "`the onset is not located` on line 4 of every event of the run, and so say that an onset was read and the move began on or before the base "
         "window's first day. Line 4 of such an event reads `not read (<gate.state>)`, as line 3 reads for a share that is withheld and as both lines "
         "read for an event that has no relation; `gate.state` is not changed by it: the event is closed at condition 1, or earlier by its cause kind (a "
         "holiday has no product test). The words of `none` and of `not_located` stay for the onsets that were read. The rule is one clause of `_onset_read`, which "
         "treats a withheld entry as a missing one; the reason that clause returns, `the onset is not located`, is never printed in a run, because a "
         "withheld onset has a failed check, which closes the event at condition 1 first.",
         ["T35"], None),
    ]
    n = ctx.n("spec_refinements").value
    if len(R) + len(superseded(ctx)) != n:
        raise ValueError(f"part 72 describes {len(R) + len(superseded(ctx))} refinements; final.json counts {n}")
    out = []
    for topic, quotes, plan, tasks, _ in R:
        out.append(f"**{topic}.** *Committed:* " + "; ".join(quotes) + f". *The plan:* {plan} *Built by:* {_built(ctx, tasks)}.")
    return out


def superseded(ctx: common.Ctx) -> list[str]:
    """The two places of the plan's first text that the revised design no longer differs in."""
    return [
        f"**The merge of slice 1.** The first text of the plan answered a design that asked for slice 1 to be merged first. {quote('design', 'Slice 1 on main (nothing to merge)')} "
        "now stands in the committed design, and the plan's base is slice 1 as it stands on main.",
        "**The commit named by each copy.** The first text of the plan answered a design that asked each copy to name the merge commit of slice 1 "
        "and to be drift-tested against it, with a hash for each definition that it kept. "
        f"{quote('design', 'Each file adapted from slice 1\'s plan tree names that tree\'s commit')} now stands in the committed design: a derived "
        f"file starts with an origin header, is quoted whole and carries no hash (Amendment {am(ctx, 'nocopy')}).",
    ]


AM_PLAIN = {  # key -> (what it states, built by (file or task))
    "imports": ("Slice 2 imports {imported_names} names from slice 1 and no others; the independence test enforces it.", ["T00"]),
    "modules": ("{modules} modules are slice 2's own (design 3); {derived} of them are derived from slice 1's plan tree and quoted whole with an "
                "origin header, and {new_module} is new.",
                ["errors.py", "vocab.py", "ledger.py", "fence.py", "problems.py", "repair.py", "readers/text.py", "readers/docx.py"]),
    "model": ("The two model calls are the stages `mapping` and `draft` of slice 1's `Proposer`; a repair round is the same request with one more "
              "content block, and the repair loop is slice 2's own function.", ["repair.py"]),
    "replayfile": ("A replay file is slice 1's: a JSON object of lists of answers for each stage; the command, not the file, says that it is "
                   "hand-written.", ["T25"]),
    "modelflag": ("`--model` defaults to slice 1's default model; the live proposer is built only when no `--replay` is given and never in a test.",
                  ["T25"]),
    "nousage": ("No usage, no token count and no count of SDK calls exists anywhere; the bound is on calls of `propose()`.", ["T25"]),
    "nocopy": ("No copy marker and no hash: a file derived from slice 1's plan tree starts with an origin header and is quoted whole.", ["T02"]),
    "word": ("The Word reader is light (`zipfile` and `defusedxml`): it refuses tracked changes and text marked hidden directly on a run or a "
             "paragraph mark (`w:vanish`, `w:specVanish`, `w:webHidden`), and does not read headers, footers, comments, equations or pictures; "
             "text hidden through a style, white or tiny text and the text of a text box inside a paragraph are not looked for and may be read.",
             ["readers/docx.py"]),
    "t25": ("Where the built file of the cut line differs from a stub, the built file wins: the progress callback, where `max_repairs` is passed, "
            "the repeat-until-clean loop of `run_draft`, the statuses of a run, and the order of the model steps.", ["T25"]),
    "t27": ("The gate of each logged event exists, in the state `not read`, from the task that reads the log; a relation's scope share under its "
            "floor is an entry with no text, and the events table prints `withheld`.", ["T27"]),
    "t37": ("No contract change: the README prints no count of tests, rule rows or forms, and three shell checks guard what it lists.", ["T37"]),
    "fix2": ("The second fix run, for the critique of the whole plan, deleted definitions that nothing read, did not keep `tests/schemas.py`, and made "
             "every sentence of action `investigate`, in any section, read the frame of D16. It also changed rules that a reader meets: the readings of "
             "D5 and D19 (the names of segments, their complements and the age of a retention sentence), the event nouns, the refusal of a hidden "
             "character, what the Word reader reads and refuses as hidden, the refusals of the players and retention readers and the check of the "
             "letter case of a retention segment against the breakdown; where it changed a rule, the built file wins.",
             ["T02", "T16", "T31", "T33", "T34", "T36"]),
}

AM_CHANGES: dict[str, tuple[str, list[str], list[str], str, list[str], list[str]]] = {
    # key -> (title, committed quotes (which, needle), what the plan does, tasks, questions)
    "counts": ("The count of the example sentences", [("contract", "165 sentences run, in 58 rows of section 8; the tables print 169 cells")],
               "The tables of section 8 give {examples_final} sentences that run. The plan builds and states that count, and adds no row for a "
               "sentence that no table prints; the contract states {examples_contract}.", ["T36", "T37"], ["examples"]),
    "rev25": ("A phrase of D8 that D19 allows", [("contract", "Allowed only with the `range` entry of the declared series and window")],
              "`K of M looks exceeded` is allowed when the sentence cites `looks.k` and `looks.m` of the declared series; it needs no `range` entry. "
              "The D19 Pass example wins over the D8 rule for this phrase alone. The same review fixed the text shape of a `reasons` sentence and "
              "decided that the closed word lists stay closed.", ["T36"], ["looks", "closed_lists", "cutline"]),
    "t26": ("What the change-log reader refuses", [("contract", "Columns `start`, `end` (optional), `kind` (one of the event kinds of 7.4), `scope`")],
            "The reader refuses what the contract does not list: a column that is not one it names, and an event with no name.",
            ["T26"], ["changelog"]),
    "t28": ("The notice beside a free-text action", [("contract", "the blockers and the notice beside")],
            "The notice is required for a kept sentence whose action is `product_action`, and not for every sentence of kind `acts`. A free-text action "
            "under another kind is refused (D16); a sentence of another action with kind `acts` is accepted.", ["T28"], ["acts"]),
    "t29": ("Markers in a free-text action", [("contract", "The first clause is the action")],
            "A marker of the {act_markers} relative and purpose markers is refused in every clause of a free-text action, not only in the first.",
            ["T29"], ["markers"]),
    "t31": ("What the players reader refuses", [("contract", "any other column is refused")],
            "The reader also refuses a player who has two different `first_seen` dates, because the flows read one date for each player and a reader "
            "that kept the last would make them depend on the order of the rows.", ["T31"], ["players"]),
    "t32": ("Where the retention and lifecycle words apply", [("contract", "Sentences about the retention or the players' metric")],
            "The lifecycle words of D19 are refused only in a sentence that cites a lifecycle entry; the retention and contrast cites are left to the "
            "retention tasks.", ["T32"], ["lifecycle_words"]),
    "fix32": ("Scope shares and the window that is only partly there",
              [("contract", "withheld under `share_floor`"),
               ("contract", "the `W1` entries of `movement`, `split`, `range`, `relation`, `candidates`, `installs`, `retention`, `contrast` withheld")],
              "A scope share is also withheld when `scope_moved` is `cannot_say`. A failed `partial_window` also withholds the lifecycle of the current "
              "window (the code does; the contract's fixture lists none). The same fix run made the change-log reader refuse a bar in a text or scope, "
              "gave an event one rule for its name, made the players tie-out fail on a missing day and decided the new-players fit on the exact counts.",
              ["T26", "T32"], ["changelog", "partial", "floor"]),
    "t33": ("The range of a retention table that is too short", [("contract", "With fewer than `n_min + 2` observable windows the blocker `retention_no_history` is printed and the range is `cannot_be_judged`")],
            "A range of two or more usable tiles is ranked, and is `cannot_be_judged` below the rank's own minimum. Fewer than two tiles raises an "
            "error, which the retention pipeline catches and prints as the blocker `retention_no_history`. The reader also refuses a count above its "
            "cohort and a table that mixes cohort grains.", ["T33", "T34"], ["retention_reader"]),
    "t34": ("Retention ages that the file lacks", [("contract", "inputs (default 0; 1, 7, 30)")],
            "A header that declares a retention age of which the file holds no row is refused with a message that names the age. The default ages "
            "count as declared, so a header that declares none needs a file that holds all of them. `retention.ages` is read by the header and is not a "
            "`parameters` entry (see the refinement *The `parameters` family*).", ["T34"], ["ages"]),
    "t35": ("When new players were not read", [("contract", "the rival acquisition's distinguishing prediction is `cannot_say` (no retention table, no lifecycle)")],
            "The blocker `new_players_not_read` is raised by a rival acquisition whose fit is `cannot_say` with the phrase `new players were not read`. "
            "The installs fit is decided on the printed percent, which the owner may change.", ["T35"], ["floor"]),
    "t36": ("Words of D10 and D19 that no code reads", [("contract", "`behaviour` and `within S` cite S's `rate_term_pp`")],
            "The words `behaviour` and `within <segment>` of D10 and `install` and `cohort` of D19 are not read by any check and no test uses them; "
            "the amendment names no other part of the two rules as unbuilt.", ["T36"], ["words"]),
    "fix37": ("The age, the provisional cells and the example of D10",
              [("contract", "The audience shifted toward Android: its share of installs rose from 38.3% to 54.4%."),
               ("contract", "allowed with the interval entries cited")],
              "A retention sentence writes the age it declares as `D<n>` and no other. `distinguishable from sampling noise` is refused when the cell it "
              "rests on is provisional or not yet observable. The D10 example sentence about the audience must end ` at D1.`, because it declares D1; "
              "the contract and the example export keep it without, so the rule data match all but one of the exported sentences by text until the "
              "contract is revised. The same fix run capped the segment values of a retention table.",
              ["T33", "T37"], ["design_decisions", "reader_limits"]),
}


def amendments_text(ctx: common.Ctx) -> tuple[str, str, str]:
    keys = set(AM_KEYS)
    if keys != set(AM_PLAIN) | set(AM_CHANGES):
        raise ValueError(f"amendments not accounted for in part 72: {sorted(keys - set(AM_PLAIN) - set(AM_CHANGES))}")
    if len(keys) != ctx.n("amendments").value:
        raise ValueError(f"part 72 knows {len(keys)} amendments; the build contract has {ctx.n('amendments').value}")
    values = {"examples_final": ctx.n("examples_final"), "examples_contract": ctx.n("examples_contract"), "act_markers": _act_markers(ctx)}
    module_files = AM_PLAIN["modules"][1]
    new_modules = [f for f in module_files if not _has_origin(f)]
    if len(new_modules) != 1:
        raise ValueError(f"amendment 'modules' says one module has no origin header; the built tree has {new_modules}")
    values_plain = {"imported_names": _imported_names(ctx), "modules": N(ctx, "owned_modules", len(module_files), "modules listed by amendment of part 72"),
                    "derived": N(ctx, "owned_derived", len(module_files) - len(new_modules), "of those modules, the ones whose built file starts with an origin header"),
                    "new_module": f"`{new_modules[0]}`"}
    rows = []
    for key, (title, quotes, plan, tasks, qs) in sorted(AM_CHANGES.items(), key=lambda kv: am(ctx, kv[0]).value):
        built = []
        for t in tasks:
            built.append(t)
        asked = "".join(f" {question_mark(ctx, 'q_' + k)}" for k in qs)
        rows.append(f"**Amendment {am(ctx, key)}. {title}.** *Committed:* " + "; ".join(quote(w, n) for w, n in quotes) +
                    f". *The plan:* {plan.format(**values)} *Built by:* {_built(ctx, built)}." + (f" *Owner:*{asked}." if qs else ""))
    plain = []
    for key, (text, built) in sorted(AM_PLAIN.items(), key=lambda kv: am(ctx, kv[0]).value):
        ids = [b if re.fullmatch(r"T\d\d", b) else _mod(ctx, b) for b in built]
        plain.append(f"- **Amendment {am(ctx, key)}.** {text.format(**values_plain)} Built by {_built(ctx, ids)}.")
    intro = (f"{N(ctx, 'amendments_changing', len(AM_CHANGES), 'amendments of part 72 that quote a committed sentence')} of the "
             f"{ctx.n('amendments')} amendments change a committed sentence; they are listed first, in the order of their numbers. The others are listed after them.")
    return "\n\n".join(rows), "\n".join(plain), intro


def part_refinements(ctx: common.Ctx) -> str:
    changes, plain, intro = amendments_text(ctx)
    differ, gone = refinements(ctx), superseded(ctx)
    extra = {"refinement_list": "\n\n".join(differ), "superseded_list": "\n\n".join(gone), "amendment_list": changes, "amendment_plain": plain,
             "amendment_intro": intro,
             "refinements_differ": N(ctx, "refinements_differ", len(differ), "entries of part 72 that still differ from the design"),
             "refinements_superseded": N(ctx, "refinements_superseded", len(gone), "entries of part 72 that no longer differ")}
    return link_tasks(ctx, render(ctx, "close-refinements", extra))



# ------------------------------------------------------------------------------------------------ 80-not-verified-tasks

# (task, index of the item in its record's `unverified`, first 8 hex digits of the sha1 of the original text) -> what to do:
# None leaves the item out; a list of (old, new) pairs rewords it, each `old` standing once. A record that changed makes the
# hash differ and the build fail, so that nobody prints a rewording of text that is no longer there.
_OMIT = None
CURATED: dict[tuple[str, int, str], list[tuple[str, str]] | None] = {
    ("T00", 0, "fd13e194"): [("the install form CI uses. Checked instead:", "the install form CI uses, were not run. Checked instead:"),
                             ("tree equal to the sandbox,", "tree equal to the built tree,")],
    ("T01", 0, "9d76ddd7"): [("were not run here. The section alone was replayed on a scratch repository holding",
                              "were not run for this task. The section alone was replayed on a fresh repository holding"),
                             ("equals the sandbox for this task's files", "equals the built tree for this task's files")],
    ("T02", 5, "985c50e1"): [("were run on a private copy that held the five files, and passed; they were not run in the shared sandbox.",
                              "were run on a copy that held the five files, and passed.")],
    ("T02", 0, "ae1eee7d"): [("rests on the drift scan, which holds them to slice 1's byte for byte, and on slice 1's own tests, which were not run here.",
                              "rests on slice 1's own tests, which were not run for this task.")],
    ("T03", 6, "9afc965e"): [("The whole suite and the CI job were not run in the shared sandbox, which holds other tasks' unfinished files; "
                              "the section alone was replayed on a private copy", "The CI job was not run. The section alone was replayed on a copy")],
    ("T04", 0, "9e8fc283"): _OMIT,
    ("T05", 0, "00f94452"): _OMIT,
    ("T06", 0, "6705a371"): [("typed from the notes this plan was built from, which cite", "typed from planning notes that cite")],
    ("T06", 1, "4cb39a49"): _OMIT,
    ("T06", 5, "5f648e39"): _OMIT,
    ("T06", 2, "d5622ca8"): [("After the cuts these are no longer asserted:", "These are not asserted:")],
    ("T07", 3, "c48f6626"): [("rest on my own list of", "rest on the task's own list of")],
    ("T07", 6, "4acd74aa"): [("(the sandbox has no mypy)", "(mypy was not installed where the task was built)")],
    ("T07", 8, "9438d9b7"): _OMIT,
    ("T08", 1, "206bd63c"): [(", the header of tables.py names report.py only so that the copy-drift test does not see a change to slice 1's table", "")],
    ("T08", 2, "c0895230"): _OMIT,
    ("T09", 7, "65baa36a"): _OMIT,
    ("T12", 5, "c7d56720"): [("The lead may cut it if CLAUDE.md is read more strictly;",
                              "The owner may cut it if the working rules of the repository (CLAUDE.md) are read more strictly;")],
    ("T12", 8, "8a22a1e8"): [("was not tried (the replay is the lead's):", "was not tried for this task alone:"),
                             (", and embed normalises the times.", ".")],
    ("T13", 4, "75d21d5a"): _OMIT,
    ("T15", 2, "a264fc6c"): _OMIT,
    ("T16", 5, "5eeb1908"): _OMIT,
    ("T19", 6, "ea02405b"): [("No coverage tool is installed in the sandbox, so", "No coverage tool was installed where the task was built, so")],
    ("T20", 3, "8f227b25"): _OMIT,
    ("T20", 5, "bde3dd55"): _OMIT,
    ("T21", 6, "16dad636"): [("was recorded with T22's binding rows present in the sandbox.",
                              "was recorded with the binding rows of T22 already present in the tree, so a replay in the order of the plan may print another count there.")],
    ("T23", 3, "13ab431e"): [("not compared with the lost oracle.", "not compared with another reading.")],
    ("T26", 7, "8bb7082e"): [(" and CONTRACT.md was not edited here", ", and the committed contract text is not edited by the plan")],
    ("T27", 3, "6c3b5140"): _OMIT,
    ("T28", 7, "aed45906"): _OMIT,
    ("T29", 3, "c6c342cd"): _OMIT,
    ("T29", 4, "bf08d533"): [("(59 and the 19 of the G3 fixes)", "(59 of the task and 19 of a later fix)"),
                             ("the replay of the plan (fresh executor with the real pre-T29 files) was not done, the red run was recorded on a private copy of the tree with T29's source changes backed out.",
                              "no replay of the plan from the real earlier files was made for it at that point, and the red run was recorded on a copy of the tree with the task's source changes backed out.")],
    ("T30", 4, "f46d0901"): _OMIT,
    ("T32", 2, "b9098252"): [("(no git in the scratch tree); ruff format is not enforced by the plan (three earlier files are unformatted)",
                              "(no git where the task was built); ruff format is not enforced by the plan (on the finished tree `ruff format --check` reports two files)")],
    ("T32", 4, "c2888d70"): _OMIT,
    ("T33", 3, "8aa93696"): [("the last 11 were made after the review of this task", "the last 11 were added after the review of this task")],
    ("T36", 4, "899078db"): _OMIT,
    ("T36", 7, "26a7d5cc"): _OMIT,
    ("T37", 6, "f86f9ac8"): _OMIT,
}

# the review that a fix-run group label of a record answers, by the task whose record carries it
_FIX_REVIEW = {**{f"T{n}": "T26 to T32" for n in range(26, 33)}, **{f"T{n}": "T33 to T37" for n in range(33, 38)}}

_LEFTOVER = re.compile(
    r"sandbox|scratch|\bthe lead\b|\blead's\b|\bthe writer\b|\bthe writer's\b|\bwriters work\b|\bmy own\b|\bby me\b|\bI ran\b|as instructed|\bchat\b|"
    r"session-title|oracle|ground/|\bwf[-_]|\bheavy\b|executor|\bfixer\b|CONTRACT\.md|subagent|private (?:copy|copies|snapshot|replica)|/tmp|plan2|claude-0",
    re.I)
_LEFTOVER_LABEL = re.compile(r"\bG\d:|\bgroup G\d\b|\bR\d-\d\d\b")


def _item_hash(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:8]


def _item_md(text: str) -> str:
    """One item of a record as Markdown: a first plain word is capitalised, identifiers with an underscore go into code spans,
    stars are escaped and angle brackets are made safe."""
    text = " ".join(text.split())
    first = text.split(" ", 1)[0]
    if re.fullmatch(r"[a-z]+[,:;]?", first):
        text = text[0].upper() + text[1:]
    ident = re.compile(r"[A-Za-z0-9_./*\\-]*_[A-Za-z0-9_./*\\-]*")

    def wrap(m: re.Match) -> str:
        word = m.group(0)
        core = word.rstrip(".,;:)")
        return "`" + core.replace("\\", "") + "`" + word[len(core):]

    parts = _TOKEN.split(text)
    for i in range(0, len(parts), 2):
        parts[i] = ident.sub(wrap, parts[i])
    parts = _TOKEN.split("".join(parts))
    for i in range(0, len(parts), 2):
        parts[i] = parts[i].replace("*", "\\*")
    return md_safe("".join(parts))


def tidy_item(tid: str, idx: int, text: str) -> str | None:
    """The item as it is printed: reworded or left out by CURATED, its fix-run label replaced by the review it answered."""
    key = (tid, idx, _item_hash(text))
    stale = [k for k in CURATED if k[:2] == key[:2] and k != key]
    if stale:
        raise ValueError(f"the record of {tid} changed: item {idx} has the hash {key[2]}, the curated treatment was made for {stale[0][2]}; "
                         "read the item again and update CURATED in parts_close.py")
    if key in CURATED:
        pairs = CURATED[key]
        if pairs is None:
            return None
        for old, new in pairs:
            if text.count(old) != 1:
                raise ValueError(f"{tid} item {idx}: the text to reword is not there exactly once: {old[:60]!r}")
            text = text.replace(old, new)
    review = _FIX_REVIEW.get(tid)
    if review:
        text = re.sub(r"^(?:Review fix of group G\d|G\d): ", f"After the review of {review}: ", text)
    text = re.sub(r" \(R\d-\d\d, group G\d\)", "", text)
    text = re.sub(r"private (copy|copies|snapshot|replica)", r"\1", text)
    bad = _LEFTOVER.search(text) or _LEFTOVER_LABEL.search(text)
    if bad:
        raise ValueError(f"{tid} item {idx}: the printed text still holds {bad.group(0)!r}; reword or leave it out in CURATED (parts_close.py): {text[:120]!r}")
    return text


def part_not_verified_tasks(ctx: common.Ctx) -> str:
    blocks, shown, omitted, reworded, total = [], 0, 0, 0, 0
    listed = 0
    for t in ctx.built_tasks:
        items = []
        for idx, raw in enumerate(ctx.results[t.id].unverified):
            total += 1
            text = tidy_item(t.id, idx, raw)
            if text is None:
                omitted += 1
                continue
            if (t.id, idx, _item_hash(raw)) in CURATED:
                reworded += 1
            items.append("- " + _item_md(text))
        if items:
            listed += 1
            shown += len(items)
            blocks.append(f"#### {t.id}: {md_safe(common.section_title(t))}\n\nSection: {t.id}.\n\n" + "\n".join(items))
    seen = {(tid, idx, _item_hash(ctx.results[tid].unverified[idx])) for tid, idx, _ in CURATED if tid in ctx.results and idx < len(ctx.results[tid].unverified)}
    missing = [k for k in CURATED if k not in seen]
    if missing:
        raise ValueError(f"CURATED has entries for items that do not exist or changed: {missing[:3]}")
    extra = {
        "items_total": N(ctx, "items_total", total, "items of the unverified lists of the result records"),
        "items_shown": N(ctx, "items_shown", shown, "items printed in part 80-not-verified-tasks"),
        "items_omitted": N(ctx, "items_omitted", omitted, "items of CURATED left out"),
        "items_reworded": N(ctx, "items_reworded", reworded, "items of CURATED that are reworded"),
        "tasks_listed": N(ctx, "tasks_listed", listed, "tasks that keep at least one item"),
        "manual_task": tlink(ctx, _manual_id(ctx)),
        "evidence_link": common.anchor_link("Verification evidence", "Verification evidence"),
        "replays_link": common.anchor_link("Replays", "Replays"),
        "task_blocks": "\n\n".join(blocks),
    }
    return link_tasks(ctx, render(ctx, "close-not-verified-tasks", extra))



# ------------------------------------------------------------------------------------------------ 80-not-verified


def _prompt_check() -> None:
    """The item about the draft prompt says what the prompt of the built tree teaches; fail when the prompt changed."""
    text = (_SRC / "draft.py").read_text(encoding="utf-8")
    teaches = ["D<N>", "marginal", "installs statement"]
    silent = ["distinguishable", "looks exceeded"]
    if not all(w in text for w in teaches) or any(w in text for w in silent):
        raise ValueError("draft.py: the system prompt no longer teaches exactly D<N>, marginal and the installs statement and nothing "
                         "about distinguishable or looks exceeded; reword the item about the draft prompt in close-not-verified.md")


def _unreviewed(ctx: common.Ctx, reviews: list[dict]) -> tuple[str, str]:
    done = _built_ids()
    covered = {t for r in reviews for t in done[done.index(r["first"]): done.index(r["last"]) + 1]}
    outside = [t for t in done if t not in covered]
    if not outside or outside != done[: len(outside)]:
        raise ValueError(f"the tasks outside the reviews are not a first range: {outside}")
    return outside[0], outside[-1]


def _replay_item(ctx: common.Ctx) -> str:
    """The item about replays: what the whole-plan replay record says, and whether the newest partial replay still fits this text."""
    whole = ctx.replay
    where = common.anchor_link("*Replays*", "Replays")
    howto = (f"the executor ({common.anchor_link('*For the executor*', 'For the executor')} types the whole plan in order and compares each "
             f"output with the quoted one; {common.anchor_link('*How to review this plan*', 'How to review this plan')} shows how for one task)")
    if whole:
        N(ctx, "replays_whole", 1, "whole-plan replays recorded in data/replay.json")
        text = (f"**A replay shows that the plan can be followed as written; it does not cover a change made after it.** The whole plan was "
                f"replayed on {whole['date']} (see {where}). A section that changed after that day is not covered by it. "
                f"*What would check it:* a replay made after the last change, by {howto}.")
    else:
        N(ctx, "replays_whole", 0, "whole-plan replays recorded: data/replay.json does not exist")
        text = (f"**No replay of the whole plan is recorded.** The plan was replayed in parts (see {where}), so what no part covered is not "
                f"proved, however carefully it was read. A {G('replay')} found defects that the checks of the people who wrote a section had "
                f"not found (for example a section that quoted a file of a later task). *What would check it:* a replay of the whole plan, by {howto}.")
    part = partial_replay()
    if part and part["digest"] != _sections_digest()[1]:
        text += (" The newest replay of a part of the plan also predates the text as it stands (the digest of its blocks differs from the "
                 "digest of the blocks now), so a section that a fix repaired afterwards is proved only by the next replay.")
    return text + f" *Source:* the replays, described under {where}."


def part_not_verified(ctx: common.Ctx) -> str:
    _prompt_check()
    reviews = review_sections()
    span, _ = _heavy_range(ctx)
    un_first, un_last = _unreviewed(ctx, reviews)
    extra = {
        **_run_marks(ctx),
        "tasks_link": common.anchor_link("*What each task could not check*", "What each task could not check"),
        "owner_link": common.anchor_link("*Decisions for the owner*", "Decisions for the owner"),
        "review_link": common.anchor_link("*Reviews made while building*", "Reviews made while building"),
        "mutation_link": common.anchor_link("_Mutation evidence_", "Mutation evidence"),
        "howto_link": common.anchor_link("*How to review this plan*", "How to review this plan"),
        "refinements_link": common.anchor_link("*Refinements of the design spec*", "Refinements of the design spec"),
        "manual_task": tlink(ctx, _manual_id(ctx)),
        "review1_first": reviews[0]["first"], "review1_last": reviews[0]["last"],
        "review3_first": reviews[-1]["first"], "review3_last": reviews[-1]["last"],
        "quotes_superseded": __import__("parts_front").superseded_num(ctx),
        "heavy_first": span[0], "heavy_last": span[-1], "requoted_n": _requoted_n(ctx, _requoted(ctx, span)),
        "unreviewed_first": un_first, "unreviewed_last": un_last,
        "replay_item": _replay_item(ctx),
    }
    return link_tasks(ctx, render(ctx, "close-not-verified", extra))


PARTS: dict[str, Callable[[common.Ctx], str]] = {
    "60-evidence": part_evidence,
    "61-mutation-table": part_mutation_table,
    "62-review": part_review,
    "70-decisions": part_decisions,
    "72-refinements": part_refinements,
    "80-not-verified": part_not_verified,
    "80-not-verified-tasks": part_not_verified_tasks,
    "90-owner-questions": part_owner_questions,
}


def main() -> None:
    wrote = refresh_owner_questions()
    print("data/owner_questions.json " + ("rewritten" if wrote else "is up to date"))


if __name__ == "__main__":
    main()
else:
    # The front parts read data/owner_questions.json and run before part 90: bring the file up to date when this module
    # is imported, so that one build is enough after a change to a question.
    refresh_owner_questions()
