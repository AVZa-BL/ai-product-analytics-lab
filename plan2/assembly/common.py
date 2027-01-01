"""Shared loaders and helpers of the generators of the plan document (slice 2, analyst-iv-diagnose).

Read this docstring and nothing else of the foundation: it is the whole API. Use it from your module with
`import common` (assembly/ is on sys.path when build_parts.py runs). Nothing here edits a record, a section or the
sandbox tree. Plain facts first.

THE CONTRACT OF A PART
    parts_front.py and parts_close.py each define `PARTS`: a dict from a part stem ('10-goal', ...) to a function
    `f(ctx) -> str` that returns the Markdown of that part. build_parts.py builds `ctx = make_ctx()`, calls the
    functions in the order of assemble.sh, checks each text with `part_problems`, writes assembly/generated/<stem>.md
    with exactly one final newline and writes generated/numbers.json. The stems assemble.sh expects (the list is read
    from assemble.sh, never typed): 10-goal, 12-for-the-owner, 14-architecture-stack, 20-environment, 22-executor,
    24-glossary, 30-index, 40-how-to-review, 60-evidence, 61-mutation-table, 62-review (called only when
    assembly/data/review.json exists), 70-decisions, 72-refinements, 80-not-verified, 80-not-verified-tasks,
    90-owner-questions. 00-title is hand-written (assembly/parts/00-title.md) and is not in PARTS.
    Test your part alone: `python3 assembly/build_parts.py --partial` builds the parts of the modules that exist
    (a missing module is skipped, a missing stem is not an error, numbers go to generated/numbers.partial.json).

WHAT THE WHOLE DOCUMENT MUST SURVIVE (build_parts checks each part for these; the same checks run on the document)
    * no scratch path: /tmp/, scratchpad, /home/user, claude-0, plan2, sandbox2, sandbox/analyst-iv.
    * no placeholder wording (replay_plan.PLACEHOLDER): TBD, TODO, FIXME, XXX, "fill in", "<your ", "<insert ",
      "similar to task", "same as task", "left as an exercise".
    * prose outside fences: no phrase of check_sections.PROCESS (the sandbox, final.json, decisions.txt, the lead,
      the integrator, the oracle, the writer ..., "at first", "built the plan", "this plan was built" ...) and a number
      after the word "contract" must be a heading number of the COMMITTED contract (revision 7: sections 1 to 13; the
      amendments of CONTRACT.md section 14 are no section of it, so write "amendment 10", never "contract 14").
    * no line that is only a marker `<!-- file: ... -->` / `<!-- patch: ... -->` / `<!-- copy: ... -->` (the replay
      and check_sections would read it as a file to compare), no heading that starts with `## Task` (the replay tool
      reads it as a task section), no `{{` left over.
    * records mention planning files that the repository does not hold (work/..., ground/..., rebase/..., tools/...):
      `planning_refs(text)` lists them; build_parts warns, it does not fail. Say what is true of the project instead.
    * a fenced block in the front matter is parsed but never run (the replay runs only what sits under a `## Task`
      heading); a ```bash block there is therefore documentation.

NUMBERS (rule: no number of the prose is typed)
    Templates live in assembly/templates/<name>.md with {{name}} marks (lower_snake); `ctx.template(name)` returns the
    text, `ctx.fill(name, values)` fills it (name without .md); a template that no part loads fails the build.
    `ctx.fill` raises on a mark with no value, on a value no mark uses, on a bare int/float value, and on a typed number in the
    template text (see `typed_numbers`: digits outside code spans, fences, links, dates and identifiers such as T25,
    D19, F4 are refused; a digit run after one of contract, design, section(s), row(s), item(s), step(s), slice,
    task(s), layer(s), revision is a reference and is allowed; `allow=('literal phrase', ...)` exempts a phrase).
    Numbers come from `ctx.n(name)` (a standard number, below) or `ctx.num(name, value, how, digits=None)` (your own);
    both return a `Num`, a str that carries `.value` and `.name`, formatted '4,210' (floats with `digits`
    decimals), and both record (name, value, how, parts that used it) in generated/numbers.json. The same name with a
    different value raises. A text value ('T25', a date) may be registered too. `how` says where the value came
    from (a record, a file, a command), in words; it is not printed in the document.
    Standard numbers (`ctx.n(name)`; `STANDARD` maps each name to (getter, how)): tasks_total, tasks_built,
    tasks_manual, steps_total, cut_task, cut_step, tasks_before_cut, tasks_after_cut, cut_examples, cut_battery,
    battery_total, examples_final, examples_contract, tests_collected, tests_recorded_sum, source_files, source_lines,
    test_py_files, test_py_lines, test_data_files, rules_rows, rules_pass, rules_fail, rules_battery, forms,
    marker_variants, mutations_total, mutations_caught, mutations_not_caught, mutations_equivalent, amendments,
    planning_decisions, spec_refinements, section_lines, blocks_files, blocks_patches, blocks_copies, blocks_commands,
    est_source_lines_total, est_source_lines_before_cut, gate_passed (needs a gate output; see `last_gate`).

THE BUILD, AS RECORDS (all text is scrubbed: absolute scratch prefixes are cut to repository-relative paths)
    ctx.tasks -> list[Task] in order T00..T38; ctx.task('T25'); Task fields: id, title, step, layer, cut ('before' or
      'after' the cut line), risk, risk_note, depends_on, source_files, test_files (the files the task CREATES),
      modifies_existing (files it changes; ".github/..." ones sit outside analyst-iv-diagnose/), copies (empty), contract_refs,
      assertions, behaviours_guarded, demo, est_source_lines, est_test_lines (ESTIMATES of the plan, not measured),
      writer_notes (instructions to the section writer: do not quote), manual (T38 only), files_created.
      Take file lists, titles, dependencies and risk from here, never from a result record (those lists are stale).
    ctx.steps -> list[Step]: number, tasks (ids), count, what / command / assertions (the columns of the design's
      section 12 table, for the front matter to paraphrase; they hold typed numbers of the design: do not copy them).
    ctx.cut -> Cut: last_task (the last task before the cut line), title, step, gives (the words of the goal: what the
      cut line gives), tasks_before, tasks_after, examples (example sentences the harness passes after last_task),
      battery, battery_total, tests_recorded (sum of the writers' test counts up to last_task), est_source_lines.
    ctx.result('T25') -> Result or None (T38 has none): tests (collected_tests, the writer's count at the time),
      examples, red_confirmed, green, ruff_clean, quote_check_clean, mutations (list[Mutation(change, caught, note,
      kind)]; kind is caught | equivalent | gap | other, a heuristic on the writer's wording: print `note` verbatim,
      call a kind only what the note says), mutations_caught, mutations_not_caught, mutations_in_result (the count in
      the status record) and record_differs (True for T00, T02, T05 and T09 at the time of writing: work/Tnn/mutations.json,
      the later and authoritative record, holds other entries than the status record), cuts, contract_changes (dicts name/was/now/why),
      deviations, notes_for_later, unverified (lists of str, each item a whole sentence or paragraph).
      ctx.results is the dict; ctx.built_tasks the tasks that have one.
    ctx.measured -> dict measured on the sandbox tree and cached in assembly/data/measured.json (re-measured when the
      fingerprint of src/, tests/ and pyproject.toml changes; a measurement runs pytest --collect-only, about 20 s):
      tests_collected, tests_by_file, source_files, source_lines, test_py_files, test_py_lines, test_data_files,
      rules_rows/pass/fail/battery/files, forms, marker_variants, forms_files, modules (list of dicts: module, path,
      lines, summary (first docstring line), doc), slice1_imports (sorted 'analyst_iv.proposers.Proposer' style names
      the package imports from slice 1), pyproject (name, version, requires_python, dependencies, dev, scripts),
      python, pytest, how (text for the registry). Lines count newline characters like wc -l.
    ctx.final -> dict of final.json (header with goal, architecture, tech_stack, run_from; decisions,
      spec_refinements, user_decisions as the planning recorded them; scrubbed).
    ctx.amendments -> list[Amendment(number, title, text)]: the numbered items of section 14 of contract/CONTRACT.md.
    ctx.mutation_totals() -> dict(total, caught, not_caught, equivalent, gap, other, tasks).
    ctx.section_stats('T25') -> dict(lines, bytes, files, patches, copies, commands, texts) of sections/T25.md, counted
      with the replay tool's own parser (commands = bash blocks + `$ ` blocks); ctx.sections_total() sums them.
    ctx.last_gate() -> dict or None from the newest work/gate-L*.out: name, passed, seconds, ruff_clean, gate_pass,
      checks (the printed lines). The count is the count of that day: compare with measured['tests_collected'].
    ctx.replay -> dict or None from assembly/data/replay.json (written by the lead after a whole-plan replay: date,
      tasks, blocks, files, patches, commands, fatal, soft_differences, suite_passed); validated when present.
    ctx.review_exists -> bool (assembly/data/review.json). Its schema is the closing writer's to define.
    ctx.design_table('12.') -> list of rows (list of cells) of the first table under that heading of the committed
      design (section 2 holds the owner's answers: ctx.design_table('2.'), header row first).
    Other files (read them yourself with `json`/`read_text`): NOTES_MD, RELAY_MD, DECISIONS_TXT, CONTRACT_AMENDED,
      CONTRACT_COMMITTED, DESIGN, SLICE1_PLAN, LIGHT_PLAN (paths; the last two are in the repository, read only).

OWNER QUESTIONS (interchange file assembly/data/owner_questions.json, written by the closing writer, read by both)
    A JSON list of objects; `OWNER_QUESTION_SCHEMA` below is the schema and `validate_owner_questions` the check:
      id           'Q1', 'Q2', ... unique
      heading      the exact text of the heading in 90-owner-questions; must start with '<id>. ' ; unique
      summary      one line for the table of the owner box
      status       'open' (the owner has to decide; the plan runs on `recommended` meanwhile), 'answered' (the owner
                   has decided; `answer` holds it), 'default' (the planning took a default without the owner;
                   `answer` holds it, the owner may veto), 'closed' (a count or a measurement settled it; `answer`
                   holds the outcome and nothing is asked) or 'withdrawn' (its premise was false; `answer` says so;
                   it keeps its number so that no later number and no link moves, and it is not counted as a question)
      answer       text for every status but open, null for open
      recommended  the recommended option (non-empty for open)
      built        the label of the option that the plan builds meanwhile (it may differ from `recommended`; '' when
                   answered, closed or withdrawn)
      options      list of {label, effect} (at least two for open; none for answered, closed and withdrawn)
      affects      task ids ('T25', ...) that exist in final.json
      source       where it is recorded (may name a planning record; the generators must not print it unchanged)
    `load_owner_questions(path=None)` validates and returns the list (FileNotFoundError with a plain message when the
    file is missing: only parts that ask for it fail); `save_owner_questions(items, path=None)` validates, then
    writes it deterministically; `ctx.owner_questions()` is the loader. build_parts checks that every `heading`
    appears as a heading of 90-owner-questions. Link to a question with `anchor_link(label, heading)`.

LINKS
    slug(heading_text) is GitHub's anchor of a heading ('Task T00 — Scaffold' -> 'task-t00--scaffold');
    heading_anchors(markdown) lists (level, text, anchor) of the headings outside fences, with GitHub's -1, -2
    suffixes for repeated headings; anchor_link(label, heading) -> '[label](#slug)'.

OTHER HELPERS
    fill(template_text, values, allow=(), strict=True), typed_numbers(text, allow=()), scratch_hits(text),
    planning_refs(text), prose_problems(text), part_problems(stem, text), write_part(stem, text) (one final newline,
    no CR), fmt_int(n), scrub(text), read_json(path), expected_parts(), measure(force=False), load_amendments(),
    load_replay(), Registry, Num, Ctx, make_ctx().
"""

