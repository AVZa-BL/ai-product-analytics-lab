#!/usr/bin/env python3
"""mutate_run.py - a small mutation-testing tool (standard library + the `coverage` package).

For every module under <project>/src it makes mutants (one small change each, applied as a text
edit of the original source), runs only the test functions that cover the mutated line in a private
copy of the project, and records whether the tests noticed. See README.txt for the statuses.

Run it with the same Python that runs the project's tests (the sandbox's venv python, 3.12): the
check that a mutant still parses is made by the interpreter that runs the tool.
"""

from __future__ import annotations

import argparse
import ast
import bisect
import collections
import dataclasses
import difflib
import hashlib
import io
import json
import os
import queue
import random
import re
import shutil
import signal
import statistics
import subprocess
import sys
import threading
import time
import tokenize
from pathlib import Path

HERE = Path(__file__).resolve().parent
PYLIB = HERE / "pylib"  # `coverage` lives here (pip install --target); never installed in a venv
DEFAULT_PROJECT = Path(
    "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/"
    "scratchpad/plan2/sandbox2/analyst-iv-diagnose"
)
BASELINE_FORMAT = 2
PRAGMA = re.compile(r"#\s*pragma:\s*no mutate")
STATUSES = ("killed", "survived", "timeout", "error", "stillborn", "uncovered")
# What the tests of a project may read next to src/ and tests/ (copied when present).
COPY_ITEMS = ("src", "tests", "pyproject.toml", "README.md", "docs", "examples", "conftest.py",
              "pytest.ini", "setup.cfg", "tox.ini")
SHOWN = 400  # longest original/mutated text kept in a result line (the edits keep everything)


class Stop(Exception):
    """A fatal condition: the message says what to fix."""


class GuardError(Stop):
    """The package imported in a worker is not the worker's own copy."""


class WorkerFault(Stop):
    """A worker found its files changed behind its back."""


class Stopped(Exception):
    """A signal told the tool to stop: no further test run is started, a running one is dead."""


# --------------------------------------------------------------------------------------------
# Part 1: mutants (text edits of the original source, found from the AST)
# --------------------------------------------------------------------------------------------


@dataclasses.dataclass
class Mutant:
    id: str
    module: str  # path below src/, e.g. analyst_iv_diagnose/periods.py
    function: str  # qualified name of the enclosing def, or <module>
    line: int  # 1-based line and 0-based column (in characters) of the first edit
    col: int
    operator: str
    variant: str
    edits: list  # [start, end, text] in character offsets of the original file
    first: int  # first and last line of the mutated node, for the coverage lookup
    last: int
    original: str  # the text of the mutated node before and after the edit
    mutated: str
    status: str = ""
    stmt: int = 0  # first line of the statement around the node (coverage lookup fallback)


def apply_edits(text: str, edits) -> str:
    out, pos = [], 0
    for a, b, new in sorted(edits, key=lambda e: (e[0], e[1])):
        out.append(text[pos:a])
        out.append(new)
        pos = b
    out.append(text[pos:])
    return "".join(out)


class Source:
    """The text of a file with the conversions ast positions need (utf-8 byte columns)."""

    def __init__(self, text: str):
        self.text = text
        self.lines = text.split("\n")
        self.starts = [0]
        for line in self.lines[:-1]:
            self.starts.append(self.starts[-1] + len(line) + 1)

    def off(self, lineno: int, col_bytes: int) -> int:
        line = self.lines[lineno - 1]
        if line.isascii():
            return self.starts[lineno - 1] + col_bytes
        return self.starts[lineno - 1] + len(line.encode()[:col_bytes].decode(errors="ignore"))

    def start(self, node) -> int:
        return self.off(node.lineno, node.col_offset)

    def end(self, node) -> int:
        return self.off(node.end_lineno, node.end_col_offset)

    def pos(self, off: int) -> tuple[int, int]:
        i = bisect.bisect_right(self.starts, off) - 1
        return i + 1, off - self.starts[i]


CMP_FLIP = {ast.Eq: "!=", ast.NotEq: "==", ast.Lt: "<=", ast.LtE: "<", ast.Gt: ">=",
            ast.GtE: ">", ast.In: "not in", ast.NotIn: "in", ast.Is: "is not", ast.IsNot: "is"}
CMP_NAME = {"==": "Eq", "!=": "NotEq", "<": "Lt", "<=": "LtE", ">": "Gt", ">=": "GtE",
            "in": "In", "not in": "NotIn", "is": "Is", "is not": "IsNot"}
CMP_TOKEN = re.compile(r"\bnot\s+in\b|\bis\s+not\b|\bin\b|\bis\b|==|!=|<=|>=|<|>")
BOOL_TOKEN = re.compile(r"\band\b|\bor\b")
ARITH_TOKEN = re.compile(r"\*\*|//|<<|>>|[-+*/%@&|^]")
ARITH_FLIP = {"+": "-", "-": "+", "*": "/", "/": "*", "//": "%", "%": "//"}
ARITH_NAME = {"+": "Add", "-": "Sub", "*": "Mult", "/": "Div", "//": "FloorDiv", "%": "Mod"}
COMPOUND = (ast.If, ast.While, ast.For, ast.AsyncFor, ast.With, ast.AsyncWith, ast.Try,
            ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Match)
SKIP_NAMES = {"__all__", "__version__"}


def mask_comments(gap: str) -> str:
    """Blank out `# ...` comments (a gap between two operands holds no strings)."""
    return re.sub(r"#[^\n]*", lambda m: " " * len(m.group()), gap)


