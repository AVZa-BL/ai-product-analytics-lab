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
  wording   in prose (outside fences, code spans and quotations; the whole document): TODO, TBD, FIXME, XXX, an angle
            placeholder, the first person singular, scratch or machine wording. In the front and closing parts
            (not the task sections): `{{` anywhere, and the stale terms of tools/stale_terms.sh. A leftover embed
            marker (@@INCLUDE ...) is an error anywhere. The code of a task section is not read for wording: it holds
            `{{` of CI files and domain words such as "session" legitimately.
"""

from __future__ import annotations

import os
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import unquote

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402  (the shared loaders: headings, anchors, final.json, the repository path)

CAP = 25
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
MACHINE = re.compile(r"\bsandbox\b|\bscratch(?:pad)?\b(?<!from scratch)|\bworkspace\b|\bcontainer\b"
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