from __future__ import annotations

import ast
import hashlib
import importlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unicodedata
from collections import Counter
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
from typing import Any, Self

sys.dont_write_bytecode = True

# ----------------------------------------------------------------------------------------------- paths

ASSEMBLY = Path(__file__).resolve().parent
P2 = Path(os.environ.get("PLAN_P2") or ASSEMBLY.parent).resolve()
PARTS_DIR = ASSEMBLY / "parts"
GENERATED = ASSEMBLY / "generated"
TEMPLATES = ASSEMBLY / "templates"
DATA = ASSEMBLY / "data"
SECTIONS = P2 / "sections"
STATUS = P2 / "status"
WORK = Path(os.environ.get("PLAN_WORK") or P2 / "work").resolve()
SANDBOX = Path(os.environ.get("PLAN_SANDBOX") or P2 / "sandbox2").resolve()
PROJECT_DIR = SANDBOX / "analyst-iv-diagnose"
FINAL_JSON = P2 / "final.json"
CONTRACT_AMENDED = P2 / "contract" / "CONTRACT.md"
CONTRACT_COMMITTED = Path(
    os.environ.get("PLAN_CONTRACT")
    or P2 / "base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md"
).resolve()
DESIGN = P2 / "base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-design.md"
DECISIONS_TXT = P2 / "decisions.txt"
NOTES_MD = WORK / "final_report_notes.md"
RELAY_MD = WORK / "relay.md"
ASSEMBLE_SH = P2 / "assemble.sh"
REPO = Path("/home/user/ai-product-analytics-lab")
SLICE1_PLAN = REPO / "analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md"
LIGHT_PLAN = REPO / "analyst-iv-diagnose/docs/plans/2026-12-03-analyst-iv-diagnose-plan.md"
OWNER_QUESTIONS = DATA / "owner_questions.json"
MEASURED = DATA / "measured.json"
REPLAY_JSON = DATA / "replay.json"
REVIEW_JSON = DATA / "review.json"
MUTATION_RUN_JSON = DATA / "mutation_run.json"

OPTIONAL_PARTS = {"62-review": REVIEW_JSON}
MEASURE_SCHEMA = 3


# ----------------------------------------------------------------------------------------------- text helpers

_ABS_SCRATCH = re.compile(r"/tmp/claude-0/[^\s`'\")\]]*?/plan2/(?:sandbox2?/)?")


def scrub(text: str) -> str:
    """Cut an absolute scratch prefix to the repository-relative path that follows it."""
    return _ABS_SCRATCH.sub("", text)


def _scrub_json(value: Any) -> Any:
    if isinstance(value, str):
        return scrub(value)
    if isinstance(value, list):
        return [_scrub_json(v) for v in value]
    if isinstance(value, dict):
        return {k: _scrub_json(v) for k, v in value.items()}
    return value


def read_json(path: Path | str) -> Any:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ValueError(f"cannot read {path}: {exc}") from exc


def fmt_int(n: int) -> str:
    return f"{n:,}"


def _lines(data: bytes) -> int:
    """Lines as wc -l counts them, plus a last line without a newline."""
    return data.count(b"\n") + (1 if data and not data.endswith(b"\n") else 0)


# Everything that assemble.sh refuses, and the planning machine's other names.
SCRATCH = re.compile(r"/tmp/|scratchpad|/home/user|claude-0|\bplan2\b|sandbox2|sandbox/analyst-iv")
_PLANNING_DIRS = "work|ground|rebase|sections|status|base|base2|baseline2|baseline3|contract|extra|sandbox"
_PLANNING_REF = re.compile(r"(?<![\w./-])(?:" + _PLANNING_DIRS + r")/[\w./-]+")