class Generator(ast.NodeVisitor):
    def __init__(self, module: str, source: Source):
        self.module, self.src = module, source
        self.pragma_lines = {i + 1 for i, line in enumerate(source.lines) if PRAGMA.search(line)}
        self.out: list[Mutant] = []
        self.unplaced: list[dict] = []  # a mutation whose text position could not be found
        self.stmts: list[ast.stmt] = []
        self.scope: list[str] = []

    # --- bookkeeping -------------------------------------------------------------------------
    def visit(self, node):
        if isinstance(node, ast.stmt):
            self.stmts.append(node)
            super().visit(node)
            self.stmts.pop()
        else:
            super().visit(node)

    def add(self, operator, variant, edits, node):
        first, last = node.lineno, node.end_lineno
        stmt = self.stmts[-1] if self.stmts else None
        marked = any(n in self.pragma_lines for n in range(first, last + 1))
        if stmt is not None and not isinstance(stmt, COMPOUND) and stmt.lineno in self.pragma_lines:
            marked = True
        if marked:
            return
        ns, ne = self.src.start(node), self.src.end(node)
        original = self.src.text[ns:ne]
        mutated = apply_edits(self.src.text, edits)[ns : ne + sum(len(t) - (b - a) for a, b, t in edits)]
        first_edit = min(edits)
        line, col = self.src.pos(first_edit[0])
        shown = lambda s: s if len(s) <= SHOWN else s[:SHOWN] + "..."  # noqa: E731
        self.out.append(Mutant(
            id=f"{self.module}:{line}:{col}:{operator}:{variant}", module=self.module,
            function=".".join(self.scope) or "<module>", line=line, col=col, operator=operator,
            variant=variant, edits=[list(e) for e in sorted(edits)], first=first, last=last,
            original=shown(original), mutated=shown(mutated),
            stmt=stmt.lineno if stmt is not None else 0))

    def lost(self, operator, node):
        self.unplaced.append({"module": self.module, "line": node.lineno, "operator": operator,
                              "reason": "no-span"})

    def token_between(self, left, right, pattern):
        """Offsets of the operator token in the gap between two operand nodes, or None."""
        a, b = self.src.end(left), self.src.start(right)
        gap = mask_comments(self.src.text[a:b])
        found = pattern.search(gap)
        return (a + found.start(), a + found.end()) if found else None

    # --- scopes, skipped regions -------------------------------------------------------------
    def visit_Expr(self, node):
        if isinstance(node.value, ast.Constant):  # a docstring or a stray string/ellipsis
            return
        if isinstance(node.value, ast.Call):
            self.add("call", "pass", [(self.src.start(node), self.src.end(node), "pass")], node)
        self.generic_visit(node)

    def visit_FunctionDef(self, node):
        self.scope.append(node.name)
        for d in node.decorator_list:
            self.visit(d)
        self.visit_defaults(node.args)
        for s in node.body:  # annotations and `returns` are not visited
            self.visit(s)
        self.scope.pop()

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_defaults(self, args):
        for d in [*args.defaults, *[d for d in args.kw_defaults if d is not None]]:
            self.visit(d)

    def visit_Lambda(self, node):
        self.visit_defaults(node.args)
        self.visit(node.body)

    def visit_ClassDef(self, node):
        self.scope.append(node.name)
        for d in node.decorator_list:
            self.visit(d)
        for s in node.body:
            self.visit(s)
        self.scope.pop()

    def skipped_target(self, targets):
        return any(isinstance(t, ast.Name) and t.id in SKIP_NAMES for t in targets)

    def visit_Assign(self, node):
        if not self.skipped_target(node.targets):
            self.generic_visit(node)

    def visit_AnnAssign(self, node):
        if not self.skipped_target([node.target]) and node.value is not None:
            self.visit(node.value)

    def visit_If(self, node):
        test = node.test
        if (isinstance(test, ast.Name) and test.id == "TYPE_CHECKING") or (
            isinstance(test, ast.Attribute) and test.attr == "TYPE_CHECKING"
        ):
            for s in node.orelse:
                self.visit(s)
            return
        self.condition(node.test, "if")
        self.generic_visit(node)

    def visit_While(self, node):
        self.condition(node.test, "while")
        self.generic_visit(node)

    def visit_IfExp(self, node):
        self.condition(node.test, "ifexp")
        self.generic_visit(node)

    def visit_comprehension(self, node):
        for cond in node.ifs:
            self.condition(cond, "comp")
        self.generic_visit(node)

    def visit_JoinedStr(self, node):  # the literal parts of an f-string are not mutated
        for part in node.values:
            if isinstance(part, ast.FormattedValue):
                self.visit(part.value)

    def visit_Subscript(self, node):
        self.visit(node.value)
        if isinstance(node.slice, ast.Tuple):  # mostly type expressions: no element deletion
            for e in node.slice.elts:
                self.visit(e)
        else:
            self.visit(node.slice)

    # --- the operators -----------------------------------------------------------------------
    def condition(self, test, kind):
        if isinstance(test, ast.Constant) and isinstance(test.value, bool):
            only = "False" if test.value else "True"
            variants = [only]
        else:
            variants = ["True", "False"]
        for new in variants:
            self.add("cond", f"{kind}-{new}", [(self.src.start(test), self.src.end(test), new)],
                     test)

    def visit_Compare(self, node):
        operands = [node.left, *node.comparators]
        for i, op in enumerate(node.ops):
            span = self.token_between(operands[i], operands[i + 1], CMP_TOKEN)
            if span is None:
                self.lost("cmp", node)
                continue
            old = re.sub(r"\s+", " ", self.src.text[span[0] : span[1]])
            new = CMP_FLIP[type(op)]
            self.add("cmp", f"{CMP_NAME[old]}->{CMP_NAME[new]}", [(span[0], span[1], new)], node)
        # string constants that are compared with ==, != or in, not in
        for i, op in enumerate(node.ops):
            if isinstance(op, (ast.Eq, ast.NotEq, ast.In, ast.NotIn)):
                for side in (operands[i], operands[i + 1]):
                    self.string(side)
                    if isinstance(side, (ast.Tuple, ast.List, ast.Set)) and isinstance(
                        op, (ast.In, ast.NotIn)
                    ):
                        for e in side.elts:
                            self.string(e)
        self.generic_visit(node)

    def string(self, node):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            a, b = self.src.start(node), self.src.end(node)
            seg = self.src.text[a:b]
            n = 3 if re.search(r"""(\"\"\"|''')$""", seg) and len(seg) >= 6 else 1
            self.add("str", "append-X", [(b - n, b - n, "X")], node)

    def visit_Dict(self, node):
        for key in node.keys:
            if key is not None:
                self.string(key)
        self.generic_visit(node)

    def visit_BoolOp(self, node):
        edits = []
        for left, right in zip(node.values, node.values[1:]):
            span = self.token_between(left, right, BOOL_TOKEN)
            if span is None:
                self.lost("boolop", node)
                break
            edits.append((span[0], span[1], "or" if isinstance(node.op, ast.And) else "and"))
        else:
            name = "And->Or" if isinstance(node.op, ast.And) else "Or->And"
            self.add("boolop", name, edits, node)
        self.generic_visit(node)

    def visit_UnaryOp(self, node):
        if isinstance(node.op, ast.Not):
            a = self.src.start(node)
            if self.src.text[a : a + 3] == "not":
                self.add("not", "remove-not", [(a, a + 3, "")], node)
            else:
                self.lost("not", node)
        self.generic_visit(node)

    def arith(self, node, left, right, pattern):
        span = self.token_between(left, right, pattern)
        if span is None:
            self.lost("arith", node)
            return
        token = self.src.text[span[0] : span[1]].rstrip("=")
        if token in ARITH_FLIP:
            new = ARITH_FLIP[token]
            self.add("arith", f"{ARITH_NAME[token]}->{ARITH_NAME[new]}",
                     [(span[0], span[0] + len(token), new)], node)

    def visit_BinOp(self, node):
        self.arith(node, node.left, node.right, ARITH_TOKEN)
        self.generic_visit(node)

    def visit_AugAssign(self, node):
        if not self.skipped_target([node.target]):
            self.arith(node, node.target, node.value, re.compile(r"(\*\*|//|<<|>>|[-+*/%@&|^])="))
            self.generic_visit(node)

    def visit_Constant(self, node):
        value = node.value
        span = [(self.src.start(node), self.src.end(node))]
        if value is True or value is False:
            self.add("bool", f"{value}->{not value}", [(*span[0], str(not value))], node)
        elif type(value) is int:
            new = 1 if value == 0 else 0 if value == 1 else value + 1
            self.add("int", f"{value}->{new}", [(*span[0], str(new))], node)

    def visit_Return(self, node):
        if node.value is not None and not (
            isinstance(node.value, ast.Constant) and node.value.value is None
        ):
            self.add("return", "return-None",
                     [(self.src.start(node.value), self.src.end(node.value), "None")], node)
        self.generic_visit(node)

    def visit_List(self, node):
        self.elements(node)
        self.generic_visit(node)

    visit_Tuple = visit_List
    visit_Set = visit_List

    def elements(self, node):
        """Delete one element of a list/tuple/set literal of two or more elements."""
        if len(node.elts) < 2 or isinstance(getattr(node, "ctx", ast.Load()), (ast.Store, ast.Del)):
            return
        info = self.item_spans(node)
        if info is None:
            self.lost("elem", node)
            return
        spans, trailing = info
        n = len(spans)
        for k in range(n):
            if k < n - 1:
                edits = [(spans[k][0], spans[k + 1][0], "")]
            else:
                edits = [(spans[k - 1][1], spans[k][1], "")]
            if isinstance(node, ast.Tuple) and n == 2 and not trailing:  # stay a tuple: (b,)
                if k == 0:
                    edits.append((spans[1][1], spans[1][1], ","))
                else:
                    edits = [(spans[0][1], spans[1][1], ",")]
            self.add("elem", f"delete-{k}", edits, node)

    def item_spans(self, node):
        """Offsets (start, end) of each element of a literal, read from its tokens."""
        a, b = self.src.start(node), self.src.end(node)
        seg = self.src.text[a:b]
        seg_starts = [0]
        for line in seg.split("\n")[:-1]:
            seg_starts.append(seg_starts[-1] + len(line) + 1)
        try:
            toks = list(tokenize.generate_tokens(io.StringIO(seg).readline))
        except (tokenize.TokenError, SyntaxError):
            return None
        skip = (tokenize.NL, tokenize.NEWLINE, tokenize.COMMENT, tokenize.ENDMARKER,
                tokenize.INDENT, tokenize.DEDENT)
        sig = [t for t in toks if t.type not in skip]
        if not sig:
            return None

        def where(pos):
            return a + seg_starts[pos[0] - 1] + pos[1]

        inner = sig
        if sig[0].string in "([{" and sig[0].type == tokenize.OP:
            depth = 0
            for i, t in enumerate(sig):
                depth += t.string in ("(", "[", "{") and t.type == tokenize.OP
                depth -= t.string in (")", "]", "}") and t.type == tokenize.OP
                if depth == 0:
                    close = i
                    break
            else:
                return None
            if close == len(sig) - 1:
                inner = sig[1:-1]
        items, current, depth, trailing = [], [], 0, False
        for t in inner:
            if t.type == tokenize.OP and t.string in ("(", "[", "{"):
                depth += 1
            elif t.type == tokenize.OP and t.string in (")", "]", "}"):
                depth -= 1
            if depth == 0 and t.type == tokenize.OP and t.string == ",":
                items.append(current)
                current = []
                trailing = True
                continue
            current.append(t)
            trailing = False
        if current:
            items.append(current)
        if len(items) != len(node.elts) or any(not item for item in items):
            return None
        return [(where(item[0].start), where(item[-1].end)) for item in items], trailing


def generate(module: str, text: str):
    """All mutants of one module (before the per-line cap and the parse check)."""
    tree = ast.parse(text)
    gen = Generator(module, Source(text))
    gen.visit(tree)
    seen, unique = set(), []
    for m in gen.out:
        if m.id not in seen:
            seen.add(m.id)
            unique.append(m)
    unique.sort(key=lambda m: (m.line, m.col, m.operator, m.variant))
    return unique, gen.unplaced


def cap_per_line(mutants, per_line: int, seed: int):
    """At most `per_line` mutants on a source line, different operators first; seeded."""
    by_line = collections.defaultdict(list)
    for m in mutants:
        by_line[(m.module, m.line)].append(m)
    kept, dropped = [], []
    for (module, line), group in by_line.items():
        if len(group) <= per_line:
            kept += group
            continue
        rng = random.Random(f"{seed}|{module}|{line}")
        by_op = collections.defaultdict(list)
        for m in sorted(group, key=lambda m: m.id):
            by_op[m.operator].append(m)
        ops = sorted(by_op)
        rng.shuffle(ops)
        for op in ops:
            rng.shuffle(by_op[op])
        chosen = []
        while len(chosen) < per_line and any(by_op.values()):
            for op in ops:
                if by_op[op] and len(chosen) < per_line:
                    chosen.append(by_op[op].pop())
        kept += chosen
        dropped += [m for m in group if m not in chosen]
    return kept, dropped


def check_parses(text: str, mutant: Mutant, module: str) -> bool:
    """False when the mutated text does not compile (a stillborn mutant, never a kill)."""
    try:
        compile(apply_edits(text, mutant.edits), module, "exec", dont_inherit=True)
    except (SyntaxError, ValueError, RecursionError, MemoryError):
        return False
    return True


# --------------------------------------------------------------------------------------------
# Part 2: copies, the pytest plugin, one pytest run
# --------------------------------------------------------------------------------------------

PLUGIN = '''\
"""pytest plugin written by mutate_run.py: records what the tool reads back from one run."""
import json
import os

_state = {"items": [], "durations": {}, "ran": 0, "first_failure": None}


def pytest_collection_finish(session):
    for item in session.items:
        obj = getattr(item, "obj", None)
        func = getattr(obj, "__func__", obj)
        context = f"{func.__module__}.{func.__qualname__}" if hasattr(func, "__qualname__") else None
        spec = getattr(item, "callspec", None)
        func_id = item.nodeid
        if spec is not None and func_id.endswith(f"[{spec.id}]"):
            func_id = func_id[: -len(spec.id) - 2]
        _state["items"].append([item.nodeid, func_id, context])


def pytest_runtest_logreport(report):
    durations = _state["durations"]
    durations[report.nodeid] = durations.get(report.nodeid, 0.0) + report.duration
    if report.when == "call":
        _state["ran"] += 1
    if report.failed and _state["first_failure"] is None:
        _state["first_failure"] = [report.nodeid, report.when]


def pytest_sessionfinish(session, exitstatus):
    path = os.environ.get("MUT_PLUGIN_OUT")
    if path:
        with open(path + ".tmp", "w") as handle:
            json.dump(_state, handle)
        os.replace(path + ".tmp", path)
'''

