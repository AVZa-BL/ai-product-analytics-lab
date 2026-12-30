#!/usr/bin/env python3
"""Lint of the assembled plan document: headings, links, wording. usage: lint_document.py DOCUMENT.md

Exit 0 when the document is clean, 1 when not; one line for each problem, `LINT <kind> DOCUMENT:LINE: message`
(at most CAP lines for a kind, then a count), and a last line that counts them. assemble.sh runs it as check 4,
after the scratch-path grep (check 1), check_sections (2) and the replay lint (3), which this file does not repeat.

What it checks, and nothing else:
  front     the nine front-matter H2 headings stand once each, in order, before the first task.
  closing   the closing headings stand once each, in order, after the last task: Verification evidence, a heading of
            the mutation table, the review (only when assembly/data/review.json exists), Decisions made while planning,
            Refinements of the design spec, What is not verified, Decisions for the owner.
  task      every task of final.json has exactly one H2, in final.json's order, with its id and title:
            `## Task Tnn - title`, `## Manual task Tnn - title` for a title that ends in "(manual)" (a built task whose
            heading differs from final.json in the words of the title only is a `note`, printed and not counted); no other H2
            stands between the first task and the closing headings (the replay tool would end the task there).
  step      a built task has the six H3 of every built section (Step 1, 2, 3, 4, "Step 5, evidence ...", Step 6) and
            no other heading; a manual task has `### Step N - ...` numbered from 1 without gaps, and no other heading.
  index     each task has exactly one row of the table under "Index of the tasks", whose first cell is its id and
            which links to the task's own heading.
  link      every `](#anchor)` resolves to one heading (not to a slug that two headings share); every relative file
            link resolves in the repository, from analyst-iv-diagnose/docs/plans/, or to a file that the document's own
            `<!-- file: -->` / `<!-- copy: -->` blocks create, or to the document itself; a `.md` target with a
            fragment must hold that heading; http(s) and mailto links are not followed.
  rows      each index row agrees with final.json (step, layer, depends on, part, risk) and with the document's own blocks:
            what it lists under Creates and Changes is what the task's section quotes first, quotes again or patches,
            and what it deletes is what the section's Delete line names; the tasks that the section's own `**Depends on.**`
            line names (a range `Tnn to Tmm` counts every task of it) are the tasks of the index row's Depends on cell.
  earlier   Step 5 of a task that the table of the mutation evidence says was tried on the earlier base says so (and says
            that only some of the changes were repeated when the table does), and Step 5 of the others does not.
  tree      every file of the built tree that is not in the baseline, differs from it or is missing from it is
            written, patched or deleted by a block of the document (only when the tree and PLAN_BASELINE exist).
  script    the extraction script of "For the executor" reads the same file and patch blocks as the replay tool, and,
            run in copies of the baseline, prints what the document says it prints for the first task and writes
            or patches every file of the tree as the tree holds it.
  owner     the "For the owner" box stays within OWNER_WORDS words and names no task id but T00, the last built task, the
            manual task and the task at the cut line (decision F2 of decisions.txt).
  wording   in prose (outside fences, code spans and quotations; the whole document): TODO, TBD, FIXME, XXX, an angle
            placeholder, the first person singular, scratch or machine wording. In the front and closing parts
            (not the task sections): `{{` anywhere, and the stale terms of tools/stale_terms.sh. A leftover embed
            marker (@@INCLUDE ...) is an error anywhere. The code of a task section is not read for wording: it holds
            `{{` of CI files and domain words such as "session" legitimately.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path
from urllib.parse import unquote

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402  (the shared loaders: headings, anchors, final.json, the repository path)

CAP = 25
OWNER_WORDS = 1100
TREE_SKIP = {".venv", "__pycache__", ".pytest_cache", ".ruff_cache", ".mutation", ".git", "node_modules"}
DELETE_LINE = re.compile(r"^- Delete[^:\n]*:(.*)$", re.M)
PLANS_DIR = "analyst-iv-diagnose/docs/plans"
FRONT = ["Goal", "For the owner", "Architecture", "Tech stack", "Environment", "For the executor",
         "Glossary and labels", "Index of the tasks", "How to review this plan"]
# the closing headings in order; a regex for the headings whose exact words belong to the part writers
CLOSING = [("Verification evidence", r"Verification evidence"),
           ("a heading of the mutation table", r".*\bmutation\b.*"),
           ("the review", r".*\b(review|critique)\b.*"),
           ("Decisions made while planning", r"Decisions made while planning"),
           ("Refinements of the design spec", r"Refinements of the design spec"),
           ("What is not verified", r"What is not verified"),
           ("Decisions for the owner", r"Decisions for the owner")]
BUILT_STEPS = ["Step 1 — ", "Step 2 — ", "Step 3 — ", "Step 4 — ", "Step 5, ", "Step 6 — "]

LINK = re.compile(r"\[[^\[\]]*\]\(\s*<?([^()\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
CODE_SPAN = re.compile(r"(`+)(?:(?!\1).)+?\1")
QUOTED = re.compile(r"\"[^\"\n]*\"|“[^”\n]*”")
PLACEHOLDER = re.compile(r"\b(?:TODO|TBD|FIXME|XXX)\b|<\s*(?:fill|insert|your|to be|tbd|todo|placeholder|xxx)\b[^>]*>",
                         re.I)
FIRST_PERSON = re.compile(r"(?-i:(?<![\w/.\-])I(?![\w/.\-]))|\b(?:my|mine|myself|me)\b", re.I)
MACHINE = re.compile(r"\bsandbox\d*\b|\bscratch(?:pad)?\b(?<!from scratch)|\bworkspace\b|\bcontainer\b"
                     r"|\b(?:cloud|chat|planning|this) session\b", re.I)
EMBED = re.compile(r"^@@(?:FILE|INCLUDE|RUN|CMD|PATCH|COPY|MUTATIONS)\b")
MARKER = re.compile(r"^<!-- (?:file|patch): (\S+) -->\s*$")
COPYMARK = re.compile(r"^<!-- copy: (\S+) from (\S+) -->\s*$")
TASK_H2 = re.compile(r"^(Manual task|Task) (T\d+) — (.*)$")


def _stale_terms() -> tuple[re.Pattern[str] | None, str]:
    """The pattern and the allowed line of tools/stale_terms.sh, so that the list lives in one place."""
    path = common.P2 / "tools" / "stale_terms.sh"
    if not path.exists():
        return None, ""
    text = path.read_text(encoding="utf-8")
    pat = re.search(r"^pat='(.*)'$", text, re.M)
    allowed = re.search(r"grep -v '([^']+)'", text)
    return (re.compile(pat.group(1)) if pat else None), (allowed.group(1) if allowed else "")


def _install_name() -> str:
    """File name that assemble.sh gives the installed document: a relative link may point to it."""
    sh = common.ASSEMBLE_SH
    found = re.search(r"^name=(\S+)$", sh.read_text(encoding="utf-8"), re.M) if sh.exists() else None
    return found.group(1) if found else ""


class Lint:
    def __init__(self, path: Path):
        self.name = str(path)
        self.text = path.read_text(encoding="utf-8")
        self.lines = self.text.split("\n")
        self.problems: list[tuple[str, int, str]] = []
        self.notes: list[tuple[int, str]] = []
        self.heads = []  # (line, level, text, anchor), outside fences
        heads = []
        for n, line in common._outside_fences(self.text):
            m = common._HEADING.match(line)
            if m:
                heads.append((n, len(m.group(1)), m.group(2)))
        anchors = common.heading_anchors(self.text)
        assert len(heads) == len(anchors)
        self.heads = [(n, lvl, txt, a[2]) for (n, lvl, txt), a in zip(heads, anchors)]
        self.base_count = Counter(common.slug(txt) for _, _, txt, _ in self.heads)
        self.by_anchor = {a: (n, txt) for n, _, txt, a in self.heads}
        self.tasks = common.read_json(common.FINAL_JSON)["tasks"]

    def bad(self, kind: str, line: int, message: str) -> None:
        self.problems.append((kind, line, message))

    # ------------------------------------------------------------------------------------------ headings
    def h2(self) -> list[tuple[int, str]]:
        return [(n, txt) for n, lvl, txt, _ in self.heads if lvl == 2]

    def check_structure(self) -> tuple[int, int]:
        """Front, tasks, closing. Returns (line of the first task heading, line of the first closing heading)."""
        h2 = self.h2()
        task_lines = {}  # id -> [line, ...]
        for n, txt in h2:
            m = TASK_H2.match(txt)
            if m or re.match(r"^(Manual task|Task)\b", txt):
                if not m:
                    self.bad("task", n, f"a task heading that is not `## Task Tnn — title`: {txt!r}")
                    continue
                task_lines.setdefault(m.group(2), []).append(n)
        final_ids = [t["id"] for t in self.tasks]
        for tid in task_lines:
            if tid not in final_ids:
                self.bad("task", task_lines[tid][0], f"{tid} has a section but is not a task of final.json")
        first_task = last_task = 0
        order = []
        for t in self.tasks:
            manual = t["title"].rstrip().endswith("(manual)")
            expected = f"{'Manual task' if manual else 'Task'} {t['id']} — {t['title']}"
            lines = task_lines.get(t["id"], [])
            if not lines:
                self.bad("task", 0, f"{t['id']}: no section heading; expected `## {expected}`")
                continue
            if len(lines) > 1:
                self.bad("task", lines[1], f"{t['id']}: {len(lines)} section headings (lines {', '.join(map(str, lines))})")
            text = next(txt for n, txt in h2 if n == lines[0])
            if text != expected:
                kept = expected.split(" — ", 1)[0] + " — "
                if text.startswith(kept) and not manual:
                    # the section and final.json name the same task and differ in the words of the title only: the
                    # document is consistent (the index shows the heading), the record is not; a note, not a failure
                    self.notes.append((lines[0], f"{t['id']}: the heading is `## {text}`, final.json says `## {expected}`; "
                                                 "align the section (and its commit message) or final.json"))
                else:
                    self.bad("task", lines[0], f"{t['id']}: heading is `## {text}`, final.json says `## {expected}`")
            order.append((lines[0], t["id"]))
            first_task = min(first_task or lines[0], lines[0])
            last_task = max(last_task, lines[0])
        for (a, ida), (b, idb) in zip(order, order[1:]):
            if b < a:
                self.bad("task", b, f"{idb} stands before {ida}; final.json orders {ida} first")
        if not first_task:
            return 0, 0
        # the first H2 after the last task section that is not a task heading opens the closing part
        closing = next((n for n, txt in h2 if n > last_task and not TASK_H2.match(txt)), 0)
        region_end = closing or len(self.lines) + 1
        for n, txt in h2:
            if first_task < n < region_end and not TASK_H2.match(txt):
                self.bad("task", n, f"heading `## {txt}` stands among the task sections; "
                                    "the replay tool ends the task at any H2")
        self.check_front(first_task)
        self.check_closing(last_task, closing)
        self.check_steps(order, region_end)
        return first_task, closing

    def check_front(self, first_task: int) -> None:
        got = [(n, txt) for n, txt in self.h2() if n < first_task]
        names = [txt for _, txt in got]
        at = got[0][0] if got else 1
        for want in FRONT:
            if names.count(want) != 1:
                self.bad("front", at, f"front heading `## {want}` stands {names.count(want)} times, not once")
        seen = list(dict.fromkeys(t for t in names if t in FRONT))
        if seen != [t for t in FRONT if t in seen]:
            self.bad("front", at, "front headings are not in order: " + "; ".join(seen))

    def check_closing(self, last_task: int, closing: int) -> None:
        if not closing:
            self.bad("closing", len(self.lines), "no heading after the last task section")
            return
        heads = [(n, lvl, txt) for n, lvl, txt, _ in self.heads if n >= closing and lvl in (2, 3)]
        at = closing - 1
        for label, pattern in CLOSING:
            if label == "the review" and not common.REVIEW_JSON.exists():
                continue
            exact = not label.startswith("the ") and not label.startswith("a heading")
            hits = [h for h in heads if re.fullmatch(pattern, h[2], re.I) and (h[1] == 2 or not exact)]
            if not hits:
                self.bad("closing", at + 1, f"closing heading missing: {label}")
                continue
            if exact and len(hits) > 1:
                self.bad("closing", hits[1][0], f"closing heading `## {label}` stands {len(hits)} times")
            later = [h for h in hits if h[0] > at]
            if later:
                at = later[0][0]
            else:
                self.bad("closing", hits[0][0], f"closing heading `{hits[0][2]}` ({label}) stands out of order")

    def check_steps(self, order: list[tuple[int, str]], region_end: int) -> None:
        ordered = sorted(order)
        ends = [n for n, _ in ordered[1:]] + [region_end]
        manual = {t["id"] for t in self.tasks if t["title"].rstrip().endswith("(manual)")}
        for (start, tid), end in zip(ordered, ends):
            inner = [(n, lvl, txt) for n, lvl, txt, _ in self.heads if start < n < end]
            if tid in manual:
                want = 1
                for n, lvl, txt in inner:
                    if lvl != 3 or not txt.startswith(f"Step {want} — "):
                        self.bad("step", n, f"{tid}: expected `### Step {want} — ...`, found {'#' * lvl} {txt}")
                    else:
                        want += 1
                if want == 1:
                    self.bad("step", start, f"{tid}: a manual task needs `### Step 1 — ...`")
                continue
            wrong = [n for (n, lvl, txt), p in zip(inner, BUILT_STEPS) if lvl != 3 or not txt.startswith(p)]
            if len(inner) != len(BUILT_STEPS) or wrong:
                got = "; ".join(f"{'#' * lvl} {txt.split(' — ')[0].split(',')[0][:30]}" for _, lvl, txt in inner) or "none"
                self.bad("step", wrong[0] if wrong else start,
                         f"{tid}: headings are not the six steps (Step 1, 2, 3, 4, 5 evidence, 6): {got}")

    # ------------------------------------------------------------------------------------------ index
    def check_index(self) -> None:
        h2 = self.h2()
        idx = next(((n, i) for i, (n, txt) in enumerate(h2) if txt == "Index of the tasks"), None)
        if not idx:
            return  # reported by check_front
        start = idx[0]
        end = h2[idx[1] + 1][0] if idx[1] + 1 < len(h2) else len(self.lines) + 1
        rows: dict[str, list[tuple[int, str]]] = {}
        for n in range(start + 1, end):
            line = self.lines[n - 1]
            if not line.startswith("|") or re.match(r"^\|[\s:|-]+\|?\s*$", line):
                continue
            cells = line.strip().strip("|").split("|")
            first = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", cells[0]).strip()
            m = re.fullmatch(r"(T\d+)\b.*", first)
            if m:
                rows.setdefault(m.group(1), []).append((n, line))
        ids = {t["id"] for t in self.tasks}
        for tid in rows:
            if tid not in ids:
                self.bad("index", rows[tid][0][0], f"index row of {tid}, which final.json does not have")
        task_anchor = {}
        for n, lvl, txt, a in self.heads:
            m = TASK_H2.match(txt) if lvl == 2 else None
            if m and m.group(2) not in task_anchor:
                task_anchor[m.group(2)] = a
        seen: set[str] = set()  # paths that an earlier section quotes whole
        for t in self.tasks:
            got = rows.get(t["id"], [])
            if len(got) != 1:
                self.bad("index", got[1][0] if len(got) > 1 else start, f"{t['id']}: {len(got)} index rows, not one")
                continue
            n, line = got[0]
            targets = [unquote(x) for x in re.findall(r"\]\(#([^)\s]+)\)", line)]
            if t["id"] in task_anchor and task_anchor[t["id"]] not in targets:
                self.bad("index", n, f"{t['id']}: the row links to no heading of {t['id']} "
                                     f"(expected #{task_anchor[t['id']]}; it links to {targets or 'nothing'})")
            self.check_row(t, n, line, seen)

    def region(self, tid: str) -> tuple[int, int]:
        """First and last line (1-based, the heading to the line before the next H2) of a task section."""
        h2 = self.h2()
        for i, (n, txt) in enumerate(h2):
            m = TASK_H2.match(txt)
            if m and m.group(2) == tid:
                return n, (h2[i + 1][0] if i + 1 < len(h2) else len(self.lines) + 1) - 1
        raise KeyError(tid)

    def check_row(self, t: dict, n: int, line: str, seen: set[str]) -> None:
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip()[1:-1])]
        if len(cells) != 10:
            self.bad("rows", n, f"{t['id']}: the index row has {len(cells)} cells, not 10")
            return
        want = {2: str(t["step"]), 3: str(t["layer"]), 4: ", ".join(t["depends_on"]) or "none",
                5: "first" if t["cut"] == "before" else "second", 9: t["risk"]}
        label = {2: "Step", 3: "Layer", 4: "Depends on", 5: "Part", 9: "Risk"}
        for i, value in want.items():
            if cells[i] != value:
                self.bad("rows", n, f"{t['id']}: the index says {cells[i]!r} under {label[i]}, final.json says {value!r}")
        start, end = self.region(t["id"])
        own = next((self.lines[k - 1] for k in range(start, end + 1) if self.lines[k - 1].startswith("**Depends on.**")), None)
        if own is None:
            self.bad("rows", n, f"{t['id']}: the section has no `**Depends on.**` line")
        else:
            named = {f"T{k:02d}" for a, b in re.findall(r"\bT(\d\d) to T(\d\d)\b", own) for k in range(int(a), int(b) + 1)}
            named |= set(re.findall(r"\bT\d\d\b", own))
            named.discard(t["id"])
            if named != set(t["depends_on"]):
                self.bad("rows", n, f"{t['id']}: the index lists {sorted(set(t['depends_on']) - named)} that the section's Depends on "
                                    f"line does not name, and the line names {sorted(named - set(t['depends_on']))} that the index lacks")
        files, patches = [], []
        for k in range(start, end + 1):
            m = MARKER.match(self.lines[k - 1]) or COPYMARK.match(self.lines[k - 1])
            if m:
                (patches if "patch:" in self.lines[k - 1] else files).append(m.group(1))
        files, patches = list(dict.fromkeys(files)), list(dict.fromkeys(patches))
        deleted = {p for m in DELETE_LINE.finditer("\n".join(l for k, l in common._outside_fences(self.text) if start <= k <= end))
                   for p in re.findall(r"`([^`]+)`", m.group(1))}
        norm = lambda p: p[3:] if p.startswith("../") else f"analyst-iv-diagnose/{p}"  # noqa: E731
        made_cell, _, deleted_cell = cells[7].partition("deletes ")
        got = {"creates": {norm(p) for p in re.findall(r"`([^`]+)`", cells[6])},
               "changes": {norm(p) for p in re.findall(r"`([^`]+)`", made_cell)},
               "deletes": {norm(p) for p in re.findall(r"`([^`]+)`", deleted_cell)}}
        if t["title"].rstrip().endswith("(manual)"):
            return
        expect = {"creates": {p for p in files if p not in seen},
                  "changes": {p for p in files if p in seen} | {p for p in patches if p not in files},
                  "deletes": {p if p.startswith("analyst-iv-diagnose/") or p.startswith(".") else f"analyst-iv-diagnose/{p}" for p in deleted}}
        for key in expect:
            if got[key] != expect[key]:
                self.bad("rows", n, f"{t['id']}: the index lists for {key} {sorted(got[key] - expect[key])} that the section does not, "
                                    f"and misses {sorted(expect[key] - got[key])}")
        seen.update(files)

    # ------------------------------------------------------------------------------------------ earlier base
    def check_earlier_base(self) -> None:
        """Step 5 of each task against the 'Tried on' column of the table of the mutation evidence."""
        head = next((n for n, line in enumerate(self.lines, 1) if re.match(r"^\| Task \|.*\| Tried on \|$", line)), None)
        if head is None:
            return  # no such table in this document (a front-only build)
        tried: dict[str, str] = {}
        for n in range(head + 2, len(self.lines) + 1):
            line = self.lines[n - 1]
            if not line.startswith("|"):
                break
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip()[1:-1])]
            m = re.match(r"\[?(T\d+)\b", cells[0])
            if m:
                tried[m.group(1)] = cells[-1]
        for t in self.tasks:
            base = tried.get(t["id"])
            if base is None:
                continue
            start, end = self.region(t["id"])
            at = next((k for k in range(start, end + 1) if self.lines[k - 1].startswith("### Step 5")), None)
            first = next((self.lines[k - 1] for k in range((at or end) + 1, end + 1)
                          if self.lines[k - 1].startswith("The writers made")), "") if at else ""
            if not first:
                continue  # the step lints report a built task without Step 5
            says = "earlier base" in first
            if base.startswith("earlier base") != says:
                self.bad("earlier", at, f"{t['id']}: the table says it was tried on {base!r} and Step 5 "
                                        f"{'says' if says else 'does not say'} 'earlier base'")
            elif says and ("some repeated here" in base) != ("only some of them were repeated" in first):
                self.bad("earlier", at, f"{t['id']}: the table says {base!r} and Step 5 does not agree on what was repeated")

    # ------------------------------------------------------------------------------------------ tree and script
    def check_tree(self) -> None:
        baseline = Path(os.environ.get("PLAN_BASELINE") or "")
        if not baseline.is_dir() or not (common.SANDBOX / "analyst-iv-diagnose").is_dir():
            self.notes.append((0, "the tree or PLAN_BASELINE is missing: the files of the tree were not compared with the blocks"))
            return

        def walk(root: Path) -> set[str]:
            out = set()
            for d, dirs, names in os.walk(root):
                dirs[:] = [x for x in dirs if x not in TREE_SKIP and not x.endswith(".egg-info")]
                out.update(os.path.relpath(os.path.join(d, f), root) for f in names)
            return out

        tree, base = walk(common.SANDBOX), walk(baseline)
        made = self.created_paths()
        deleted = {p for m in DELETE_LINE.finditer(self.text) for p in re.findall(r"`([^`]+)`", m.group(1))}
        deleted = {p if p.startswith("analyst-iv-diagnose/") else f"analyst-iv-diagnose/{p}" for p in deleted}
        for path in sorted(tree - base):
            if path not in made:
                self.bad("tree", 0, f"{path} is in the built tree, not in the baseline, and no block of the document writes it")
        for path in sorted(p for p in tree & base if (common.SANDBOX / p).read_bytes() != (baseline / p).read_bytes()):
            if path not in made:
                self.bad("tree", 0, f"{path} differs from the baseline in the built tree and no block of the document writes or patches it")
        for path in sorted(base - tree):
            if path not in deleted:
                self.bad("tree", 0, f"{path} is in the baseline, not in the built tree, and no Delete line of the document names it")

    def check_script(self) -> None:
        tools = str(common.P2 / "tools")
        if tools not in sys.path:
            sys.path.insert(0, tools)
        import replay_plan  # noqa: E402

        parsed = replay_plan.parse(self.text)
        found = [b for b in parsed if b.info == "python" and b.body.startswith('"""Write the files')]
        if len(found) != 1:
            self.bad("script", 0, f"{len(found)} blocks hold the extraction script, not one")
            return
        namespace = {"__name__": "extract_plan"}
        exec(compile(found[0].body, "extract_plan.py", "exec"), namespace)  # defines functions only: __name__ is not __main__
        try:
            theirs = [(task, kind, path, text) for task, kind, path, text, _ in namespace["blocks"](self.lines)]
        except SystemExit as stop:  # the script gives up on the document itself
            self.bad("script", found[0].line, f"the extraction script stops on the document: {stop}")
            return
        ours = [(b.task, b.kind, b.path, b.body + "\n" if b.end_line - b.line > 1 else "") for b in parsed
                if b.task and b.kind in ("file", "patch")]
        if theirs != ours:
            at = next((i for i, (a, b) in enumerate(zip(theirs, ours)) if a != b), min(len(theirs), len(ours)))
            self.bad("script", found[0].line, f"the extraction script reads {len(theirs)} blocks and the replay tool {len(ours)}; "
                                              f"the first difference is block {at + 1}: {(theirs[at][:3] if at < len(theirs) else None)} "
                                              f"against {(ours[at][:3] if at < len(ours) else None)}")
            return
        baseline = Path(os.environ.get("PLAN_BASELINE") or "")
        if not baseline.is_dir() or not (common.SANDBOX / "analyst-iv-diagnose").is_dir() or not shutil.which("git"):
            self.notes.append((0, "the tree, PLAN_BASELINE or git is missing: the extraction script was not run"))
            return
        plan_rel = f"{PLANS_DIR}/{_install_name()}"
        first = self.tasks[0]["id"]
        example = self.lines[next(i for i, l in enumerate(self.lines) if "extract_plan.py" in l and l.rstrip().endswith(f" {first}")):]
        fence = next(i for i, l in enumerate(example) if l.startswith("```text"))
        shown = "\n".join(example[fence + 1: next(i for i in range(fence + 1, len(example)) if example[i].startswith("```"))])
        with tempfile.TemporaryDirectory(dir=common.WORK) as tmp:
            for name, only in (("one", first), ("all", None)):
                repo = Path(tmp) / name / "repo"
                shutil.copytree(baseline, repo, ignore=shutil.ignore_patterns(*TREE_SKIP, "*.egg-info"))
                subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
                (repo / plan_rel).parent.mkdir(parents=True, exist_ok=True)
                (repo / plan_rel).write_text(self.text, encoding="utf-8")
                (Path(tmp) / name / "extract_plan.py").write_text(found[0].body + "\n", encoding="utf-8")
                done = subprocess.run(["python3", "../extract_plan.py", plan_rel] + ([only] if only else []), cwd=repo,
                                      capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
                if done.returncode:
                    self.bad("script", found[0].line, f"the extraction script failed ({'with ' + only if only else 'without a task id'}): "
                                                      f"{(done.stderr or done.stdout).strip()[:300]}")
                    continue
                if only and done.stdout.strip() != shown.strip():
                    self.bad("script", found[0].line, f"for {only} the script prints {done.stdout.strip()!r}; the document shows {shown.strip()!r}")
                if not only:
                    gone = {p if p.startswith("analyst-iv-diagnose/") else f"analyst-iv-diagnose/{p}"
                            for m in DELETE_LINE.finditer(self.text) for p in re.findall(r"`([^`]+)`", m.group(1))}
                    for path in sorted({p for _, kind, p, _ in theirs}):
                        mine, want = repo / path, common.SANDBOX / path
                        if path in gone:  # a later task deletes it with a command, which the script does not run
                            if want.exists():
                                self.bad("script", found[0].line, f"{path} is deleted by a Delete line of the document but is in the built tree")
                        elif not mine.is_file() or not want.is_file() or mine.read_bytes() != want.read_bytes():
                            self.bad("script", found[0].line, f"after the script ran without a task id, {path} is not the file of the built tree")

    # ------------------------------------------------------------------------------------------ owner box
    def check_owner_box(self) -> None:
        h2 = self.h2()
        at = next((i for i, (_, txt) in enumerate(h2) if txt == "For the owner"), None)
        if at is None:
            return  # reported by check_front
        start = h2[at][0]
        end = h2[at + 1][0] if at + 1 < len(h2) else len(self.lines) + 1
        box = "\n".join(self.lines[start - 1:end - 1])
        words = len(box.split())
        if words > OWNER_WORDS:
            self.bad("owner", start, f"the For the owner box has {words} words; the limit is {OWNER_WORDS}")
        built = [t["id"] for t in self.tasks if not t["title"].rstrip().endswith("(manual)")]
        allowed = {"T00", built[-1] if built else "", *(t["id"] for t in self.tasks if t["title"].rstrip().endswith("(manual)")),
                   *([[t["id"] for t in self.tasks if t.get("cut") == "before"][-1]]
                     if any(t.get("cut") == "before" for t in self.tasks) else [])}
        for n in range(start, end):
            for tid in sorted(set(re.findall(r"\bT\d\d\b", self.lines[n - 1])) - allowed):
                self.bad("owner", n, f"the For the owner box names {tid}; only {', '.join(sorted(allowed))} may be named there")

    # ------------------------------------------------------------------------------------------ links
    def prose(self):
        """(line number, text) of the lines outside fences, with the inline code spans blanked."""
        for n, line in common._outside_fences(self.text):
            yield n, CODE_SPAN.sub(lambda m: " " * len(m.group(0)), line)

    def created_paths(self) -> set[str]:
        made = set()
        for _, line in common._outside_fences(self.text):
            m = MARKER.match(line) or COPYMARK.match(line)
            if m:
                made.add(m.group(1).rstrip("/"))
        return made

    def check_links(self) -> int:
        made = self.created_paths()
        made_dirs = {str(p) for path in made for p in Path(path).parents if str(p) != "."}
        base = Path(PLANS_DIR)
        own = _install_name()
        count = 0
        for n, line in self.prose():
            for m in LINK.finditer(line):
                target = m.group(1)
                count += 1
                if re.match(r"^(?:[a-z][a-z0-9+.-]*:)", target, re.I):
                    continue  # http, https, mailto: not followed (no network)
                path, _, fragment = target.partition("#")
                fragment = unquote(fragment)
                if not path:
                    self.check_anchor(n, target, fragment)
                    continue
                path = unquote(path.split("?")[0])
                if path.startswith("/"):
                    self.bad("link", n, f"absolute path in a link: {target}")
                    continue
                rel = os.path.normpath(str(base / path))
                if rel == ".." or rel.startswith("../"):
                    self.bad("link", n, f"link leaves the repository: {target}")
                    continue
                if rel == f"{PLANS_DIR}/{own}":
                    if fragment:
                        self.check_anchor(n, target, fragment)
                    continue
                full = common.REPO / rel
                if rel in made or rel in made_dirs:
                    continue
                if not full.exists():
                    self.bad("link", n, f"relative link to a file that is neither in the repository nor created by "
                                        f"the plan: {target} (from {PLANS_DIR}/, that is {rel})")
                    continue
                if fragment and full.is_file() and full.suffix.lower() == ".md":
                    anchors = {a for _, _, a in common.heading_anchors(full.read_text(encoding="utf-8", errors="replace"))}
                    if fragment not in anchors:
                        self.bad("link", n, f"{rel} has no heading for #{fragment} (link {target})")
        return count

    def check_anchor(self, n: int, target: str, fragment: str) -> None:
        hit = self.by_anchor.get(fragment)
        if hit is None:
            self.bad("link", n, f"internal link {target} matches no heading")
            return
        if self.base_count[common.slug(hit[1])] > 1:
            self.bad("link", n, f"internal link {target} is ambiguous: {self.base_count[common.slug(hit[1])]} "
                                f"headings give the anchor {common.slug(hit[1])!r}")

    # ------------------------------------------------------------------------------------------ wording
    def check_wording(self, first_task: int, closing: int) -> None:
        stale, allowed = _stale_terms()
        in_section = (lambda n: first_task <= n < closing) if first_task and closing else (lambda n: False)
        for n, line in enumerate(self.lines, 1):
            if EMBED.match(line):
                self.bad("wording", n, f"an embed marker is left over: {line[:60]}")
            if not in_section(n):
                if "{{" in line:
                    self.bad("wording", n, f"a template mark `{{{{` is left over: {line.strip()[:80]}")
                if stale and stale.search(line) and not (allowed and allowed in line):
                    self.bad("wording", n, f"stale term {stale.search(line).group(0)!r}: {line.strip()[:80]}")
        quote = False
        for n, line in self.prose():
            if re.match(r"^\s*>", line):
                quote = True  # a block quotation may speak in the first person
            else:
                quote = False
            text = QUOTED.sub(lambda m: " " * len(m.group(0)), line)
            if in_section(n) and "{{" in line:
                self.bad("wording", n, f"a template mark `{{{{` is left over in the prose: {line.strip()[:80]}")
            for m in PLACEHOLDER.finditer(line):
                self.bad("wording", n, f"placeholder wording {m.group(0)!r}: {line.strip()[:80]}")
            if not quote:
                for m in FIRST_PERSON.finditer(text):
                    self.bad("wording", n, f"first person singular {m.group(0)!r}: {line.strip()[:80]}")
            for m in MACHINE.finditer(line):
                self.bad("wording", n, f"scratch or machine wording {m.group(0)!r}: {line.strip()[:80]}")

    # ------------------------------------------------------------------------------------------ run
    def run(self) -> int:
        first_task, closing = self.check_structure()
        self.check_index()
        self.check_earlier_base()
        self.check_owner_box()
        self.check_tree()
        self.check_script()
        links = self.check_links()
        self.check_wording(first_task, closing)
        return links


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.split("\n")[0], file=sys.stderr)
        return 1
    lint = Lint(Path(argv[1]))
    links = lint.run()
    shown: Counter[str] = Counter()
    for kind, line, message in sorted(lint.problems, key=lambda p: (p[0], p[1])):
        shown[kind] += 1
        if shown[kind] <= CAP:
            print(f"LINT {kind} {lint.name}:{line}: {message}")
    for kind, count in shown.items():
        if count > CAP:
            print(f"LINT {kind} ...: {count - CAP} more problem(s) of this kind not shown")
    for line, message in lint.notes:
        print(f"LINT note {lint.name}:{line}: {message}")
    noted = f", {len(lint.notes)} note(s) that do not fail" if lint.notes else ""
    if lint.problems:
        print(f"lint_document: FAIL, {len(lint.problems)} problem(s) ("
              + ", ".join(f"{k} {v}" for k, v in sorted(shown.items())) + ")" + noted)
        return 1
    print(f"lint_document: PASS ({len(lint.tasks)} task sections, {len(lint.heads)} headings, {links} links checked{noted})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