def scratch_hits(text: str) -> list[tuple[int, str]]:
    """(line number, line) of every line that names a scratch or absolute path of the planning machine."""
    return [(n, ln.strip()[:120]) for n, ln in enumerate(text.split("\n"), 1) if SCRATCH.search(ln)]


def planning_refs(text: str) -> list[tuple[int, str]]:
    """(line number, reference) of paths into the planning workspace (work/..., ground/...): not in the repository."""
    return [(n, m.group(0)) for n, ln in enumerate(text.split("\n"), 1) for m in _PLANNING_REF.finditer(ln)]


# ----------------------------------------------------------------------------------------------- anchors

_FENCE_OPEN = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
_HEADING = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.*?)(?:[ \t]+#+)?[ \t]*$")


def _plain_heading(text: str) -> str:
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\[([^\]]*)\]\[[^\]]*\]", r"\1", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"(?<!\w)(__?)([^_]+)\1(?!\w)", r"\2", text)
    return text


def slug(heading_text: str) -> str:
    """GitHub's anchor of one heading: lower case, spaces to hyphens, punctuation (the em dash too) dropped."""
    out = []
    for ch in _plain_heading(heading_text).strip().lower():
        if ch == " ":
            out.append("-")
        elif ch in "-_" or unicodedata.category(ch)[0] in "LMN" or unicodedata.category(ch) == "Pc":
            out.append(ch)
    return "".join(out)


def _outside_fences(markdown: str):
    """Yield (line number, line) of the lines that are not inside a fenced code block (CommonMark rules)."""
    fence: tuple[str, int] | None = None
    for n, line in enumerate(markdown.split("\n"), 1):
        if fence is None:
            m = _FENCE_OPEN.match(line)
            if m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
                fence = (m.group(1)[0], len(m.group(1)))
                continue
            yield n, line
        elif re.match(r"^ {0,3}" + re.escape(fence[0]) + "{" + str(fence[1]) + r",}[ \t]*$", line):
            fence = None


def heading_anchors(markdown: str) -> list[tuple[int, str, str]]:
    """(level, heading text, anchor) of every heading outside fences; a repeated slug gets -1, -2 as on GitHub."""
    occurrences: dict[str, int] = {}
    found = []
    for _, line in _outside_fences(markdown):
        m = _HEADING.match(line)
        if not m:
            continue
        base = anchor = slug(m.group(2))
        while anchor in occurrences:
            occurrences[base] += 1
            anchor = f"{base}-{occurrences[base]}"
        occurrences[anchor] = 0
        found.append((len(m.group(1)), m.group(2), anchor))
    return found


def section_title(task) -> str:
    """The title in the heading of the task's section (`## Task T09 - title`), which is what a reader finds in the document;
    final.json's title when the section does not exist or its heading does not read so."""
    path = SECTIONS / f"{task.id}.md"
    if path.exists():
        m = re.match(r"^(?:Manual task|Task) " + task.id + r" \u2014 (.+)$", path.read_text(encoding="utf-8").split("\n", 1)[0].lstrip("# ").strip())
        if m:
            return m.group(1)
    return task.title


def anchor_link(label: str, heading: str) -> str:
    return f"[{label}](#{slug(heading)})"


# ----------------------------------------------------------------------------------------------- templates

_MARK = re.compile(r"\{\{([a-z][a-z0-9_]*)\}\}")
_ALLOWED_PHRASES = ("slice 1", "slice 2", "Analyst's IV")
_REFERENCE = re.compile(
    r"\b(?:contracts?|design|sections?|rows?|items?|steps?|slice|tasks?|layers?|revision)\s+\d+(?:\.\d+)*"
    r"(?:(?:,\s*|\s+(?:and|to)\s+)\d+(?:\.\d+)*)*",
    re.IGNORECASE,
)
_NUMBER = re.compile(r"(?<![\w.])\d[\d,.]*")


def typed_numbers(text: str, allow: tuple[str, ...] = ()) -> list[tuple[int, str]]:
    """(line number, digit run) of every number typed in template prose, after the exemptions listed above."""
    found = []
    for n, line in _outside_fences(text):
        line = re.sub(r"\{\{[a-z0-9_]+\}\}|`[^`]*`|<!--.*?-->|\]\([^)]*\)|https?://\S+", " ", line)
        line = re.sub(r"^\s*\d+[.)]\s", " ", line)
        line = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", " ", line)
        for phrase in _ALLOWED_PHRASES + tuple(allow):
            line = line.replace(phrase, " ")
        line = _REFERENCE.sub(" ", line)
        found.extend((n, m.group(0).rstrip(".,")) for m in _NUMBER.finditer(line))
    return found


def fill(template: str, values: dict[str, Any], allow: tuple[str, ...] = (), strict: bool = True,
         name: str = "template") -> str:
    """Replace {{name}} marks. Raises on a mark with no value, a value no mark uses, a non-str value, a malformed
    mark and (strict) a number typed in the template."""
    marks = set(_MARK.findall(template))
    if bad := sorted(k for k, v in values.items() if not isinstance(v, str)):
        raise TypeError(f"{name}: values must be str (register numbers with ctx.num/ctx.n): {bad}")
    if missing := sorted(marks - set(values)):
        raise KeyError(f"{name}: no value for the mark(s) {missing}")
    if unused := sorted(set(values) - marks):
        raise ValueError(f"{name}: value(s) that no mark uses: {unused}")
    if "{{" in _MARK.sub("", template) or "}}" in _MARK.sub("", template):
        raise ValueError(f"{name}: a malformed mark (marks are {{{{lower_snake}}}} with no spaces)")
    if strict and (typed := typed_numbers(template, allow)):
        shown = ", ".join(f"line {n}: {d!r}" for n, d in typed[:8])
        raise ValueError(f"{name}: number(s) typed in the template, make each a mark: {shown}")
    return _MARK.sub(lambda m: values[m.group(1)], template)


# ----------------------------------------------------------------------------------------------- the registry


class Num(str):
    """A formatted number (or registered text) that remembers its name and its raw value."""

    name: str
    value: Any

    def __new__(cls, text: str, name: str, value: Any) -> Self:
        obj = super().__new__(cls, text)
        obj.name, obj.value = name, value
        return obj


class Registry:
    """Every number used by a part: name -> value, how obtained, the parts that used it."""

    def __init__(self) -> None:
        self.entries: dict[str, dict[str, Any]] = {}

    def record(self, name: str, value: Any, how: str, part: str | None) -> None:
        if not re.fullmatch(r"[a-z][a-z0-9_]*", name):
            raise ValueError(f"number name {name!r} must be lower_snake")
        if not how.strip():
            raise ValueError(f"number {name!r}: say how it was obtained")
        entry = self.entries.setdefault(name, {"value": value, "how": how, "parts": []})
        if entry["value"] != value:
            raise ValueError(f"number {name!r} registered twice with values {entry['value']!r} and {value!r}")
        if part and part not in entry["parts"]:
            entry["parts"].append(part)

    def write(self, path: Path) -> None:
        body = {k: {**v, "parts": sorted(v["parts"])} for k, v in sorted(self.entries.items())}
        _atomic_write(path, json.dumps(body, indent=2, ensure_ascii=False, sort_keys=True) + "\n")


def _atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def write_part(stem: str, text: str) -> Path:
    """Write generated/<stem>.md with exactly one final newline (no CR, no NUL, no empty part)."""
    if "\r" in text or "\x00" in text:
        raise ValueError(f"part {stem}: a carriage return or a NUL in the text")
    body = text.strip("\n").rstrip()
    if not body:
        raise ValueError(f"part {stem}: empty")
    path = GENERATED / f"{stem}.md"
    _atomic_write(path, body + "\n")
    return path