ACTIVE = set()  # running subprocesses, killed by the signal handler
ACTIVE_LOCK = threading.Lock()
STOP = threading.Event()


@dataclasses.dataclass
class Run:
    code: int | None
    timed_out: bool
    seconds: float
    output: str
    data: dict


def tree_digest(root: Path, skip_dirs=("__pycache__",)) -> dict:
    out = {}
    if root.is_file():
        return {root.name: hashlib.sha1(root.read_bytes()).hexdigest()}
    for path in sorted(root.rglob("*")):
        if path.is_file() and not any(p in skip_dirs for p in path.parts) and path.suffix != ".pyc":
            out[str(path.relative_to(root))] = hashlib.sha1(path.read_bytes()).hexdigest()
    return out


class Project:
    """The original project: read only."""

    def __init__(self, root: Path, python: str, package: str | None, copy_extra):
        self.root = root
        self.python = python
        self.items = [i for i in (*COPY_ITEMS, *copy_extra) if (root / i).exists()]
        if "src" not in self.items or "tests" not in self.items:
            raise Stop(f"{root} has no src/ or tests/")
        packages = sorted(p.name for p in (root / "src").iterdir()
                          if p.is_dir() and (p / "__init__.py").exists())
        if package is None:
            if len(packages) != 1:
                raise Stop(f"src/ holds the packages {packages}: pass --package")
            package = packages[0]
        self.package = package

    def digest(self) -> dict:
        out = {}
        for item in self.items:
            for name, h in tree_digest(self.root / item).items():
                out[f"{item}/{name}" if (self.root / item).is_dir() else item] = h
        return out

    def fingerprint(self) -> str:
        blob = json.dumps([sorted(self.digest().items()), sys.version_info[:3], BASELINE_FORMAT])
        return hashlib.sha1(blob.encode()).hexdigest()


class Worker:
    """A private copy of the project, and the way to run pytest in it."""

    def __init__(self, name: str, folder: Path, project: Project, plugin_dir: Path, out):
        self.name, self.dir, self.project, self.plugin_dir, self.out = name, folder, project, plugin_dir, out
        self.src = folder / "src"
        self.tmp = folder / ".mut_tmp"

    def say(self, text):
        self.out(f"[{self.name}] {text}")

    def sync(self):
        """Make the copy equal to the project (created, or repaired after a killed run)."""
        fixed = 0
        for item in self.project.items:
            source, target = self.project.root / item, self.dir / item
            if source.is_file():
                if not target.exists() or target.read_bytes() != source.read_bytes():
                    shutil.copy2(source, target)
                    fixed += 1
                continue
            want = tree_digest(source)
            have = tree_digest(target) if target.exists() else {}
            for rel, h in want.items():
                if have.get(rel) != h:
                    (target / rel).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(source / rel, target / rel)
                    fixed += 1
            for rel in set(have) - set(want):
                (target / rel).unlink()
                fixed += 1
        return fixed

    def prepare(self, pythonpath_first=None):
        self.dir.mkdir(parents=True, exist_ok=True)
        fixed = self.sync()
        if fixed:
            self.say(f"copy made or repaired ({fixed} files)")
        self.guard(pythonpath_first)

    def env(self, with_pylib=False, pythonpath_first=None):
        env = {k: v for k, v in os.environ.items()
               if k not in ("PYTHONPATH", "PYTHONHOME", "PYTHONSTARTUP", "PYTEST_ADDOPTS")}
        path = [str(self.src), str(self.plugin_dir)] + ([str(PYLIB)] if with_pylib else [])
        if pythonpath_first:  # only the self-test uses this, to show that the guard fails
            path = [str(pythonpath_first)] + path
        env.update(PYTHONPATH=os.pathsep.join(path), PYTHONDONTWRITEBYTECODE="1",
                   PYTHONHASHSEED="0", COVERAGE_CORE="ctrace", TMPDIR=str(self.tmp))
        return env

    def guard(self, pythonpath_first=None):
        """Prove that the package imported here is this worker's copy."""
        self.tmp.mkdir(exist_ok=True)
        code = f"import {self.project.package} as p; print(p.__file__)"
        done = subprocess.run([self.project.python, "-c", code], cwd=self.dir, text=True,
                              env=self.env(pythonpath_first=pythonpath_first),
                              capture_output=True)
        want = (self.src / self.project.package / "__init__.py").resolve()
        got = Path(done.stdout.strip()).resolve() if done.stdout.strip() else None
        if got != want:
            raise GuardError(f"{self.name}: {self.project.package} was imported from {got}, "
                             f"not from the worker copy {want}\n{done.stderr[-500:]}")

    def pytest(self, args, timeout, with_pylib=False, coverage_rc=None, stop_at_first=True) -> Run:
        """One run of the pytest command of the design; the plugin writes a side file. Raises
        Stopped, without starting anything, once a signal has asked the tool to stop, and when it
        arrives during the run (what the killed run printed then means nothing)."""
        if STOP.is_set():
            raise Stopped()
        shutil.rmtree(self.tmp, ignore_errors=True)
        self.tmp.mkdir()
        side = self.tmp / "plugin.json"
        base = ["-m", "pytest", "-p", "no:cacheprovider", "-p", "mut_plugin", "-q", "-o", "addopts=",
                f"--basetemp={self.tmp / 'base'}", *(["-x"] if stop_at_first else [])]
        if coverage_rc:
            cmd = [self.project.python, "-m", "coverage", "run", f"--rcfile={coverage_rc}", *base, *args]
        else:
            cmd = [self.project.python, *base, *args]
        env = self.env(with_pylib=with_pylib)
        env["MUT_PLUGIN_OUT"] = str(side)
        started = time.monotonic()
        proc = subprocess.Popen(cmd, cwd=self.dir, env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True, errors="replace",
                                start_new_session=True)
        with ACTIVE_LOCK:
            ACTIVE.add(proc)
            if STOP.is_set():  # the signal came between the check above and here
                kill_group(proc)
        timed_out = False
        try:
            output, _ = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            kill_group(proc)
            output, _ = proc.communicate()
        finally:
            with ACTIVE_LOCK:
                ACTIVE.discard(proc)
        if STOP.is_set():
            raise Stopped()
        data = {}
        if side.exists():
            try:
                data = json.loads(side.read_text())
            except ValueError:
                data = {}
        return Run(proc.returncode, timed_out, time.monotonic() - started, output, data)


def kill_group(proc):
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


def kill_all():
    with ACTIVE_LOCK:
        for proc in list(ACTIVE):
            kill_group(proc)


def tail(output: str, lines=12, chars=1500) -> str:
    return "\n".join(output.rstrip().split("\n")[-lines:])[-chars:]


def first_line(output: str) -> str:
    """The first line of the output, as pytest printed it."""
    for line in output.split("\n"):
        if line.strip():
            return line.strip()[:300]
    return ""


def collect_errors(output: str, folder: Path | None = None) -> list:
    """The test files that could not be imported (the mutant breaks them at collection time)."""
    found = re.findall(r"ERROR collecting (\S+\.py)", output)
    found += re.findall(r"found no collectors for (\S+?\.py)(?:::|\s|$)", output)
    names = set()
    for name in found:
        if folder is not None and os.path.isabs(name):
            name = os.path.relpath(name, folder)
        names.add(name)
    return sorted(names)


def hint(output: str) -> str:
    """The first exception line (`E   SomeError: ...`) of the output, when pytest printed one."""
    for line in output.split("\n"):
        if re.match(r"E\s+\S", line):
            return line.strip()[:300]
    return ""


# --------------------------------------------------------------------------------------------
# Part 3: baseline (suite under coverage + a plain timed pass) and the line -> tests map
# --------------------------------------------------------------------------------------------


def make_baseline(work: Path, project: Project, worker: Worker, out, force: bool) -> dict:
    bdir = work / "baseline"
    meta_path = bdir / "meta.json"
    fingerprint = project.fingerprint()
    if meta_path.exists() and not force:
        meta = json.loads(meta_path.read_text())
        if meta.get("fingerprint") == fingerprint:
            out(f"baseline: reusing {meta_path} (made {meta['made']}; sources and tests unchanged)")
            return meta
        out("baseline: sources, tests or Python changed since the saved baseline; making a new one")
    bdir.mkdir(parents=True, exist_ok=True)
    data_file = bdir / "coverage.data"
    data_file.unlink(missing_ok=True)
    rc = bdir / "coveragerc"
    rc.write_text(f"[run]\ndata_file = {data_file}\ndynamic_context = test_function\n"
                  f"source = {worker.src}\nbranch = False\n")
    out("baseline: the whole suite under 'coverage run' (dynamic_context = test_function) ...")
    cov = worker.pytest(["tests"], timeout=None, with_pylib=True, coverage_rc=rc,
                        stop_at_first=False)
    if cov.code != 0:
        raise Stop(f"baseline: the suite does not pass under coverage (exit {cov.code}); "
                   f"nothing to mutate.\n{tail(cov.output, 30, 4000)}")
    out(f"baseline: passed under coverage in {cov.seconds:.1f} s "
        f"({len(cov.data['items'])} tests collected)")
    out("baseline: the whole suite once more, plain, to time every test function ...")
    plain = worker.pytest(["tests"], timeout=None, stop_at_first=False)
    if plain.code != 0:
        raise Stop(f"baseline: the suite fails without coverage (exit {plain.code}).\n"
                   f"{tail(plain.output, 30, 4000)}")
    out(f"baseline: passed plain in {plain.seconds:.1f} s")
    durations = plain.data["durations"]
    meta = {
        "format": BASELINE_FORMAT, "fingerprint": fingerprint,
        "made": time.strftime("%Y-%m-%d %H:%M:%S"), "python": sys.version.split()[0],
        "items": plain.data["items"], "durations": durations,
        "seconds_coverage": round(cov.seconds, 1), "seconds_plain": round(plain.seconds, 1),
        "tests_ran_plain": plain.data["ran"],
    }
    meta_path.write_text(json.dumps(meta))
    return meta


