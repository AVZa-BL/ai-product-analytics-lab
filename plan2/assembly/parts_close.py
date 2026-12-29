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
    Status: open | default | answered
    Summary: one line, for the table of the owner box
    Answer: what the owner decided (answered) or what the plan took (default); absent when open
    Why: what the question is and why it matters (paragraphs allowed)
    Example: a worked case (optional)
    Options:
    - <label> :: <what it costs and what it changes>
    Recommended: <label> :: <reason>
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


def _dependencies(c: common.Ctx) -> common.Num:
    return N(c, "dependencies", len(c.measured["pyproject"]["dependencies"]), "dependencies of the built pyproject.toml")


def _defaults_n(c: common.Ctx) -> common.Num:
    return N(c, "defaults_n", len(_defaults(c)), "numbered defaults of the build contract's section on defaults")


def _word_classes(c: common.Ctx) -> common.Num:
    """The count of word classes the built README states (read once from the tree, with its own phrase)."""
    text = (common.PROJECT_DIR / "README.md").read_text(encoding="utf-8")
    m = re.search(r"(\d+) word classes", text)
    if not m:
        raise ValueError("README.md of the built tree no longer says 'N word classes'")
    return N(c, "word_classes", int(m.group(1)), "the phrase 'N word classes' of the README of the built tree")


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


def _cap_timings(c: common.Ctx) -> dict[str, common.Num]:
    """Timings of the reader cap, from the sentence of the amendment on the fix run for the retention tasks."""
    text = amendment(c, "fix37").text
    m = re.search(r"ONE constant \(`_MAX_SEGMENT_VALUES = (\d+)`\).*?because (\d+) values in (\d+) columns still took "
                  r"([\d.]+) s; before the cap ([\d,]+) values took about (\d+) s", text, re.S)
    if not m:
        raise ValueError("the amendment on the fix run no longer gives the timings of the segment value cap")
    cap = int(m.group(1))
    if cap != _seg_cap(c).value or int(m.group(2)) != cap:
        raise ValueError("the cap in the amendment's timings differs from the constant of the built reader")
    how = "the timings sentence of the amendment on the fix run (one machine)"
    return {"cap_columns": N(c, "cap_columns", int(m.group(3)), how),
            "cap_slow_seconds": N(c, "cap_slow_seconds", float(m.group(4)), how, digits=1),
            "uncapped_values": N(c, "uncapped_values", int(m.group(5).replace(",", "")), how),
            "uncapped_seconds": N(c, "uncapped_seconds", int(m.group(6)), how)}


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


CUSTOM: dict[str, Callable[[common.Ctx], Any]] = {
    "segment_value_cap": _seg_cap, "docx_part_cap": _docx_cap, "default_ages": _default_ages,
    "imported_names": _imported_names, "dependencies": _dependencies, "defaults_n": _defaults_n,
    "word_classes": _word_classes, "battery_rows": _batteries, "layers": _layers, "task_depth": _max_chain,
    "tasks_high_risk": _risk_high, "act_markers": _act_markers, "seeds_seconds": _seeds_seconds,
    "swap_failed": _swap_failed, "design_decisions": _design_decisions,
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
        elif mark in ("cap_columns", "cap_slow_seconds", "uncapped_values", "uncapped_seconds"):
            out[mark] = _cap_timings(ctx)[mark]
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
        })
    if len(out) < 3:
        raise ValueError("the build notes hold fewer than three reviews")
    return out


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


def part_mutation_table(ctx: common.Ctx) -> str:
    totals = ctx.mutation_totals()
    span, again = _heavy_range(ctx)
    rows, listing = [], []
    for t in ctx.built_tasks:
        r = ctx.results[t.id]
        low = t.id.lower()
        tried = N(ctx, f"mut_{low}_tried", len(r.mutations), f"entries of work/{t.id}/mutations.json")
        refused = N(ctx, f"mut_{low}_refused", r.mutations_caught, f"entries of work/{t.id}/mutations.json with caught true")
        not_refused = N(ctx, f"mut_{low}_not", r.mutations_not_caught, f"entries of work/{t.id}/mutations.json with caught false")
        base = ("earlier base, some repeated here" if t.id in again else "earlier base") if t.id in span else "this tree"
        rows.append([tlink(ctx, t.id), md_safe(t.title, table=True), str(tried), str(refused), str(not_refused), base])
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
        "earlier_base_first": tlink(ctx, span[0]), "earlier_base_last": tlink(ctx, span[-1]), "run_again": again_links,
    }
    return render(ctx, "close-mutation", extra)


# ------------------------------------------------------------------------------------------------ the questions