# ----------------------------------------------------------------------------------------------- checks of a part


def _tool(name: str):
    """Import a plan tool (tools/<name>.py) without writing bytecode and with the plan environment defaulted."""
    os.environ.setdefault("PLAN_SANDBOX", str(SANDBOX))
    os.environ.setdefault("PLAN_BASELINE", str(P2 / "baseline3"))
    os.environ.setdefault("PLAN_CONTRACT", str(CONTRACT_COMMITTED))
    os.environ.setdefault("PLAN_PROJECT", "analyst-iv-diagnose")
    tools = str(P2 / "tools")
    if tools not in sys.path:
        sys.path.append(tools)
    return importlib.import_module(name)


def prose_problems(text: str) -> list[str]:
    """What check_sections.py says of the prose of a document (process phrases, contract numbers), line by line."""
    cs = _tool("check_sections")
    committed = cs.committed_numbers()
    if committed is None:
        raise FileNotFoundError(f"the committed contract is not at {CONTRACT_COMMITTED}")
    out = []
    for n, line in cs.prose_lines(text):
        out.extend(f"line {n}: process wording {m.group(0)!r}" for m in cs.PROCESS.finditer(line))
        for m in cs.CITE.finditer(line):
            out.extend(f"line {n}: 'contract {num}' is no section of the committed contract"
                       for num in re.findall(cs._NUM, m.group(1)) if num not in committed)
    return out


def part_problems(stem: str, text: str) -> list[str]:
    """Every reason the text of a part would fail an assemble.sh check, one line each ('' list when clean)."""
    rp = _tool("replay_plan")
    problems = [f"{stem}: line {n}: placeholder wording: {ln.strip()[:100]!r}"
                for n, ln in enumerate(text.split("\n"), 1) if rp.PLACEHOLDER.search(ln)]
    problems += [f"{stem}: line {n}: scratch path or planning machine name: {ln!r}" for n, ln in scratch_hits(text)]
    problems += [f"{stem}: {p}" for p in prose_problems(text)]
    for n, line in _outside_fences(text):
        if re.match(r"^## Task\b", line):
            problems.append(f"{stem}: line {n}: a heading '## Task' is read by the replay tool as a task section")
    for n, line in enumerate(text.split("\n"), 1):
        if re.match(r"^<!-- (file|patch|copy): ", line):
            problems.append(f"{stem}: line {n}: a file marker line in a part (it would be compared with the sandbox)")
        if "{{" in line or "}}" in line:
            problems.append(f"{stem}: line {n}: a template mark left over")
    return list(dict.fromkeys(problems))


def expected_parts() -> list[str]:
    """The stems of generated/*.md that assemble.sh puts in the document, in its order."""
    stems = re.findall(r"assembly/generated/([0-9][0-9a-z-]*)\.md", ASSEMBLE_SH.read_text(encoding="utf-8"))
    return list(dict.fromkeys(stems))


# ----------------------------------------------------------------------------------------------- final.json


@dataclass(frozen=True)
class Task:
    id: str
    title: str
    step: int
    layer: int
    cut: str
    risk: str
    risk_note: str
    depends_on: tuple[str, ...]
    source_files: tuple[str, ...]
    test_files: tuple[str, ...]
    modifies_existing: tuple[str, ...]
    copies: tuple[str, ...]
    contract_refs: tuple[str, ...]
    assertions: tuple[str, ...]
    behaviours_guarded: tuple[str, ...]
    demo: str
    est_source_lines: int
    est_test_lines: int
    writer_notes: str
    manual: bool

    @property
    def files_created(self) -> tuple[str, ...]:
        return self.source_files + self.test_files


@dataclass(frozen=True)
class Step:
    number: int
    tasks: tuple[str, ...]
    count: int
    what: str
    command: str
    assertions: str


@dataclass(frozen=True)
class Cut:
    last_task: str
    title: str
    step: int
    gives: str
    tasks_before: int
    tasks_after: int
    examples: int
    battery: int
    battery_total: int
    tests_recorded: int
    est_source_lines: int


@dataclass(frozen=True)
class Mutation:
    change: str
    caught: bool
    note: str
    kind: str


@dataclass(frozen=True)
class Result:
    id: str
    tests: int
    examples: int
    red_confirmed: bool
    green: bool
    ruff_clean: bool
    quote_check_clean: bool
    mutations: tuple[Mutation, ...]
    changes_in_result: tuple[str, ...]
    caught_in_result: int
    cuts: tuple[str, ...]
    contract_changes: tuple[dict, ...]
    deviations: tuple[str, ...]
    notes_for_later: tuple[str, ...]
    unverified: tuple[str, ...]

    @property
    def mutations_caught(self) -> int:
        return sum(m.caught for m in self.mutations)

    @property
    def mutations_not_caught(self) -> int:
        return len(self.mutations) - self.mutations_caught

    @property
    def record_differs(self) -> bool:
        mine = sorted(m.change for m in self.mutations)
        return (mine, self.mutations_caught) != (sorted(self.changes_in_result), self.caught_in_result)

    @property
    def mutations_in_result(self) -> int:
        return len(self.changes_in_result)


@dataclass(frozen=True)
class Amendment:
    number: int
    title: str
    text: str


def _kind(caught: bool, note: str) -> str:
    if caught:
        return "caught"
    if re.search(r"\bequivalent\b", note, re.IGNORECASE):
        return "equivalent"
    return "gap" if re.search(r"\bgap\b", note, re.IGNORECASE) else "other"


def _load_mutations(tid: str) -> tuple[Mutation, ...]:
    path = WORK / tid / "mutations.json"
    rows = read_json(path)
    if not isinstance(rows, list):
        raise TypeError(f"{path}: a list of {{change, caught, caught_by}} expected")
    out = []
    for i, row in enumerate(rows):
        ok = (isinstance(row, dict) and isinstance(row.get("change"), str)
              and isinstance(row.get("caught"), bool) and isinstance(row.get("caught_by"), str))
        if not ok:
            raise TypeError(f"{path}: entry {i} is not {{change: str, caught: bool, caught_by: str}}")
        note = scrub(row["caught_by"])
        out.append(Mutation(scrub(row["change"]), row["caught"], note, _kind(row["caught"], note)))
    return tuple(out)


def _load_result(tid: str) -> Result:
    raw = _scrub_json(read_json(STATUS / f"{tid}.result.json"))
    status_rows = raw["mutations"]
    return Result(
        id=tid, tests=raw["collected_tests"], examples=raw["examples_passing"], red_confirmed=raw["red_confirmed"],
        green=raw["green"], ruff_clean=raw["ruff_clean"], quote_check_clean=raw["quote_check_clean"],
        mutations=_load_mutations(tid), changes_in_result=tuple(r["change"] for r in status_rows),
        caught_in_result=sum(1 for r in status_rows if r.get("caught") is True), cuts=tuple(raw["cuts"]),
        contract_changes=tuple(raw["contract_changes"]), deviations=tuple(raw["deviations_from_task"]),
        notes_for_later=tuple(raw["notes_for_later_tasks"]), unverified=tuple(raw["unverified"]),
    )


def design_table(prefix: str) -> list[list[str]]:
    """Rows (header first, separator dropped) of the first table under the design heading '## <prefix> ...'."""
    lines = DESIGN.read_text(encoding="utf-8").split("\n")
    start = next((i for i, ln in enumerate(lines) if ln.startswith(f"## {prefix} ")), None)
    if start is None:
        raise ValueError(f"{DESIGN.name}: no heading '## {prefix} '")
    rows, seen = [], False
    for ln in lines[start + 1:]:
        if ln.startswith("|"):
            seen = True
            if re.fullmatch(r"\|[\s|:-]+\|", ln.strip()):
                continue
            rows.append([c.strip() for c in ln.strip()[1:-1].split(" | ")])
        elif seen or ln.startswith("## "):
            break
    if not rows or any(len(r) != len(rows[0]) for r in rows):
        raise ValueError(f"{DESIGN.name}: the table under '## {prefix} ' has rows of unequal width")
    return rows