def alone_file(work: Path) -> Path:
    return work / "baseline" / "alone.jsonl"


def load_alone(work: Path, fingerprint: str) -> dict:
    """The saved alone-runs of this project state: test function id -> row."""
    rows = {}
    path = alone_file(work)
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                if row.get("fingerprint") == fingerprint:
                    rows[row["func"]] = row
    return rows


def make_alone(work: Path, project: Project, workers: list, meta: dict, args, out) -> dict:
    """Run every test function ALONE in a fresh pytest process, on the unmutated copy, and keep the
    wall seconds of that process. This is what a mutant run pays when the function is the first
    one it reaches: the suite pass charges a one-time cost (a functools.cache that builds the test
    data, say) to the first test that needs it and none to the others, so the suite seconds alone
    cannot tell how long a selected subset takes in a process of its own. The same runs show which
    functions fail alone (they need another test first). Saved per function, so a stopped pass
    continues where it was."""
    suite = []
    for _, func_id, _ in meta["items"]:
        if func_id not in suite:
            suite.append(func_id)
    done = load_alone(work, meta["fingerprint"])
    todo = [f for f in suite if f not in done]
    if not todo:
        out(f"baseline: reusing the alone-runs of all {len(suite)} test functions ({alone_file(work)})")
        return done
    n = min(max(args.workers, 1), len(workers))
    out(f"baseline: {len(todo)} of {len(suite)} test functions still to run alone, one fresh pytest "
        f"process each, {n} at a time (this is what makes the timeouts and the estimate right; it "
        "is saved per function and made once)")
    jobs: queue.Queue = queue.Queue()
    for f in todo:
        jobs.put(f)
    lock, started, state = threading.Lock(), time.monotonic(), {"n": 0}
    handle = open(alone_file(work), "a", encoding="utf-8")
    errors: list = []

    def loop(w: Worker):
        try:
            w.prepare()
            while True:
                try:
                    func = jobs.get_nowait()
                except queue.Empty:
                    return
                run = w.pytest([func], timeout=args.alone_timeout, stop_at_first=False)
                row = {"fingerprint": meta["fingerprint"], "func": func, "code": run.code,
                       "timed_out": run.timed_out, "wall": round(run.seconds, 2),
                       "ran": run.data.get("ran"),
                       "tests_seconds": round(sum(run.data.get("durations", {}).values()), 3)}
                with lock:
                    handle.write(json.dumps(row) + "\n")
                    handle.flush()
                    done[func] = row
                    state["n"] += 1
                    k = state["n"]
                if k % 50 == 0 or k == len(todo):
                    spent = time.monotonic() - started
                    out(f"baseline: alone-runs {k}/{len(todo)} ({spent / 60:.1f} min, about "
                        f"{spent / k * (len(todo) - k) / 60:.0f} min to go)")
        except Stopped:
            pass
        except Stop as error:
            errors.append(str(error))
            STOP.set()
            kill_all()

    threads = [threading.Thread(target=loop, args=(w,)) for w in workers[:n]]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    handle.close()
    if errors:
        raise Stop(errors[0])
    if STOP.is_set():
        raise Stopped()
    if len(done) < len(suite):
        raise Stop(f"the alone-runs stopped at {len(done)} of {len(suite)} test functions")
    return done


class Selector:
    """Which test functions to run for a mutant, from the coverage contexts, and what a run of
    them costs (the suite seconds of each function plus the one-time costs the alone-runs show)."""

    def __init__(self, work: Path, meta: dict, src_root: Path, wide: bool = True,
                 alone: dict | None = None):
        self.wide = wide  # see select(): False is the design's literal rule
        sys.path.insert(0, str(PYLIB))
        from coverage import CoverageData

        self.funcs: list[str] = []  # function node ids, in suite order
        self._named: dict[str, set] = {}
        index: dict[str, int] = {}
        self.seconds: list[float] = []
        by_ctx: dict[str, set] = collections.defaultdict(set)
        self.func_of_item = {nodeid: func_id for nodeid, func_id, _ in meta["items"]}
        for nodeid, func_id, ctx in meta["items"]:
            if func_id not in index:
                index[func_id] = len(self.funcs)
                self.funcs.append(func_id)
                self.seconds.append(0.0)
            self.seconds[index[func_id]] += meta["durations"].get(nodeid, 0.0)
            if ctx:
                by_ctx[ctx].add(index[func_id])
        data = CoverageData(basename=str(work / "baseline" / "coverage.data"))
        data.read()
        self.lines: dict[str, dict[int, tuple]] = {}  # file -> line -> (functions, import-time?)
        self.file_funcs: dict[str, set] = {}
        self.unmapped: collections.Counter = collections.Counter()
        for path in data.measured_files():
            rel = os.path.relpath(path, src_root)
            per_line, everything = {}, set()
            for line, contexts in data.contexts_by_lineno(path).items():
                funcs, import_time = set(), False
                for ctx in contexts:
                    if ctx == "":
                        import_time = True
                    elif ctx in by_ctx:
                        funcs |= by_ctx[ctx]
                    else:
                        import_time = True
                        self.unmapped[ctx] += 1
                per_line[line] = (frozenset(funcs), import_time)
                everything |= funcs
            self.lines[rel] = per_line
            self.file_funcs[rel] = everything
        # the alone-runs: wall seconds of a fresh process per function, and which fail alone
        n = len(self.funcs)
        self.alone: list[float | None] = [None] * n
        self.fails_alone: set[int] = set()
        for func_id, row in (alone or {}).items():
            if func_id in index:
                self.alone[index[func_id]] = row["wall"]
                if row["code"] != 0 or row.get("timed_out"):
                    self.fails_alone.add(index[func_id])
        self.complete = all(a is not None for a in self.alone)
        # the fixed cost of one pytest run: the quickest fresh process (not the test that was
        # quickest in the suite pass: it may pay a one-time cost in a fresh process)
        self.overhead = min(a for a in self.alone if a is not None) if self.complete and n else 0.0
        # one-time cost: what the fresh process pays for a function beyond the fixed cost of a
        # pytest run and the seconds the function took in the suite pass (the payer of a cache in
        # the suite pass has none left: its own suite seconds hold the cost)
        self.build = [0.0 if a is None else max(0.0, a - self.overhead - self.seconds[i])
                      for i, a in enumerate(self.alone)]
        covering = set().union(*self.file_funcs.values()) if self.file_funcs else set()
        self.blind = sorted(set(range(n)) - covering)  # run no src line in process

    def full_seconds(self, funcs) -> float:
        """Estimate of the seconds the unmutated tests of `funcs` need in one fresh process: the
        fixed cost, their suite seconds, and one one-time cost (the largest of them; two different
        caches would double it, which the timeout factor absorbs)."""
        funcs = list(funcs)
        if not funcs:
            return 0.0
        return self.overhead + sum(self.seconds[i] for i in funcs) + max(self.build[i] for i in funcs)

    def first_seconds(self, funcs) -> float:
        """Seconds of a process whose first test is the first of `funcs` and that stops there."""
        i = funcs[0]
        return self.alone[i] if self.alone[i] is not None else self.overhead + self.seconds[i]

    def named_like(self, module: str) -> set:
        if module not in self._named:
            stem = Path(module).stem
            self._named[module] = set() if stem == "__init__" else {
                i for i, f in enumerate(self.funcs) if stem in Path(f.split("::")[0]).name}
        return self._named[module]

    def select(self, m: Mutant):
        """(function indexes in run order, kind) or (None, reason) when nothing can be run."""
        per_line = self.lines.get(m.module, {})
        seen = [per_line[n] for n in range(m.first, m.last + 1) if n in per_line]
        if not seen and m.stmt in per_line:
            # coverage records no event for the inner lines of a multi-line literal made of
            # constants (it is folded at compile time); the statement's first line stands for them
            seen = [per_line[m.stmt]]
        if not seen:
            return None, "no in-process test or import executes this line"
        funcs = set().union(*[s[0] for s in seen])
        kind = "line"
        # wide (default): a line that also ran outside any test function (import time, a fixture)
        # may be needed by tests that only reach it that way, so it is treated like an import-time
        # line; strict (the design's rule): only a line that no test function covers is.
        if (self.wide and any(s[1] for s in seen)) or not funcs:
            # every test function that covers any line of the file, and the test functions of the
            # test files named like the module
            funcs = self.file_funcs.get(m.module, set()) | self.named_like(m.module)
            kind = "file"
        if not funcs:
            return None, "executed only at import time and no test covers any line of the file"
        like = self.named_like(m.module)
        # the tests of files named like the module first; in each group the quickest first, by the
        # seconds of a fresh process, so that a test that must build the case data comes after the
        # ones that need nothing
        cost = lambda i: self.alone[i] if self.alone[i] is not None else self.seconds[i]  # noqa: E731
        order = sorted(funcs, key=lambda i: (i not in like, cost(i), i))
        return order, kind


# --------------------------------------------------------------------------------------------
# Part 4: the run
# --------------------------------------------------------------------------------------------