Q_KEYS = ("Key", "Status", "Summary", "Answer", "Why", "Example", "Options", "Recommended", "Basis", "Meanwhile",
          "Affects", "Source")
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
        if status not in ("open", "default", "answered"):
            raise ValueError(f"{qid}: Status is open, default or answered")
        options = _options(q["Options"], qid)
        labels = [o["label"] for o in options]
        if status == "answered":
            if options or q["Recommended"]:
                raise ValueError(f"{qid}: an answered question lists no options and no recommendation")
            recommended, reason = "", ""
        else:
            rec_label, sep, reason = q["Recommended"].partition(" :: ")
            if not sep or rec_label.strip() not in labels:
                raise ValueError(f"{qid}: Recommended must be '<label of an option> :: <reason>', got {q['Recommended']!r}")
            recommended, reason = rec_label.strip(), reason.strip()
            if len(options) < 2:
                raise ValueError(f"{qid}: at least two options")
        if (status == "open") == bool(q.get("Answer")):
            raise ValueError(f"{qid}: Answer is empty exactly when the question is open")
        if q["Basis"] not in ("recorded", "planner"):
            raise ValueError(f"{qid}: Basis is recorded or planner")
        affects = [a.strip() for a in q["Affects"].split(",") if a.strip()]
        items.append({
            "id": qid, "heading": heading, "summary": q["Summary"], "status": status,
            "answer": q.get("Answer") or None, "recommended": recommended, "options": options,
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
              "answered": "answered by the owner"}[q["status"]]
    out.append(f"**Status:** {status}. **Tasks affected:** {_task_links(ctx, q['affects'])}.")
    out.append("")
    if q["answer"]:
        out += [("**The answer.** " if q["status"] == "answered" else "**What the plan took.** ") + md_safe(q["answer"]), ""]
    out += [md_safe(q["_why"]), ""]
    if q["_example"]:
        out += ["**Example.** " + md_safe(q["_example"]), ""]
    if q["options"]:
        out += ["**Options.**", ""]
        out += [f"{i}. **{md_safe(o['label'])}.** {md_safe(o['effect'])}" for i, o in enumerate(q["options"], 1)]
        out.append("")
        who = "the planner's recommendation; no record gave one" if q["_basis"] == "planner" else "as the planning record recommends"
        out += [f"**Recommended: {md_safe(q['recommended'])}** ({who}). {md_safe(q['_reason'])}", ""]
    lead = "What the plan builds." if q["status"] == "answered" else "Until it is decided."
    out += [f"**{lead}** {md_safe(q['_meanwhile'])}"]
    return "\n".join(out)


def part_owner_questions(ctx: common.Ctx) -> str:
    if refresh_owner_questions(ctx):
        raise ValueError("data/owner_questions.json was out of date and has been rewritten; "
                         "run `python3 assembly/parts_close.py` and then build again, so that the front parts read it")
    qs = questions(ctx)
    n = {k: sum(q["status"] == k for q in qs) for k in ("open", "default", "answered")}
    cnt = {k: N(ctx, f"questions_{k}", v, f"entries of owner_questions.json with status {k}") for k, v in n.items()}
    total = N(ctx, "questions_total", len(qs), "entries of assembly/data/owner_questions.json")
    rows = []
    for q in qs:
        if q["status"] != "answered":
            rows.append([common.anchor_link(q["id"], q["heading"]), q["status"], md_safe(q["summary"], table=True),
                         md_safe(q["recommended"], table=True)])
    answered = ", ".join(common.anchor_link(q["id"], q["heading"]) for q in qs if q["status"] == "answered")
    extra = {
        "questions_total": total, "questions_open": cnt["open"], "questions_default": cnt["default"],
        "questions_answered": cnt["answered"],
        "question_table": table(["Question", "Status", "In short", "The plan runs on"], rows),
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
        "Two limits of this evidence. The import and header tools belong to the plan and are not delivered with the "
        "repository; in the delivered repository `tests/test_independence.py` is what keeps slice 2 to slice 1's module "
        "`proposers`. And the gate runs `ruff check` only: `ruff format --check` is not part of it, and two test files, "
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
    text = (
        f"The {N(ctx, 'reviews_made', len(reviews), 'reviews in the build notes')} reviews made "
        f"{N(ctx, 'reviews_findings', tot['findings'], 'sum of the findings of the reviews')} findings; "
        f"{N(ctx, 'reviews_confirmed', tot['confirmed'], 'sum of the confirmed findings')} were confirmed and "
        f"{N(ctx, 'reviews_refuted', tot['refuted'], 'sum of the refuted findings')} refuted{extra}. The tasks "
        f"{tlink(ctx, outside[0])} to {tlink(ctx, outside[-1])} ({N(ctx, 'tasks_unreviewed', len(outside), 'built tasks outside the ranges of the reviews')} tasks) "
        "were not read in this way, and the notes record no second review of a range after its fixes: what showed the "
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


PARTS: dict[str, Callable[[common.Ctx], str]] = {
    "60-evidence": part_evidence,
    "61-mutation-table": part_mutation_table,
    "62-review": part_review,
    "90-owner-questions": part_owner_questions,
}