def _build_tasks(raw: dict) -> tuple[list[Task], list[Step]]:
    tasks, seen = [], set()
    for t in raw["tasks"]:
        for dep in t["depends_on"]:
            if dep not in seen:
                raise ValueError(f"final.json: {t['id']} depends on {dep}, which is not an earlier task")
        if t["cut"] not in ("before", "after"):
            raise ValueError(f"final.json: {t['id']} has cut {t['cut']!r}")
        seen.add(t["id"])
        tasks.append(Task(
            id=t["id"], title=t["title"], step=t["step"], layer=t["layer"], cut=t["cut"], risk=t["risk"],
            risk_note=t["risk_note"], depends_on=tuple(t["depends_on"]), source_files=tuple(t["source_files"]),
            test_files=tuple(t["test_files"]), modifies_existing=tuple(t["modifies_existing"]),
            copies=tuple(t["copies"]), contract_refs=tuple(t["contract_refs"]), assertions=tuple(t["assertions"]),
            behaviours_guarded=tuple(t["behaviours_guarded"]), demo=t["demo"], est_source_lines=t["est_source_lines"],
            est_test_lines=t["est_test_lines"], writer_notes=t["writer_notes"],
            manual=t["title"].rstrip().endswith("(manual)"),
        ))
    if len(seen) != len(tasks):
        raise ValueError("final.json: duplicate task ids")
    cuts = [t.cut for t in tasks]
    if cuts != sorted(cuts, key=lambda c: c == "after"):
        raise ValueError("final.json: the tasks before the cut line are not a prefix of the task list")
    design = {int(r[0]): r for r in design_table("12.")[1:] if r[0].isdigit()}
    steps = []
    for number in sorted({t.step for t in tasks}):
        ids = tuple(t.id for t in tasks if t.step == number)
        row = design.get(number, ["", "", "", ""])
        steps.append(Step(number, ids, len(ids), row[1], row[2], row[3]))
    return tasks, steps


class Ctx:
    """Everything a part function may read. Cached; load order does not matter."""

    def __init__(self) -> None:
        self.registry = Registry()
        self.current: str | None = None
        self.templates_used: set[str] = set()

    # -- final.json -------------------------------------------------------------------------------------------
    @cached_property
    def final(self) -> dict:
        return _scrub_json(read_json(FINAL_JSON))

    @cached_property
    def _built(self) -> tuple[list[Task], list[Step]]:
        return _build_tasks(self.final)

    @property
    def tasks(self) -> list[Task]:
        return self._built[0]

    @property
    def steps(self) -> list[Step]:
        return self._built[1]

    def task(self, tid: str) -> Task:
        return next(t for t in self.tasks if t.id == tid)

    # -- result and mutation records --------------------------------------------------------------------------
    @cached_property
    def results(self) -> dict[str, Result]:
        found: dict[str, Result] = {}
        for t in self.tasks:
            has = (STATUS / f"{t.id}.result.json").exists()
            if t.manual == has:
                raise ValueError(f"{t.id}: manual={t.manual} but result record present={has}")
            if has:
                found[t.id] = _load_result(t.id)
        return found

    def result(self, tid: str) -> Result | None:
        return self.results.get(tid)

    @property
    def built_tasks(self) -> list[Task]:
        return [t for t in self.tasks if t.id in self.results]

    def mutation_totals(self) -> dict[str, int]:
        ms = [m for r in self.results.values() for m in r.mutations]
        kinds = Counter(m.kind for m in ms)
        return {"total": len(ms), "caught": kinds["caught"], "not_caught": len(ms) - kinds["caught"],
                "equivalent": kinds["equivalent"], "gap": kinds["gap"], "other": kinds["other"],
                "tasks": len(self.results)}

    # -- the cut line -----------------------------------------------------------------------------------------
    @cached_property
    def cut(self) -> Cut:
        before = [t for t in self.tasks if t.cut == "before"]
        last = before[-1]
        goal = self.final["header"]["goal"]
        m = re.search(r"cut line after step (\d+) \(([^)]+)\)", goal)
        if not m or int(m.group(1)) != last.step:
            raise ValueError(f"final.json header goal does not name the cut line after step {last.step}")
        battery = re.search(r"battery rows of contract 8\.7 after it: (\d+) of (\d+)", last.assertions[0])
        if not battery:
            raise ValueError(f"{last.id}: assertion 1 names no battery count")
        return Cut(
            last_task=last.id, title=last.title, step=last.step, gives=m.group(2), tasks_before=len(before),
            tasks_after=len(self.tasks) - len(before), examples=self.results[last.id].examples,
            battery=int(battery.group(1)), battery_total=int(battery.group(2)),
            tests_recorded=sum(self.results[t.id].tests for t in before),
            est_source_lines=sum(t.est_source_lines for t in before),
        )

    # -- contract amendments, design, gate, replay ------------------------------------------------------------
    @cached_property
    def amendments(self) -> list[Amendment]:
        return load_amendments()

    def design_table(self, prefix: str) -> list[list[str]]:
        return design_table(prefix)

    @cached_property
    def replay(self) -> dict | None:
        return load_replay()

    @property
    def review_exists(self) -> bool:
        return REVIEW_JSON.exists()

    def owner_questions(self, path: Path | None = None) -> list[dict]:
        return load_owner_questions(path, [t.id for t in self.tasks])

    def last_gate(self) -> dict | None:
        files = sorted(WORK.glob("gate-L*.out"), key=lambda p: p.stat().st_mtime)
        if not files:
            return None
        text = files[-1].read_text(encoding="utf-8", errors="replace")
        pytest_line = re.search(r"^pytest: (\d+) passed in ([\d.]+)s", text, re.MULTILINE)
        checks = [ln for ln in text.split("\n") if re.match(r"^(pytest|ruff|check_imports|check_headers [^:]+|copy markers in sections|gate): ", ln)]
        return {"name": files[-1].name, "passed": int(pytest_line.group(1)) if pytest_line else None,
                "seconds": float(pytest_line.group(2)) if pytest_line else None,
                "ruff_clean": bool(re.search(r"^ruff: All checks passed!", text, re.MULTILINE)),
                "gate_pass": bool(re.search(r"^gate: PASS$", text, re.MULTILINE)), "checks": checks}

    # -- sections ---------------------------------------------------------------------------------------------
    def section_stats(self, tid: str) -> dict[str, int]:
        cache = self.__dict__.setdefault("_section_stats", {})
        if tid not in cache:
            data = (SECTIONS / f"{tid}.md").read_bytes()
            try:
                kinds = [b.kind for b in _tool("replay_plan").parse(data.decode("utf-8"))]
            except SystemExit as exc:
                raise RuntimeError(f"sections/{tid}.md: {exc}") from exc
            cache[tid] = {"lines": _lines(data), "bytes": len(data), "files": kinds.count("file"),
                          "patches": kinds.count("patch"), "copies": kinds.count("copy"),
                          "commands": kinds.count("bash") + kinds.count("run"), "texts": kinds.count("text")}
        return cache[tid]

    def sections_total(self) -> dict[str, int]:
        stats = [self.section_stats(t.id) for t in self.tasks if (SECTIONS / f"{t.id}.md").exists()]
        return {k: sum(s[k] for s in stats) for k in ("lines", "bytes", "files", "patches", "copies", "commands", "texts")}

    # -- the sandbox ------------------------------------------------------------------------------------------
    @cached_property
    def measured(self) -> dict:
        return measure()

    # -- numbers and templates --------------------------------------------------------------------------------
    def num(self, name: str, value: Any, how: str, digits: int | None = None) -> Num:
        if isinstance(value, bool):
            raise TypeError(f"number {name!r}: a bool is not a number")
        if isinstance(value, int):
            text = f"{value:,}"
        elif isinstance(value, float):
            if digits is None:
                raise ValueError(f"number {name!r}: a float needs digits=")
            text = f"{value:,.{digits}f}"
        elif isinstance(value, str):
            text = value
        else:
            raise TypeError(f"number {name!r}: int, float or str expected, got {type(value).__name__}")
        self.registry.record(name, value, how, self.current)
        return Num(text, name, value)

    def n(self, name: str) -> Num:
        """A standard number (see the docstring); only the record it needs is read."""
        if name not in STANDARD:
            raise KeyError(f"no standard number {name!r}; known: {sorted(STANDARD)}")
        getter, how = STANDARD[name]
        return self.num(name, getter(self), how)

    def template(self, name: str) -> str:
        path = TEMPLATES / f"{name}.md"
        if not path.exists():
            raise FileNotFoundError(f"no template assembly/templates/{name}.md")
        self.templates_used.add(name)
        return path.read_text(encoding="utf-8")

    def fill(self, name: str, values: dict[str, Any], allow: tuple[str, ...] = (), strict: bool = True) -> str:
        """Fill assembly/templates/<name>.md (name without .md) with `values` (module-level `fill` does the work)."""
        for v in values.values():
            if isinstance(v, Num):  # note which part uses which number (it was recorded when it was made)
                self.registry.record(v.name, v.value, self.registry.entries[v.name]["how"], self.current)
        return fill(self.template(name), values, allow, strict, name=f"template {name}")