class Context:
    def __init__(self, args, project, work, meta, selector, texts, confirm_from=None):
        self.args, self.project, self.work, self.meta = args, project, work, meta
        self.selector, self.texts = selector, texts
        self.confirm_from = confirm_from  # --confirm: the rows to confirm, by id
        self.lock = threading.Lock()
        self.results = open(work / "results.jsonl", "a", encoding="utf-8")
        self.done = 0
        self.total = 0
        self.started = time.monotonic()
        self.faults: list[str] = []

    def say(self, text):
        with self.lock:
            print(text, flush=True)

    def record(self, row: dict):
        with self.lock:
            self.results.write(json.dumps(row) + "\n")
            self.results.flush()
            self.done += 1
            n, total = self.done, self.total
        elapsed = time.monotonic() - self.started
        eta = elapsed / n * (total - n) if n else 0
        self.say(f"[{n}/{total}] {row['status']:<9} {row['seconds']:6.1f}s  {row['id']}"
                 + (f"  <- {row['killed_by']}" if row.get("killed_by") else "")
                 + (f"  (was {row['status_before_confirm']})" if row.get("status_before_confirm") else "")
                 + (f"  (eta {eta / 60:.0f} min)" if n % 25 == 0 else ""))


def row_of(m: Mutant, status: str, **extra) -> dict:
    row = {"id": m.id, "module": m.module, "function": m.function, "line": m.line, "col": m.col,
           "operator": m.operator, "variant": m.variant, "original": m.original,
           "mutated": m.mutated, "edits": m.edits, "status": status, "seconds": 0.0,
           "tests_selected": 0, "killed_by": None}
    row.update(extra)
    return row


def mutant_from_row(r: dict) -> Mutant:
    """What a confirm run needs of a mutant, rebuilt from its result row (the edits are in it)."""
    return Mutant(id=r["id"], module=r["module"], function=r["function"], line=r["line"],
                  col=r["col"], operator=r["operator"], variant=r["variant"], edits=r["edits"],
                  first=r["line"], last=r["line"], original=r["original"], mutated=r["mutated"])


def attempt(ctx: Context, w: Worker, m: Mutant, nodeids, timeout) -> Run | None:
    """Write the mutant, run the tests, restore and verify the file; None when told to stop."""
    original = ctx.texts[m.module]
    orig_bytes = original.encode()
    path = w.src / m.module
    if path.read_bytes() != orig_bytes:
        raise WorkerFault(f"{w.name}: {path} differs from the original before a mutant is written")
    mutated = apply_edits(original, m.edits).encode()
    path.write_bytes(mutated)
    try:
        run = w.pytest(nodeids, timeout=timeout)
    except Stopped:
        run = None
    finally:
        seen = path.read_bytes()
        path.write_bytes(orig_bytes)
    if path.read_bytes() != orig_bytes:
        raise WorkerFault(f"{w.name}: {path} could not be restored")
    if run is None:
        return None
    if seen != mutated:
        raise WorkerFault(f"{w.name}: a test changed {path} while the mutant was in place")
    if w.src_digest() != w.src_digest0:
        raise WorkerFault(f"{w.name}: the files under src/ differ from the original after a run")
    return run


def run_job(ctx: Context, w: Worker, m: Mutant, funcs, kind: str, whole_suite=False) -> dict | None:
    """One mutant -> one result row (None when told to stop). Usually one pytest run. More runs:
    one when test files cannot be imported under the mutant (they are left out); two when the run
    times out (the same tests, unmutated, say whether the limit was right, and the mutant is run
    again if it was not).

    Test functions that fail alone on the unmutated code (the alone-runs) are left out: they need
    another test first, so their failure under a mutant proves nothing. A mutant that survives the
    others is then not a survivor but `unjudged` (status error): a test that was left out may be the
    one that sees it. `whole_suite` (the confirm run) leaves nothing out: the suite passes unmutated
    in its own order, so any failure is the mutant's."""
    sel = ctx.selector
    keep = [i for i in funcs if whole_suite or i not in sel.fails_alone]
    excluded = [] if whole_suite else [sel.funcs[i] for i in funcs if i in sel.fails_alone]
    nodeids = [sel.funcs[i] for i in keep]
    expected = sel.full_seconds(keep)
    factor = ctx.args.timeout_factor
    timeout = max(ctx.args.timeout_min, factor * expected)
    dropped_files: list = []
    spent, run, control, first_limit = 0.0, None, None, None
    while nodeids:
        run = attempt(ctx, w, m, nodeids, timeout)
        if run is None:
            return None
        spent += run.seconds
        if run.timed_out:
            # A loop and a slow run end alike. The same tests unmutated say which: if they need
            # more than the limit allows (a one-time cost the alone-runs did not show, a loaded
            # machine) the limit was wrong and the mutant runs again with one that fits; if they
            # finish well inside it, the mutant is the cause.
            control = w.pytest(nodeids, timeout=4 * timeout)
            spent += control.seconds
            if (control.code == 0 and not control.timed_out and first_limit is None
                    and timeout < factor * control.seconds):
                first_limit, timeout = timeout, factor * control.seconds
                continue
            break
        if run.code in (2, 4):
            # a test file that imports src at module level cannot even be collected under some
            # mutants, and that hides every other test. pytest names one such file per run (exit 4
            # stops at the first), so repeat without the named files until none is named: every
            # pass drops at least one file, so it ends
            broken = collect_errors(run.output, w.dir)
            left = [n for n in nodeids if n.split("::")[0] not in broken]
            if broken and left and len(left) < len(nodeids):
                dropped_files, nodeids = sorted(set(dropped_files) | set(broken)), left
                continue
        break
    extra = {"seconds": round(spent, 2), "tests_selected": len(nodeids), "selection": kind,
             "timeout_s": round(timeout, 1), "expected_s": round(expected, 2), "worker": w.name}
    if first_limit is not None:
        extra["timeout_first_s"] = round(first_limit, 1)  # the limit that was too low
    if dropped_files:
        extra["rerun_without"] = dropped_files  # test files that failed to collect; see README
    if excluded:
        extra["excluded_alone_failing"] = excluded  # test functions that fail alone, unmutated
    if not nodeids:
        return row_of(m, "error", unjudged=True, first_line="unjudged: no selected test function "
                      f"passes when run alone on the unmutated code ({len(excluded)} fail alone: "
                      f"{', '.join(excluded[:3])})", **extra)
    extra["tests_run"] = run.data.get("ran")
    if run.timed_out:
        if control.code != 0 or control.timed_out:
            return row_of(m, "error", first_line="timeout not confirmed: the same tests, unmutated, "
                          + ("did not finish in 4 x the limit" if control.timed_out
                             else f"exit with code {control.code}"), output_tail=tail(control.output, 6),
                          **extra)
        return row_of(m, "timeout", control_seconds=round(control.seconds, 1),
                      first_line=f"no result in {timeout:.0f} s; the same tests finish in "
                                 f"{control.seconds:.1f} s unmutated", **extra)
    if run.code == 0:
        if not run.data.get("ran"):
            return row_of(m, "error", first_line="pytest exited 0 but ran no test (all skipped?)",
                          output_tail=tail(run.output), **extra)
        if dropped_files:  # only the collection errors of the dropped files notice this mutant
            return row_of(m, "error", first_line=f"collection-only: {', '.join(dropped_files)} "
                          f"cannot be imported, the other {len(nodeids)} selected test functions "
                          "pass", output_tail=tail(run.output, 4), **extra)
        if excluded:
            return row_of(m, "error", unjudged=True, output_tail=tail(run.output, 4),
                          first_line=f"unjudged: {len(nodeids)} selected test functions did not "
                          f"notice it, but {len(excluded)} more fail alone on the unmutated code and "
                          f"were left out ({', '.join(excluded[:3])}): one of them may. Run --confirm",
                          **extra)
        return row_of(m, "survived", output_tail=tail(run.output, 4), **extra)
    if run.code == 1:
        failure = run.data.get("first_failure")
        if not failure:
            return row_of(m, "error", first_line="exit 1 but no failing test was recorded",
                          output_tail=tail(run.output), **extra)
        return row_of(m, "killed", killed_by=failure[0], kill_phase=failure[1], **extra)
    return row_of(m, "error", exit_code=run.code, first_line=first_line(run.output),
                  hint=hint(run.output), failed_to_collect=collect_errors(run.output, w.dir),
                  output_tail=tail(run.output), **extra)


def confirm_job(ctx: Context, w: Worker, m: Mutant, funcs, kind: str) -> dict | None:
    """The whole suite, in its own order, against one mutant that the selected tests did not judge."""
    before = ctx.confirm_from[m.id]
    row = run_job(ctx, w, m, funcs, kind, whole_suite=True)
    if row is None:
        return None
    row.update(confirm=row["status"], status_before_confirm=before["status"],
               tests_selected_before=before["tests_selected"], selection_before=before.get("selection"),
               seconds_before_confirm=before["seconds"])
    return row


def worker_loop(ctx: Context, w: Worker, jobs: queue.Queue):
    try:
        w.prepare()
        w.src_digest0 = w.src_digest()
        while not STOP.is_set():
            try:
                m, funcs, kind = jobs.get_nowait()
            except queue.Empty:
                break
            try:
                row = (confirm_job if ctx.confirm_from else run_job)(ctx, w, m, funcs, kind)
            except Stopped:
                break
            if row is None:
                break
            ctx.record(row)
    except Stop as error:
        with ctx.lock:
            ctx.faults.append(str(error))
        STOP.set()
        kill_all()
    finally:
        restore_worker(ctx, w)


def restore_worker(ctx: Context, w: Worker):
    """Leave no mutated file behind: every source file back to the original."""
    for module, text in ctx.texts.items():
        path = w.src / module
        try:
            if path.read_bytes() != text.encode():
                path.write_bytes(text.encode())
        except OSError:
            pass


def src_digest(self: Worker) -> dict:
    return tree_digest(self.src)


Worker.src_digest = src_digest


# --------------------------------------------------------------------------------------------
# Part 5: results, summary, survivors.md
# --------------------------------------------------------------------------------------------


def load_results(path: Path) -> dict:
    rows = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                rows[row["id"]] = row
    return rows


def score(counts) -> float | None:
    done = counts["killed"] + counts["survived"]
    return counts["killed"] / done if done else None