def _contract_count(ctx: Ctx) -> int:
    for t in ctx.tasks:
        for a in t.assertions:
            if m := re.search(r"the contract's own count is (\d+)", a):
                return int(m.group(1))
    raise ValueError("no task assertion states the contract's own example count")


def _gate(ctx: Ctx) -> int:
    gate = ctx.last_gate()
    if not gate or gate["passed"] is None:
        raise ValueError("no work/gate-L*.out with a 'pytest: N passed' line")
    return gate["passed"]


# name -> (getter(ctx), how). Each getter reads only what it needs.
STANDARD: dict[str, tuple[Any, str]] = {
    "tasks_total": (lambda c: len(c.tasks), "number of tasks in final.json"),
    "tasks_built": (lambda c: len(c.results), "tasks of final.json that have a status/Tnn.result.json (every task but the manual one)"),
    "tasks_manual": (lambda c: sum(t.manual for t in c.tasks), "tasks of final.json whose title ends with '(manual)'"),
    "steps_total": (lambda c: len(c.steps), "distinct 'step' values of the tasks in final.json"),
    "cut_task": (lambda c: c.cut.last_task, "the last task of final.json with cut 'before'"),
    "cut_step": (lambda c: c.cut.step, "step of the cut task in final.json (the header goal names the same step)"),
    "tasks_before_cut": (lambda c: c.cut.tasks_before, "tasks of final.json with cut 'before'"),
    "tasks_after_cut": (lambda c: c.cut.tasks_after, "tasks of final.json with cut 'after'"),
    "cut_examples": (lambda c: c.cut.examples, "examples_passing of the cut task's result record"),
    "cut_battery": (lambda c: c.cut.battery, "battery rows passed after the cut task, from its first assertion in final.json"),
    "battery_total": (lambda c: c.cut.battery_total, "battery rows of the contract, from the same assertion"),
    "examples_final": (lambda c: c.results[c.built_tasks[-1].id].examples, "examples_passing of the last built task's result record"),
    "examples_contract": (_contract_count, "the count the contract states, from the assertion of the manual task in final.json"),
    "tests_collected": (lambda c: c.measured["tests_collected"], "pytest --collect-only -q over the built project tree (assembly/data/measured.json)"),
    "tests_recorded_sum": (lambda c: sum(r.tests for r in c.results.values()), "sum of collected_tests of the result records (each writer's count at the time; later tasks add tests to earlier files, so this is not the total)"),
    "source_files": (lambda c: c.measured["source_files"], "python files under src/analyst_iv_diagnose of the built tree"),
    "source_lines": (lambda c: c.measured["source_lines"], "newlines in those files (wc -l)"),
    "test_py_files": (lambda c: c.measured["test_py_files"], "python files under tests of the built tree"),
    "test_py_lines": (lambda c: c.measured["test_py_lines"], "newlines in those files (wc -l)"),
    "test_data_files": (lambda c: c.measured["test_data_files"], "non-python files under tests of the built tree"),
    "rules_rows": (lambda c: c.measured["rules_rows"], "rows (list items) of tests/data/rules/*.json of the built tree"),
    "rules_pass": (lambda c: c.measured["rules_pass"], "rows with ok true"),
    "rules_fail": (lambda c: c.measured["rules_fail"], "rows with ok false"),
    "rules_battery": (lambda c: c.measured["rules_battery"], "rows with a 'battery' field"),
    "forms": (lambda c: c.measured["forms"], "forms of tests/data/forms/*.json whose class is not a marker variant"),
    "marker_variants": (lambda c: c.measured["marker_variants"], "forms of tests/data/forms/*.json whose class starts with marker_variant"),
    "mutations_total": (lambda c: c.mutation_totals()["total"], "entries of work/Tnn/mutations.json over all tasks"),
    "mutations_caught": (lambda c: c.mutation_totals()["caught"], "of those, entries with caught true"),
    "mutations_not_caught": (lambda c: c.mutation_totals()["not_caught"], "of those, entries with caught false"),
    "mutations_equivalent": (lambda c: c.mutation_totals()["equivalent"], "not caught, and the writer's note says 'equivalent'"),
    "amendments": (lambda c: len(c.amendments), "numbered items of section 14 of contract/CONTRACT.md"),
    "planning_decisions": (lambda c: len(c.final["decisions"]), "entries of 'decisions' in final.json"),
    "spec_refinements": (lambda c: len(c.final["spec_refinements"]), "entries of 'spec_refinements' in final.json"),
    "section_lines": (lambda c: c.sections_total()["lines"], "newlines of sections/Tnn.md for every task that has a section file"),
    "blocks_files": (lambda c: c.sections_total()["files"], "file blocks of those sections, counted by the replay tool's parser"),
    "blocks_patches": (lambda c: c.sections_total()["patches"], "patch blocks of those sections (replay parser)"),
    "blocks_copies": (lambda c: c.sections_total()["copies"], "copy blocks of those sections (replay parser)"),
    "blocks_commands": (lambda c: c.sections_total()["commands"], "bash blocks and '$ ' blocks of those sections (replay parser)"),
    "est_source_lines_total": (lambda c: sum(t.est_source_lines for t in c.tasks), "sum of est_source_lines of final.json (an estimate of the plan, not a measurement)"),
    "est_source_lines_before_cut": (lambda c: c.cut.est_source_lines, "same, tasks before the cut line"),
    "gate_passed": (_gate, "the pytest count of the newest work/gate-L*.out"),
}


# ----------------------------------------------------------------------------------------------- amendments


def load_amendments(path: Path = CONTRACT_AMENDED) -> list[Amendment]:
    """The numbered items of section 14 of CONTRACT.md as (number, title, text)."""
    lines = path.read_text(encoding="utf-8").split("\n")
    start = next((i for i, ln in enumerate(lines) if ln.startswith("## 14.")), None)
    if start is None:
        raise ValueError(f"{path.name}: no section '## 14.'")
    chunks: list[str] = []
    for ln in lines[start + 1:]:
        if ln.startswith("## "):
            break
        if re.match(r"^\d+\. ", ln):
            chunks.append(ln.strip())
        elif chunks and ln.strip():
            chunks[-1] += " " + ln.strip()
    items: list[list[Any]] = []
    for chunk in chunks:
        m = re.match(r"^(\d+)\. \*\*(.+?)\*\*\s*(.*)$", chunk)
        if not m:
            raise ValueError(f"{path.name}: item {chunk[:40]!r} does not start with a bold title")
        items.append([int(m.group(1)), m.group(2).strip().rstrip("."), m.group(3).strip()])
    if [i[0] for i in items] != list(range(1, len(items) + 1)) or not items:
        raise ValueError(f"{path.name}: the items of section 14 are not numbered 1..n in order: {[i[0] for i in items]}")
    if any(not i[2] for i in items):
        raise ValueError(f"{path.name}: an item of section 14 has no text")
    return [Amendment(i[0], scrub(i[1]), scrub(i[2])) for i in items]


# ----------------------------------------------------------------------------------------------- data files

# the statuses of a question that lists no options, no recommendation and no built option
NO_OPTIONS = ("answered", "closed", "withdrawn")

OWNER_QUESTION_SCHEMA = {
    "id": "Q<n>", "heading": "str, starts with '<id>. '", "summary": "str",
    "status": "open | answered | default | closed | withdrawn",
    "answer": "str, or null when open", "recommended": "str (non-empty when open)",
    "built": "str: the label of the option the plan builds meanwhile ('' when answered, closed or withdrawn)",
    "options": "[{label: str, effect: str}] (at least two when open)", "affects": "[task id]", "source": "str",
}


def validate_owner_questions(items: Any, task_ids: list[str]) -> list[dict]:
    problems: list[str] = []
    if not isinstance(items, list) or not items:
        raise ValueError("owner_questions.json: a non-empty list of objects expected")
    ids, headings = set(), set()
    for i, q in enumerate(items):
        where = f"owner_questions.json[{i}]"
        if not isinstance(q, dict):
            problems.append(f"{where}: not an object")
            continue
        if set(q) != set(OWNER_QUESTION_SCHEMA):
            problems.append(f"{where}: keys must be exactly {sorted(OWNER_QUESTION_SCHEMA)}, got {sorted(q)}")
            continue
        qid = q["id"]
        where = f"owner_questions.json {qid!r}"
        if not (isinstance(qid, str) and re.fullmatch(r"Q\d+", qid)) or qid in ids:
            problems.append(f"{where}: id must be unique and Q<number>")
        ids.add(qid)
        if not (isinstance(q["heading"], str) and q["heading"].startswith(f"{qid}. ") and len(q["heading"]) > len(qid) + 2):
            problems.append(f"{where}: heading must start with '{qid}. ' and say the question")
        if q["heading"] in headings:
            problems.append(f"{where}: heading used twice")
        headings.add(q["heading"])
        for key in ("summary", "source"):
            if not (isinstance(q[key], str) and q[key].strip()):
                problems.append(f"{where}: {key} must be a non-empty string")
        if q["status"] not in ("open", "default", *NO_OPTIONS):
            problems.append(f"{where}: status must be open, default, answered, closed or withdrawn")
        if (q["status"] == "open") != (q["answer"] is None) or (q["answer"] is not None and not (isinstance(q["answer"], str) and q["answer"].strip())):
            problems.append(f"{where}: answer is null exactly when status is open, otherwise non-empty text")
        if not isinstance(q["recommended"], str) or (q["status"] == "open" and not q["recommended"].strip()):
            problems.append(f"{where}: recommended must be text (non-empty when open)")
        if not isinstance(q["built"], str) or (q["status"] in NO_OPTIONS) != (q["built"] == ""):
            problems.append(f"{where}: built is the label of an option, and empty exactly when the question is answered, closed or withdrawn")
        opts = q["options"]
        if not (isinstance(opts, list) and all(isinstance(o, dict) and set(o) == {"label", "effect"}
                                                 and all(isinstance(v, str) and v.strip() for v in o.values()) for o in opts)):
            problems.append(f"{where}: options must be a list of {{label, effect}} with text")
        elif q["status"] == "open" and len(opts) < 2:
            problems.append(f"{where}: an open question needs at least two options")
        elif q["built"] and q["built"] not in [o["label"] for o in opts]:
            problems.append(f"{where}: built must be the label of one of the options")
        if not (isinstance(q["affects"], list) and all(a in task_ids for a in q["affects"])):
            problems.append(f"{where}: affects must be a list of task ids of final.json")
        for key, val in q.items():
            if isinstance(val, str) and SCRATCH.search(val):
                problems.append(f"{where}: {key} names a scratch path")
    if problems:
        raise ValueError("owner_questions.json is invalid:\n  " + "\n  ".join(problems))
    return items


def load_owner_questions(path: Path | None = None, task_ids: list[str] | None = None) -> list[dict]:
    path = path or OWNER_QUESTIONS
    if not path.exists():
        raise FileNotFoundError(f"{path} is not written yet (the closing writer writes it; schema in common.py)")
    ids = task_ids if task_ids is not None else [t["id"] for t in read_json(FINAL_JSON)["tasks"]]
    return validate_owner_questions(read_json(path), ids)


def save_owner_questions(items: list[dict], path: Path | None = None) -> Path:
    path = path or OWNER_QUESTIONS
    validate_owner_questions(items, [t["id"] for t in read_json(FINAL_JSON)["tasks"]])
    _atomic_write(path, json.dumps(items, indent=2, ensure_ascii=False) + "\n")
    return path


def load_replay(path: Path = REPLAY_JSON) -> dict | None:
    """data/replay.json (the lead writes it after a whole-plan replay) or None; validated when present."""
    if not path.exists():
        return None
    data = read_json(path)
    ints = ("tasks", "blocks", "files", "patches", "commands", "fatal", "soft_differences", "suite_passed")
    if not (isinstance(data, dict) and isinstance(data.get("date"), str)
            and all(isinstance(data.get(k), int) and not isinstance(data.get(k), bool) for k in ints)):
        raise ValueError(f"{path.name}: needs date (str) and ints {ints}")
    return data


# ----------------------------------------------------------------------------------------------- the sandbox tree

_SKIP_PARTS = {"__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache", ".venv"}


def _tree_files(sub: str) -> list[Path]:
    root = PROJECT_DIR / sub
    return sorted(p for p in root.rglob("*") if p.is_file() and p.suffix != ".pyc"
                  and not (_SKIP_PARTS & set(p.relative_to(PROJECT_DIR).parts))
                  and not any(part.endswith(".egg-info") for part in p.relative_to(PROJECT_DIR).parts))


def fingerprint() -> str:
    """sha256 over the path and content of every file of src/, tests/ and pyproject.toml (nothing is written)."""
    h = hashlib.sha256(f"schema {MEASURE_SCHEMA}\n".encode())
    for p in _tree_files("src") + _tree_files("tests") + [PROJECT_DIR / "pyproject.toml"]:
        h.update(p.relative_to(PROJECT_DIR).as_posix().encode() + b"\0" + hashlib.sha256(p.read_bytes()).digest() + b"\n")
    return h.hexdigest()