def summarize(rows: dict, extra: dict) -> dict:
    def blank():
        return {"mutants": 0, **{s: 0 for s in STATUSES}}

    by_module, by_operator, total = collections.defaultdict(blank), collections.defaultdict(blank), blank()
    for row in rows.values():
        for bucket in (by_module[row["module"]], by_operator[row["operator"]], total):
            bucket["mutants"] += 1
            bucket[row["status"]] += 1
    for bucket in (*by_module.values(), *by_operator.values(), total):
        bucket["score"] = score(bucket)
    setups = sum(1 for r in rows.values() if r["status"] == "killed" and r.get("kill_phase") != "call")
    count = lambda pred: sum(1 for r in rows.values() if pred(r))  # noqa: E731
    confirm = {
        "survivors_confirmed_by_the_whole_suite": count(lambda r: r["status"] == "survived" and r.get("confirm")),
        "survivors_not_confirmed": count(lambda r: r["status"] == "survived" and not r.get("confirm")),
        "killed_by_the_whole_suite_only": count(lambda r: r["status"] == "killed" and r.get("confirm")),
        "unjudged_not_confirmed": count(lambda r: r.get("unjudged") and not r.get("confirm")),
    }
    return {**extra, "total": total, "killed_outside_the_call_phase": setups, "confirm": confirm,
            "per_module": dict(sorted(by_module.items())),
            "per_operator": dict(sorted(by_operator.items()))}


SELECTION_NOTE = (
    "The selected tests are the test functions that executed the changed line (for a line that "
    "also ran at import time or in a fixture: every test function that executes any line of the "
    "file, plus the tests of the test files named like the module). A test that only CONSUMES a "
    "value built elsewhere (in a fixture, a module constant, a cached helper, a file the code "
    "wrote) executes no line of the module in its own right and is not selected, so a survivor "
    "below may still be killed by the whole suite. Do not classify it before it is confirmed: "
    "`mutate_run.py --confirm` runs the whole suite, in its own order, against every survivor "
    "that is not confirmed yet. Only a confirmed survivor is equivalent or a test gap.")


def survivors_md(rows: dict, texts: dict, summary: dict) -> str:
    survivors = [r for r in rows.values() if r["status"] == "survived"]
    confirmed = sum(1 for r in survivors if r.get("confirm"))
    out = ["# Survivors", "",
           f"{len(survivors)} survivors, {confirmed} confirmed against the whole suite, "
           f"{len(survivors) - confirmed} judged by the selected tests only.", "", SELECTION_NOTE, "",
           "Classify each confirmed survivor as equivalent (the changed program behaves the same: "
           "say why) or a gap (name the behaviour that no test pins). Lines starting with `-` are "
           "the original, `+` the mutant.", ""]
    by_module = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in survivors:
        by_module[r["module"]][r["function"]].append(r)
    for module in sorted(by_module):
        count = sum(len(v) for v in by_module[module].values())
        out += [f"## {module} ({count} survivors)", ""]
        for function in sorted(by_module[module], key=lambda f: by_module[module][f][0]["line"]):
            out += [f"### {function}", ""]
            for r in sorted(by_module[module][function], key=lambda r: (r["line"], r["col"])):
                text = texts[module]
                diff = difflib.unified_diff(text.split("\n"), apply_edits(text, r["edits"]).split("\n"),
                                            f"a/{module}", f"b/{module}", n=3, lineterm="")
                if r.get("confirm"):
                    verdict = (f"CONFIRMED: the whole suite ({r['tests_selected']} test functions, "
                               f"{r.get('tests_run')} items) does not notice it either.")
                else:
                    verdict = (f"NOT CONFIRMED: judged by the {r['tests_selected']} selected test "
                               "functions only (see the note at the top).")
                out += [f"#### {r['id']}", "",
                        f"{r['operator']} / {r['variant']}; {r['tests_selected']} test functions "
                        f"selected ({r.get('selection')}), {r.get('tests_run')} test items ran. {verdict}",
                        ""]
                if r.get("excluded_alone_failing"):
                    out += ["Left out because they fail alone on the unmutated code: "
                            + ", ".join(r["excluded_alone_failing"]), ""]
                out += ["```diff", *diff, "```", "", "Classification: ", ""]
    if not survivors:
        out += ["No survivors.", ""]
    problems = [r for r in rows.values() if r["status"] in ("error", "timeout")]
    if problems:
        out += ["## Errors and timeouts (not kills)", "",
                "A timeout is reported only when the same tests, unmutated, finish well inside the "
                "limit (`control` below); an `unjudged` error is a mutant that survived the tests "
                "that pass alone while others, which fail alone, were left out: confirm it.", ""]
        for r in sorted(problems, key=lambda r: r["id"]):
            why = r.get("hint") or r.get("first_line", "")
            more = f"{r['seconds']:.1f} s, {r['tests_selected']} test functions ({r.get('selection')})"
            if r["status"] == "timeout":
                more += (f"; limit {r['timeout_s']:.0f} s = factor x expected {r['expected_s']:.1f} s"
                         f", control {r['control_seconds']:.1f} s")
                if r.get("timeout_first_s"):
                    more += f"; the first limit, {r['timeout_first_s']:.0f} s, was too low"
            out.append(f"- `{r['id']}` {r['status']} ({more}): {why}"
                       + (f"; left out, fail alone: {', '.join(r['excluded_alone_failing'])}"
                          if r.get("excluded_alone_failing") else ""))
        out.append("")
    uncovered = collections.defaultdict(set)
    for r in rows.values():
        if r["status"] == "uncovered":
            uncovered[r["module"]].add(r["line"])
    if uncovered:
        out += ["## Uncovered (not run: no in-process test executes the line)", ""]
        for module in sorted(uncovered):
            out.append(f"- `{module}`: {ranges(sorted(uncovered[module]))}")
        out.append("")
    return "\n".join(out)


def ranges(numbers) -> str:
    parts, start = [], None
    for i, n in enumerate(numbers):
        if start is None:
            start = prev = n
        elif n == prev + 1:
            prev = n
        else:
            parts.append(f"{start}-{prev}" if prev != start else str(start))
            start = prev = n
    if start is not None:
        parts.append(f"{start}-{prev}" if prev != start else str(start))
    return ", ".join(parts)


def write_reports(work: Path, texts: dict, extra: dict, out, src_root: Path):
    rows = load_results(work / "results.jsonl")
    texts = dict(texts)  # rows of earlier runs may name modules this run did not read
    for module in {r["module"] for r in rows.values()} - set(texts):
        texts[module] = (src_root / module).read_bytes().decode("utf-8")
    summary = summarize(rows, extra)
    (work / "summary.json").write_text(json.dumps(summary, indent=2))
    (work / "survivors.md").write_text(survivors_md(rows, texts, summary), encoding="utf-8")
    t = summary["total"]
    out(f"results: {t['mutants']} mutants recorded: " + ", ".join(f"{s} {t[s]}" for s in STATUSES)
        + f"; score {t['score']:.3f}" if t["score"] is not None else
        f"results: {t['mutants']} mutants recorded, no score yet")
    for module, c in summary["per_module"].items():
        s = f"{c['score']:.3f}" if c["score"] is not None else "-"
        out(f"  {module:<48} mutants {c['mutants']:>5} killed {c['killed']:>5} survived "
            f"{c['survived']:>4} timeout {c['timeout']:>3} error {c['error']:>3} "
            f"stillborn {c['stillborn']:>3} uncovered {c['uncovered']:>4} score {s}")
    return summary


# --------------------------------------------------------------------------------------------
# Part 6: command line
# --------------------------------------------------------------------------------------------


def parse_args(argv):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--project", default=str(DEFAULT_PROJECT), help="project root (src/, tests/)")
    p.add_argument("--python", help="interpreter that runs the tests (default <project>/.venv/bin/python)")
    p.add_argument("--package", help="the package under src/ (default: the only one)")
    p.add_argument("--work", default=str(HERE / "run"), help="folder for copies, baseline, results")
    p.add_argument("--modules", help="only modules whose path contains one of these (comma separated)")
    p.add_argument("--max-per-module", type=int, help="keep a seeded random sample of this size")
    p.add_argument("--per-line", type=int, default=4, help="most mutants on one source line (4)")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--timeout-factor", type=float, default=5.0)
    p.add_argument("--timeout-min", type=float, default=20.0, help="seconds, the floor of the timeout")
    p.add_argument("--alone-timeout", type=float, default=600.0,
                   help="seconds a test function may take when run alone in the baseline (600)")
    p.add_argument("--import-rule", choices=("wide", "strict"), default="wide",
                   help="wide (default): a line that ever ran outside a test function selects the "
                        "tests of the whole file; strict: only a line no test function covers")
    p.add_argument("--copy", action="append", default=[], help="one more file or folder to copy")
    p.add_argument("--show-dropped", action="store_true", help="with --list: print every dropped mutant")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--list", action="store_true", help="count mutants, run nothing, write nothing")
    mode.add_argument("--estimate", action="store_true", help="estimate the run, write nothing")
    mode.add_argument("--baseline", action="store_true", help="make (or reuse) the baseline, run nothing")
    mode.add_argument("--confirm", action="store_true",
                      help="run the whole suite against every survivor (and every unjudged mutant) "
                           "not confirmed yet; --modules limits which")
    mode.add_argument("--resume", action="store_true", help="skip ids already in results.jsonl")
    mode.add_argument("--fresh", action="store_true", help="move old results aside, start again")
    p.add_argument("--rebaseline", action="store_true", help="make the baseline again")
    return p.parse_args(argv)


def build(project: Project, args, out):
    """Every mutant of the selected modules, after the cap and the parse check."""
    src_root = project.root / "src"
    files = sorted((src_root / project.package).rglob("*.py"))
    wanted = [s for s in (args.modules or "").split(",") if s]
    texts, mutants, dropped, stillborn, generated = {}, [], [], [], 0
    for path in files:
        module = str(path.relative_to(src_root))
        if wanted and not any(w in module for w in wanted):
            continue
        text = path.read_bytes().decode("utf-8")
        texts[module] = text
        found, unplaced = generate(module, text)
        generated += len(found)
        dropped += [{"id": None, **u} for u in unplaced]
        kept, capped = cap_per_line(found, args.per_line, args.seed)
        dropped += [{"id": m.id, "module": module, "reason": f"line-cap({args.per_line})"}
                    for m in capped]
        kept.sort(key=lambda m: (m.line, m.col, m.operator, m.variant))
        if args.max_per_module is not None and len(kept) > args.max_per_module:
            rng = random.Random(f"{args.seed}|{module}|max")
            chosen = {m.id for m in rng.sample(kept, args.max_per_module)}
            dropped += [{"id": m.id, "module": module, "reason": f"max-per-module({args.max_per_module})"}
                        for m in kept if m.id not in chosen]
            kept = [m for m in kept if m.id in chosen]
        for m in kept:
            if check_parses(text, m, module):
                mutants.append(m)
            else:
                m.status = "stillborn"
                stillborn.append(m)
    return texts, mutants, stillborn, dropped, generated


def print_list(mutants, stillborn, dropped, generated, selector, out, show_dropped=False):
    per_module = collections.defaultdict(collections.Counter)
    per_op = collections.defaultdict(collections.Counter)
    for m in mutants:
        per_module[m.module]["mutants"] += 1
        per_op[m.operator]["mutants"] += 1
    for m in stillborn:
        per_module[m.module]["stillborn"] += 1
        per_op[m.operator]["stillborn"] += 1
    for d in dropped:
        key = "dropped"
        per_module[d["module"]][key] += 1
    if selector:
        for m in mutants:
            funcs, why = selector.select(m)
            if funcs is None:
                per_module[m.module]["uncovered"] += 1
                per_op[m.operator]["uncovered"] += 1
    out(f"generated {generated} mutants; kept {len(mutants) + len(stillborn)} after the caps "
        f"({len(dropped)} dropped; a run lists them in dropped.jsonl, --show-dropped here); "
        f"{len(stillborn)} stillborn")
    cols = ("mutants", "stillborn", "dropped", "uncovered")
    out(f"{'module':<50}" + "".join(f"{c:>11}" for c in cols))
    for module in sorted(per_module):
        out(f"{module:<50}" + "".join(f"{per_module[module][c]:>11}" for c in cols))
    out(f"\n{'operator':<50}" + "".join(f"{c:>11}" for c in cols[:2] + cols[3:]))
    for op in sorted(per_op):
        out(f"{op:<50}" + "".join(f"{per_op[op][c]:>11}" for c in cols[:2] + cols[3:]))
    if not selector:
        out("\n(no baseline yet, so no 'uncovered' counts: they appear once a run has made one)")
    if show_dropped:
        out("\ndropped:")
        for d in dropped:
            out(json.dumps(d))


def estimate(mutants, selector, meta, results, workers, out):
    """Hours of a run. Two bounds that hold whatever the tests do, and a central value that is
    given only when enough mutants have finished, in enough modules, to measure what a mutant
    really costs.

    full(S): what a fresh process needs for all the selected tests S (a survivor pays it).
    first(S): what a fresh process needs to run the first of them (the least a kill pays).
    Both come from the suite seconds and the alone-runs, see Selector.full_seconds."""
    if not selector.complete:
        raise Stop("the alone-runs are not complete: run --baseline (or any run) first")
    n_funcs = len(selector.funcs)
    big = sum(1 for b in selector.build if b >= 5)
    out(f"fixed cost of one pytest run {selector.overhead:.2f} s; {big} of {n_funcs} test functions "
        f"pay a one-time cost of 5 s or more when they are the first of a process (largest "
        f"{max(selector.build):.1f} s), which the suite seconds do not show")
    per = {}  # mutant id -> (module, full seconds, first seconds)
    for m in mutants:
        funcs, _ = selector.select(m)
        if funcs is None:
            continue
        keep = [i for i in funcs if i not in selector.fails_alone]
        if keep:
            per[m.id] = (m.module, selector.full_seconds(keep), selector.first_seconds(keep))
    per_module = collections.defaultdict(lambda: [0, 0.0, 0.0])
    for module, full, first in per.values():
        per_module[module][0] += 1
        per_module[module][1] += full
        per_module[module][2] += first
    total_full = sum(v[1] for v in per_module.values())
    total_first = sum(v[2] for v in per_module.values())
    out(f"{'module':<50}{'runnable':>9}{'all survive h':>15}{'all killed first h':>20}   (one worker)")
    for module in sorted(per_module, key=lambda k: -per_module[k][1]):
        n, full, first = per_module[module]
        out(f"{module:<50}{n:>9}{full / 3600:>15.2f}{first / 3600:>20.2f}")
    w = workers
    out(f"runnable mutants {len(per)} in {len(per_module)} modules; with {w} workers:")
    out(f"  upper bound {total_full / w / 3600:.1f} h  (every mutant survives: it runs all its tests)")
    out(f"  lower bound {total_first / w / 3600:.1f} h  (every mutant is killed by the first test it runs)")
    finished = [r for r in results.values() if r["id"] in per and r.get("seconds")
                and r["status"] in ("killed", "survived", "timeout", "error")]
    sample = collections.defaultdict(list)
    for r in finished:
        sample[r["module"]].append(r)
    out(f"finished mutants to learn from: {len(finished)} in {len(sample)} modules "
        + ", ".join(f"{s} {sum(r['status'] == s for r in finished)}"
                    for s in ("killed", "survived", "timeout", "error")))
    # a module is usable when every one of its runnable mutants has finished, or two or more have
    thin = [k for k in per_module if len(sample[k]) < min(2, per_module[k][0])]
    if len(finished) >= 100 and len(sample) >= 5 and not thin:
        seconds, se = stratified([(per_module[k][0], [r.get("seconds_before_confirm", r["seconds"])
                                                      for r in sample[k]]) for k in sample])
        low, high = max(seconds - 1.96 * se, total_first), min(seconds + 1.96 * se, total_full)
        done = sum(len(v) for v in sample.values())
        complete = sum(1 for k in sample if len(sample[k]) == per_module[k][0])
        out(f"  central {seconds / w / 3600:.1f} h, about 95% range {low / w / 3600:.1f} to "
            f"{high / w / 3600:.1f} h  (seconds of a mutant, mean of the finished ones of each module "
            f"times the module's runnable count; {complete} modules finished whole, the others "
            f"sampled; kills cost the one-time cost of their first test and survivors all of "
            f"full(S), so the mean is not proportional to full(S))")
        # what --confirm takes: survivors and unjudged mutants, and those it has already settled
        wanted = lambda r: bool(r.get("confirm") or r["status"] == "survived" or r.get("unjudged"))  # noqa: E731
        surv, surv_se = stratified([(per_module[k][0], [wanted(r) for r in sample[k]]) for k in sample])
        confirm = [r["seconds"] for r in results.values() if r.get("confirm")]
        suite = statistics.mean(confirm) if confirm else meta["seconds_plain"]
        out(f"confirm stage (optional, --confirm): about {surv:.0f} mutants to confirm (95% range "
            f"{max(surv - 1.96 * surv_se, 0):.0f} to {surv + 1.96 * surv_se:.0f}) x {suite:.0f} s "
            f"({'measured confirm runs' if confirm else 'the plain suite pass'}) / {w} workers = "
            f"{surv * suite / w / 3600:.1f} h ({max(surv - 1.96 * surv_se, 0) * suite / w / 3600:.1f} "
            f"to {(surv + 1.96 * surv_se) * suite / w / 3600:.1f} h)")
    else:
        why = (f"{len(thin)} of the {len(per_module)} modules have fewer than 2 finished mutants"
               if thin else f"only {len(finished)} finished in {len(sample)} modules")
        out(f"  no central estimate ({why}): it needs 100 finished mutants in 5 modules or more and "
            f"2 or more in every module, as a random sample (--max-per-module 6 gives it). The "
            f"bounds above are all that is known.")
    out("  the upper bound counts no timeout (a mutant that loops costs its limit, 5 x full(S) or "
        "20 s, plus a control run); the central estimate includes those the sample had")


def stratified(groups):
    """Estimate of a sum over all mutants from a random sample in every module.
    groups: [(N runnable mutants of the module, [values of the n that finished])].
    Returns (sum of N * mean, standard error), the usual estimator for a stratified sample:
    variance = sum N^2 (1 - n/N) s^2 / n (zero for a module that finished whole)."""
    total = var = 0.0
    for size, ys in groups:
        n = len(ys)
        mean = sum(ys) / n
        total += size * mean
        if 2 <= n < size:
            var += size * size * (1 - n / size) * sum((y - mean) ** 2 for y in ys) / (n - 1) / n
    return total, var ** 0.5


def load_selector(work: Path, project: Project, args):
    """(meta, selector) of the saved baseline when it fits the sources, else (None, None)."""
    meta_path = work / "baseline" / "meta.json"
    if not meta_path.exists():
        return None, None
    saved = json.loads(meta_path.read_text())
    if saved.get("fingerprint") != project.fingerprint():
        return None, None
    alone = load_alone(work, saved["fingerprint"])
    return saved, Selector(work, saved, work / "workers" / "w1" / "src", args.import_rule == "wide", alone)