def _collect() -> tuple[dict[str, int], str, str]:
    py = Path(os.environ.get("PLAN_PYTHON") or PROJECT_DIR / ".venv/bin/python")
    if not py.exists():
        raise FileNotFoundError(f"the project's python is not at {py} (set PLAN_PYTHON)")
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTEST_ADDOPTS="-p no:cacheprovider")
    proc = subprocess.run([str(py), "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider"],
                          cwd=PROJECT_DIR, env=env, capture_output=True, text=True, timeout=900, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"pytest --collect-only failed with status {proc.returncode}:\n{proc.stdout[-1500:]}{proc.stderr[-500:]}")
    by_file: dict[str, int] = {}
    for line in proc.stdout.split("\n"):
        if m := re.match(r"^([\w/.-]+\.py)::", line):
            by_file[m.group(1)] = by_file.get(m.group(1), 0) + 1
    said = re.findall(r"^(\d+) tests? collected", proc.stdout, re.MULTILINE)
    if not said or int(said[-1]) != sum(by_file.values()):
        raise RuntimeError(f"collected lines ({sum(by_file.values())}) differ from the summary line {said}")
    versions = subprocess.run([str(py), "-c", "import sys, pytest; print(sys.version.split()[0], pytest.__version__)"],
                              capture_output=True, text=True, env=env, check=False).stdout.split()
    return by_file, versions[0] if versions else "?", versions[1] if len(versions) > 1 else "?"


_LEDGER_SCRIPT = """
import json
import sys
from pathlib import Path

from analyst_iv.proposers import ReplayProposer

from analyst_iv_diagnose.diagnose import LEDGER_CHARACTERS, DiagnoseRequest, prepare
from analyst_iv_diagnose.premise import run_premise
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS

mapping = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["mapping"]
core = {"header": "header.md", "brief": "brief.md", "breakdown": "breakdown.csv", "changelog": "changelog.csv"}
case = core | {"players": "players.csv", "retention": "retention.csv"}
six_weeks = core | {"retention": "retention6w.csv"}


def size(roles):
    request = DiagnoseRequest(paths={r: str(Path("case") / f) for r, f in roles.items()}, current=None, base=None,
                              no_model=False, max_repairs=DEFAULT_MAX_REPAIRS)
    quotes, _ = run_premise(prepare(request).inputs.ledger, ReplayProposer({"mapping": mapping}),
                            metric="Daily active players", max_repairs=DEFAULT_MAX_REPAIRS)
    ledger = prepare(request, quotes).ledger
    return {"entries": len(ledger.entries), "characters": len(ledger.render())}


print(json.dumps({"case": size(case), "six_weeks": size(six_weeks), "limit": LEDGER_CHARACTERS}))
"""


def _ledger_size() -> dict:
    """The rendered ledger that a draft call carries, for the case with every input and for the six-week input (the runs
    of the manual task), with the premise entries that the saved premise answer of tests/replays/clean.json gives (a
    live premise adds entries of its own): the package's own `prepare`, run in a temporary folder outside the built tree,
    on the files that the case's own scripts write there."""
    py = Path(os.environ.get("PLAN_PYTHON") or PROJECT_DIR / ".venv/bin/python")
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    tmp = Path(tempfile.mkdtemp(prefix="ledger-size-", dir=WORK))
    try:
        for script in ("make_files.py", "gen_retention.py"):
            proc = subprocess.run([str(py), str(PROJECT_DIR / "tests" / "case" / script), "case"], cwd=tmp, env=env,
                                  capture_output=True, text=True, timeout=300, check=False)
            if proc.returncode != 0:
                raise RuntimeError(f"tests/case/{script} failed: {proc.stderr[-500:]}")
        clean = PROJECT_DIR / "tests" / "replays" / "clean.json"
        proc = subprocess.run([str(py), "-c", _LEDGER_SCRIPT, str(clean)], cwd=tmp, env=env, capture_output=True, text=True,
                              timeout=300, check=False)
        if proc.returncode != 0:
            raise RuntimeError(f"measuring the ledger failed: {proc.stderr[-500:]}")
        return json.loads(proc.stdout.strip().split("\n")[-1])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _modules() -> tuple[list[dict], list[str]]:
    mods, imports = [], set()
    src = PROJECT_DIR / "src"
    for p in _tree_files("src"):
        if p.suffix != ".py":
            continue
        tree = ast.parse(p.read_text(encoding="utf-8"))
        doc = ast.get_docstring(tree) or ""
        rel = p.relative_to(src)
        name = ".".join(rel.with_suffix("").parts)
        name = name.removesuffix(".__init__")
        mods.append({"module": name, "path": "analyst-iv-diagnose/src/" + rel.as_posix(),
                     "lines": _lines(p.read_bytes()), "summary": doc.split("\n")[0].strip(), "doc": doc})
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module and re.fullmatch(r"analyst_iv(\..+)?", node.module):
                imports.update(f"{node.module}.{a.name}" for a in node.names)
            elif isinstance(node, ast.Import):
                imports.update(a.name for a in node.names if re.fullmatch(r"analyst_iv(\..+)?", a.name))
    return mods, sorted(imports)


def _data_stats() -> dict[str, int]:
    rows = [r for p in sorted((PROJECT_DIR / "tests/data/rules").glob("*.json")) for r in read_json(p)]
    forms = [f for p in sorted((PROJECT_DIR / "tests/data/forms").glob("*.json")) for f in read_json(p)["forms"]]
    variants = sum(1 for f in forms if f["class"].startswith("marker_variant"))
    return {"rules_rows": len(rows), "rules_pass": sum(1 for r in rows if r["ok"] is True),
            "rules_fail": sum(1 for r in rows if r["ok"] is False), "rules_battery": sum(1 for r in rows if "battery" in r),
            "rules_files": len(list((PROJECT_DIR / "tests/data/rules").glob("*.json"))), "forms": len(forms) - variants,
            "marker_variants": variants, "forms_files": len(list((PROJECT_DIR / "tests/data/forms").glob("*.json")))}


def measure(force: bool = False) -> dict:
    """Statistics of the built tree, cached in data/measured.json under the fingerprint of src/, tests/, pyproject."""
    fp = fingerprint()
    if not force and MEASURED.exists():
        cached = read_json(MEASURED)
        if cached.get("fingerprint") == fp and cached.get("schema") == MEASURE_SCHEMA:
            return cached
    by_file, py_version, pytest_version = _collect()
    src = [p for p in _tree_files("src") if p.suffix == ".py"]
    tests = [p for p in _tree_files("tests") if p.suffix == ".py"]
    mods, imports = _modules()
    project = tomllib.loads((PROJECT_DIR / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    result = {
        "schema": MEASURE_SCHEMA, "fingerprint": fp, "python": py_version, "pytest": pytest_version,
        "how": f"pytest --collect-only -q in the built project (Python {py_version}, pytest {pytest_version}); "
               "files and lines counted on src/ and tests/; rows and forms counted in tests/data; the ledger of a draft call (the case, and the six-week input) rendered by the "
               "package's own prepare() in a temporary folder, with the premise of the saved clean replay",
        "tests_collected": sum(by_file.values()), "tests_by_file": dict(sorted(by_file.items())),
        "source_files": len(src), "source_lines": sum(_lines(p.read_bytes()) for p in src),
        "test_py_files": len(tests), "test_py_lines": sum(_lines(p.read_bytes()) for p in tests),
        "test_data_files": len([p for p in _tree_files("tests") if p.suffix != ".py"]),
        **_data_stats(), "modules": mods, "slice1_imports": imports, "ledger_case": _ledger_size(),
        "pyproject": {"name": project["name"], "version": project["version"], "requires_python": project["requires-python"],
                      "dependencies": project.get("dependencies", []),
                      "dev": project.get("optional-dependencies", {}).get("dev", []), "scripts": project.get("scripts", {})},
    }
    _atomic_write(MEASURED, json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True) + "\n")
    return result


def make_ctx() -> Ctx:
    return Ctx()