def main(argv=None) -> int:
    args = parse_args(argv)
    if sys.version_info[:2] != (3, 12):
        print(f"warning: running under Python {sys.version.split()[0]}; the project is 3.12",
              file=sys.stderr)
    root = Path(args.project).resolve()
    python = args.python or str(root / ".venv" / "bin" / "python")
    if not Path(python).exists():
        python = sys.executable
    work = Path(args.work).resolve()
    out = lambda text: print(text, flush=True)  # noqa: E731
    try:
        project = Project(root, python, args.package, args.copy)
        have = subprocess.run([python, "-c", "import sys; print(sys.version_info[:2])"],
                              capture_output=True, text=True).stdout.strip()
        if have != str(sys.version_info[:2]):
            raise Stop(f"the test interpreter is Python {have} but the tool runs on "
                       f"{sys.version_info[:2]}: the 'still parses' check would not match")
        if args.list or args.estimate:  # these two write nothing, not even the work folder
            texts, mutants, stillborn, dropped, generated = build(project, args, out)
            meta, selector = load_selector(work, project, args)
            if args.list:
                print_list(mutants, stillborn, dropped, generated, selector, out, args.show_dropped)
                return 0
            if selector is None:
                raise Stop("no baseline for these sources yet: run --baseline to make it")
            estimate(mutants, selector, meta, load_results(work / "results.jsonl"), args.workers, out)
            return 0
        work.mkdir(parents=True, exist_ok=True)
        install_signal_handlers()
        if args.baseline:
            prepare(args, project, work, out)
            return 0
        if args.confirm:
            return run_confirm(args, project, work, out)
        texts, mutants, stillborn, dropped, generated = build(project, args, out)
        return run_all(args, project, work, texts, mutants, stillborn, dropped, generated, out)
    except Stop as error:
        print(f"mutate_run: {error}", file=sys.stderr)
        return 2
    except Stopped:
        print("stopped by a signal; nothing is left mutated; --resume continues", file=sys.stderr)
        return 3


def prepare(args, project, work, out):
    """The workers, the baseline (made once), the alone-runs (made once) and the selector."""
    workers = [Worker(f"w{i + 1}", work / "workers" / f"w{i + 1}", project, work / "plugin", out)
               for i in range(max(args.workers, 1))]
    (work / "plugin").mkdir(exist_ok=True)
    (work / "plugin" / "mut_plugin.py").write_text(PLUGIN)
    workers[0].prepare()  # the first worker also runs the baseline
    meta = make_baseline(work, project, workers[0], out, args.rebaseline)
    if args.rebaseline:
        alone_file(work).unlink(missing_ok=True)
    alone = make_alone(work, project, workers, meta, args, out)
    selector = Selector(work, meta, workers[0].src, args.import_rule == "wide", alone)
    if selector.unmapped:
        out(f"baseline: {len(selector.unmapped)} coverage contexts matched no collected test "
            f"(treated like import-time lines): {list(selector.unmapped)[:3]}")
    n = len(selector.funcs)
    big = [i for i in range(n) if selector.build[i] >= 5]
    failing = [selector.funcs[i] for i in sorted(selector.fails_alone)]
    out(f"baseline: {len(meta['items'])} tests in {n} test functions; coverage pass "
        f"{meta['seconds_coverage']} s, plain pass {meta['seconds_plain']} s, fixed cost of one pytest "
        f"run {selector.overhead:.2f} s (the quickest alone-run)")
    out(f"baseline: {len(big)} test functions pay a one-time cost of 5 s or more when run alone "
        f"(largest {max(selector.build):.1f} s); the timeouts and the estimate count it")
    out(f"baseline: {len(failing)} test functions fail when run alone on the unmutated code: "
        f"they are left out of the mutant runs and a mutant they might notice is 'unjudged'"
        + (f" ({', '.join(failing[:3])})" if failing else ""))
    out(f"baseline: {len(selector.blind)} test functions execute no src line in process: only the "
        "name rule (tests of files named like the module) and --confirm can reach them")
    return workers, meta, selector


def execute(ctx: Context, workers: list, todo: list, out):
    """Run the jobs on the workers; returns the list of problems found at the end."""
    jobs: queue.Queue = queue.Queue()
    for item in todo:
        jobs.put(item)
    ctx.total = len(todo)

    def leave():  # last line of defence, also on an exception in the main thread
        STOP.set()
        kill_all()
        for w in workers:
            restore_worker(ctx, w)

    import atexit

    atexit.register(leave)
    threads = []
    for w in workers:
        t = threading.Thread(target=worker_loop, args=(ctx, w, jobs), name=w.name)
        t.start()
        threads.append(t)
    while any(t.is_alive() for t in threads):
        for t in threads:
            t.join(0.3)
    ctx.results.close()
    bad = []
    for w in workers:  # nothing may be left mutated, whatever happened
        for module, text in ctx.texts.items():
            if (w.src / module).read_bytes() != text.encode():
                bad.append(f"{w.name}: {module} is still mutated")
        if tree_digest(w.dir / "tests") != tree_digest(ctx.project.root / "tests"):
            bad.append(f"{w.name}: tests/ differs from the original")
    return bad


def finish(args, project, work, ctx, texts, selector, meta, bad, extra, out) -> int:
    """summary.json, survivors.md, the printed tables; the exit code."""
    # the mutants that were not recorded: not started, or running when the signal came
    not_run = ctx.total - ctx.done
    summary_extra = {
        "project": str(project.root), "python": project.python, "seed": args.seed,
        "per_line": args.per_line, "max_per_module": args.max_per_module,
        "modules_filter": args.modules, "workers": args.workers,
        "timeout_factor": args.timeout_factor, "timeout_min": args.timeout_min,
        "to_run": ctx.total, "recorded_by_this_run": ctx.done, "not_run_because_stopped": not_run,
        "faults": ctx.faults + bad, "wall_seconds": round(time.monotonic() - ctx.started, 1),
        "baseline": {k: meta[k] for k in ("seconds_coverage", "seconds_plain", "made")} | {
            "overhead_seconds": round(selector.overhead, 2),
            "tests_collected": len(meta["items"]), "test_functions": len(selector.funcs),
            "fail_alone": len(selector.fails_alone), "run_no_src_line": len(selector.blind)},
        "tests_failing_alone_unmutated": [selector.funcs[i] for i in sorted(selector.fails_alone)],
        "unmapped_contexts": len(selector.unmapped), **extra}
    write_reports(work, texts, summary_extra, out, project.root / "src")
    for line in ctx.faults + bad:
        out(f"FAULT: {line}")
    if STOP.is_set() or ctx.faults or bad:
        out(f"stopped early; {not_run} of the {ctx.total} mutants to run were not recorded "
            "(not started, or running when the signal came); use --resume to continue")
        return 3
    return 0


def run_all(args, project, work, texts, mutants, stillborn, dropped, generated, out):
    results_path = work / "results.jsonl"
    if results_path.exists() and results_path.stat().st_size and not (args.resume or args.fresh):
        raise Stop(f"{results_path} exists: pass --resume to continue it or --fresh to start again")
    if args.fresh:
        old = work / time.strftime("old-%Y%m%d-%H%M%S")
        old.mkdir()
        for name in ("results.jsonl", "summary.json", "survivors.md"):
            if (work / name).exists():
                shutil.move(str(work / name), old / name)
        out(f"--fresh: previous results moved to {old}")
    workers, meta, selector = prepare(args, project, work, out)
    # what this run left out and why (a --list shows the same counts and writes nothing)
    (work / "dropped.jsonl").write_text("".join(json.dumps(d) + "\n" for d in dropped))
    results = load_results(results_path)
    todo, rows_now = [], []
    for m in stillborn:
        if m.id not in results:
            rows_now.append(row_of(m, "stillborn"))
    for m in mutants:
        if m.id in results:
            continue
        funcs, kind = selector.select(m)
        if funcs is None:
            rows_now.append(row_of(m, "uncovered", reason=kind))
        else:
            todo.append((m, funcs, kind))
    ctx = Context(args, project, work, meta, selector, texts)
    for row in rows_now:
        ctx.results.write(json.dumps(row) + "\n")
    ctx.results.flush()
    kinds = collections.Counter(k for _, _, k in todo)
    out(f"{generated} mutants generated, {len(dropped)} dropped by the caps (dropped.jsonl), "
        f"{len(stillborn)} stillborn, {sum(r['status'] == 'uncovered' for r in rows_now)} uncovered "
        f"(not run), {len(results)} already in results.jsonl (skipped), {len(todo)} to run "
        f"({kinds['line']} by line coverage, {kinds['file']} by file-wide selection), "
        f"{args.workers} workers")
    bad = execute(ctx, workers, todo, out)
    return finish(args, project, work, ctx, texts, selector, meta, bad,
                  {"mode": "run", "generated": generated, "dropped": len(dropped),
                   "dropped_file": "dropped.jsonl"}, out)


def run_confirm(args, project, work, out):
    """The whole suite against each survivor (and unjudged mutant) that is not confirmed yet."""
    results_path = work / "results.jsonl"
    rows = load_results(results_path)
    if not rows:
        raise Stop(f"{results_path} is empty or missing: nothing to confirm")
    wanted = [s for s in (args.modules or "").split(",") if s]
    targets = {i: r for i, r in rows.items()
               if (r["status"] == "survived" or (r["status"] == "error" and r.get("unjudged")))
               and not r.get("confirm") and (not wanted or any(w in r["module"] for w in wanted))}
    workers, meta, selector = prepare(args, project, work, out)
    funcs = list(range(len(selector.funcs)))  # the whole suite, in its own order
    texts = {}
    for module in {r["module"] for r in targets.values()}:
        texts[module] = (project.root / "src" / module).read_bytes().decode("utf-8")
    todo = [(mutant_from_row(r), funcs, "whole-suite") for r in
            sorted(targets.values(), key=lambda r: (r["module"], r["line"], r["col"]))]
    out(f"confirm: {len(todo)} survivors or unjudged mutants not yet confirmed, each against the whole "
        f"suite ({len(funcs)} test functions, about {meta['seconds_plain']:.1f} s a run), {args.workers} "
        f"workers; {len(rows) - len(targets)} other rows left as they are")
    ctx = Context(args, project, work, meta, selector, texts, confirm_from=targets)
    bad = execute(ctx, workers, todo, out)
    return finish(args, project, work, ctx, texts, selector, meta, bad, {"mode": "confirm"}, out)


def install_signal_handlers():
    """Ctrl-C, kill and hangup stop the tool cleanly, in every phase (the baseline included): a
    running pytest is killed, no new one starts, the files are restored by their workers."""
    def handler(signum, frame):
        if not STOP.is_set():
            print(f"signal {signum}: stopping, killing running tests, restoring files ...", flush=True)
        STOP.set()
        kill_all()

    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, handler)


if __name__ == "__main__":
    sys.exit(main())
