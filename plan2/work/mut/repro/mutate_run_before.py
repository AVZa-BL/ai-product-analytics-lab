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
        """One run of the pytest command of the design; the plugin writes a side file."""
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
    # The fixed cost of one pytest run (start-up, collection, one fast test): the quickest test
    # function that also passes when run alone (a test that needs another one first is skipped).
    probes = []
    for item in sorted(plain.data["items"], key=lambda it: durations.get(it[0], 0))[:20]:
        quickest = item
        probes = [worker.pytest([quickest[1]], timeout=120) for _ in range(3)]
        if all(run.code == 0 for run in probes):
            break
        out(f"baseline: {quickest[1]} fails when run alone (it needs another test first); "
            "trying the next quickest for the overhead probe")
    else:
        raise Stop("baseline: none of the 20 quickest tests passes when run alone")
    probes = [run.seconds for run in probes]
    meta = {
        "format": BASELINE_FORMAT, "fingerprint": fingerprint,
        "made": time.strftime("%Y-%m-%d %H:%M:%S"), "python": sys.version.split()[0],
        "items": plain.data["items"], "durations": durations,
        "seconds_coverage": round(cov.seconds, 1), "seconds_plain": round(plain.seconds, 1),
        "overhead_seconds": round(statistics.median(probes), 2), "probe_test": quickest[1],
        "tests_ran_plain": plain.data["ran"],
    }
    meta_path.write_text(json.dumps(meta))
    return meta


class Selector:
    """Which test functions to run for a mutant, from the coverage contexts."""

    def __init__(self, work: Path, meta: dict, src_root: Path, wide: bool = True):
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
        order = sorted(funcs, key=lambda i: (i not in like, self.seconds[i], i))
        return order, kind


# --------------------------------------------------------------------------------------------
# Part 4: the run
# --------------------------------------------------------------------------------------------


class Context:
    def __init__(self, args, project, work, meta, selector, texts):
        self.args, self.project, self.work, self.meta = args, project, work, meta
        self.selector, self.texts = selector, texts
        self.lock = threading.Lock()
        self.control_cache: dict[str, bool] = {}
        self.bad_funcs: set[str] = set()  # test functions that fail alone on the unmutated code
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
                 + (f"  (eta {eta / 60:.0f} min)" if n % 25 == 0 else ""))


def row_of(m: Mutant, status: str, **extra) -> dict:
    row = {"id": m.id, "module": m.module, "function": m.function, "line": m.line, "col": m.col,
           "operator": m.operator, "variant": m.variant, "original": m.original,
           "mutated": m.mutated, "edits": m.edits, "status": status, "seconds": 0.0,
           "tests_selected": 0, "killed_by": None}
    row.update(extra)
    return row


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
    finally:
        seen = path.read_bytes()
        path.write_bytes(orig_bytes)
    if path.read_bytes() != orig_bytes:
        raise WorkerFault(f"{w.name}: {path} could not be restored")
    if seen != mutated and not STOP.is_set():
        raise WorkerFault(f"{w.name}: a test changed {path} while the mutant was in place")
    if STOP.is_set():
        return None
    if w.src_digest() != w.src_digest0:
        raise WorkerFault(f"{w.name}: the files under src/ differ from the original after a run")
    return run


def run_job(ctx: Context, w: Worker, m: Mutant, funcs, kind: str) -> dict | None:
    """One mutant -> one result row (None when told to stop). Usually one pytest run; a second
    when test files cannot be imported under the mutant (they are left out), and one more
    for every killing test that fails on the unmutated code too when run alone (left out)."""
    sel = ctx.selector
    timeout = max(ctx.args.timeout_min, ctx.args.timeout_factor * sum(sel.seconds[i] for i in funcs))
    with ctx.lock:
        known_bad = set(ctx.bad_funcs)
    excluded = [sel.funcs[i] for i in funcs if sel.funcs[i] in known_bad]
    nodeids = [sel.funcs[i] for i in funcs if sel.funcs[i] not in known_bad]
    dropped_files: list = []
    spent, run = 0.0, None
    while nodeids:
        run = attempt(ctx, w, m, nodeids, timeout)
        if run is None:
            return None
        spent += run.seconds
        if run.code in (2, 4) and not run.timed_out:
            # a test file that imports src at module level cannot even be collected under some
            # mutants, and that hides every other test. pytest names one such file per run (exit 4
            # stops at the first), so repeat without the named files until none is named: every
            # pass drops at least one file, so it ends
            broken = collect_errors(run.output, w.dir)
            left = [n for n in nodeids if n.split("::")[0] not in broken]
            if broken and left and len(left) < len(nodeids):
                dropped_files, nodeids = sorted(set(dropped_files) | set(broken)), left
                continue
        if run.code == 1 and run.data.get("first_failure"):
            killer = run.data["first_failure"][0]
            if not control_ok(ctx, w, killer):  # it needs another test first: it cannot judge
                bad = sel.func_of_item.get(killer) or re.sub(r"\[.*\]$", "", killer)
                with ctx.lock:
                    ctx.bad_funcs.add(bad)
                excluded.append(bad)
                nodeids = [n for n in nodeids if n != bad]
                continue
        break
    extra = {"seconds": round(spent, 2), "tests_selected": len(nodeids), "selection": kind,
             "timeout_s": round(timeout, 1), "worker": w.name}
    if dropped_files:
        extra["rerun_without"] = dropped_files  # test files that failed to collect; see README
    if excluded:
        extra["excluded_alone_failing"] = excluded  # test functions that fail alone, unmutated
    if not nodeids:
        return row_of(m, "error", first_line="no selected test function can be judged: "
                      f"{len(excluded)} fail when run alone on the unmutated code "
                      f"({', '.join(excluded[:3])})", **extra)
    extra["tests_run"] = run.data.get("ran")
    if run.timed_out:
        return row_of(m, "timeout", **extra)
    if run.code == 0:
        if not run.data.get("ran"):
            return row_of(m, "error", first_line="pytest exited 0 but ran no test (all skipped?)",
                          output_tail=tail(run.output), **extra)
        if dropped_files:  # only the collection errors of the dropped files notice this mutant
            return row_of(m, "error", first_line=f"collection-only: {', '.join(dropped_files)} "
                          f"cannot be imported, the other {len(nodeids)} selected test functions "
                          "pass", output_tail=tail(run.output, 4), **extra)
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


def control_ok(ctx: Context, w: Worker, killer: str) -> bool:
    """A kill counts only if the killing test passes on the unmutated code when run alone."""
    with ctx.lock:
        known = ctx.control_cache.get(killer)
    if known is not None:
        return known
    run = w.pytest([killer], timeout=max(ctx.args.timeout_min, 120))
    ok = run.code == 0 and not run.timed_out
    with ctx.lock:
        ctx.control_cache[killer] = ok
    return ok


def worker_loop(ctx: Context, w: Worker, jobs: queue.Queue):
    try:
        w.prepare()
        w.src_digest0 = w.src_digest()
        while not STOP.is_set():
            try:
                m, funcs, kind = jobs.get_nowait()
            except queue.Empty:
                break
            row = run_job(ctx, w, m, funcs, kind)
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
    alone = sorted({t for r in rows.values() for t in r.get("excluded_alone_failing", [])})
    return {**extra, "total": total, "killed_outside_the_call_phase": setups,
            "tests_failing_alone_unmutated": alone,
            "per_module": dict(sorted(by_module.items())),
            "per_operator": dict(sorted(by_operator.items()))}


def survivors_md(rows: dict, texts: dict, summary: dict) -> str:
    out = ["# Survivors", "",
           "Each survivor is a change that no selected test noticed. Classify it as equivalent "
           "(the changed program behaves the same: say why) or a gap (name the behaviour that no "
           "test pins). Lines starting with `-` are the original, `+` the mutant.", ""]
    survivors = [r for r in rows.values() if r["status"] == "survived"]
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
                out += [f"#### {r['id']}", "",
                        f"{r['operator']} / {r['variant']}; {r['tests_selected']} test functions "
                        f"selected ({r.get('selection')}), {r.get('tests_run')} test items ran.", "",
                        "```diff", *diff, "```", "", "Classification: ", ""]
    if not survivors:
        out += ["No survivors.", ""]
    problems = [r for r in rows.values() if r["status"] in ("error", "timeout")]
    if problems:
        out += ["## Errors and timeouts (not kills)", ""]
        for r in sorted(problems, key=lambda r: r["id"]):
            out.append(f"- `{r['id']}` {r['status']}: {r.get('hint') or r.get('first_line', '')}"
                       + (f" (first output line: {r['first_line']})" if r.get("hint") else ""))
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


def write_reports(work: Path, texts: dict, extra: dict, out):
    rows = load_results(work / "results.jsonl")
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
    p.add_argument("--import-rule", choices=("wide", "strict"), default="wide",
                   help="wide (default): a line that ever ran outside a test function selects the "
                        "tests of the whole file; strict: only a line no test function covers")
    p.add_argument("--copy", action="append", default=[], help="one more file or folder to copy")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--list", action="store_true", help="count mutants, run nothing")
    mode.add_argument("--estimate", action="store_true", help="estimate the run from the baseline")
    mode.add_argument("--baseline", action="store_true", help="make (or reuse) the baseline, run nothing")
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


def print_list(mutants, stillborn, dropped, generated, selector, out):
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
        f"({len(dropped)} dropped: see dropped.jsonl); {len(stillborn)} stillborn")
    cols = ("mutants", "stillborn", "dropped", "uncovered")
    out(f"{'module':<50}" + "".join(f"{c:>11}" for c in cols))
    for module in sorted(per_module):
        out(f"{module:<50}" + "".join(f"{per_module[module][c]:>11}" for c in cols))
    out(f"\n{'operator':<50}" + "".join(f"{c:>11}" for c in cols[:2] + cols[3:]))
    for op in sorted(per_op):
        out(f"{op:<50}" + "".join(f"{per_op[op][c]:>11}" for c in cols[:2] + cols[3:]))
    if not selector:
        out("\n(no baseline yet, so no 'uncovered' counts: they appear once a run has made one)")


def estimate(mutants, selector, meta, results, workers, out):
    """Hours of a run: a fixed cost per pytest run plus the share of the selected tests' time
    that really runs (all of it for a survivor, less for a kill)."""
    over = meta["overhead_seconds"]
    selected = {}  # mutant id -> (module, seconds of its selected tests)
    for m in mutants:
        funcs, _ = selector.select(m)
        if funcs is not None:
            selected[m.id] = (m.module, sum(selector.seconds[i] for i in funcs))
    finished = [r for r in results.values()
                if r["id"] in selected and r["status"] in ("killed", "survived", "timeout")]
    spent = sum(max(r["seconds"] - over, 0.0) for r in finished)
    available = sum(selected[r["id"]][1] for r in finished)
    share = spent / available if available else None
    out(f"fixed cost of one pytest run (baseline probe): {over:.2f} s")
    out(f"share of the selected tests' time that really runs, fitted on {len(finished)} finished "
        f"mutants: " + (f"{share:.3f}" if share is not None else "none finished yet, using 1.0"))
    use = 1.0 if share is None else share
    per_module = collections.defaultdict(lambda: [0, 0.0])
    for module, seconds in selected.values():
        per_module[module][0] += 1
        per_module[module][1] += seconds
    out(f"{'module':<50}{'runnable':>9}{'sel. time s':>13}{'est. h (1 worker)':>19}")
    cost = lambda n, t: (n * over + use * t) / 3600  # noqa: E731
    for module in sorted(per_module, key=lambda k: -cost(*per_module[k])):
        n, t = per_module[module]
        out(f"{module:<50}{n:>9}{t:>13.0f}{cost(n, t):>19.2f}")
    n = sum(v[0] for v in per_module.values())
    t = sum(v[1] for v in per_module.values())
    out(f"runnable mutants {n}; sum of their selected tests' time {t:.0f} s")
    out(f"estimate {cost(n, t) / workers:.1f} h with {workers} workers "
        f"(lower bound {n * over / workers / 3600:.1f} h if the tests cost nothing; "
        f"upper bound {(n * over + t) / workers / 3600:.1f} h if every mutant ran all its tests)")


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
    work.mkdir(parents=True, exist_ok=True)
    out = lambda text: print(text, flush=True)  # noqa: E731
    try:
        project = Project(root, python, args.package, args.copy)
        have = subprocess.run([python, "-c", "import sys; print(sys.version_info[:2])"],
                              capture_output=True, text=True).stdout.strip()
        if have != str(sys.version_info[:2]):
            raise Stop(f"the test interpreter is Python {have} but the tool runs on "
                       f"{sys.version_info[:2]}: the 'still parses' check would not match")
        texts, mutants, stillborn, dropped, generated = build(project, args, out)
        (work / "dropped.jsonl").write_text("".join(json.dumps(d) + "\n" for d in dropped))
        meta_path = work / "baseline" / "meta.json"
        meta = selector = None
        if meta_path.exists():
            saved = json.loads(meta_path.read_text())
            if saved.get("fingerprint") == project.fingerprint():
                meta, selector = saved, Selector(work, saved, work / "workers" / "w1" / "src",
                                                 args.import_rule == "wide")
        if args.list:
            print_list(mutants, stillborn, dropped, generated, selector, out)
            return 0
        if args.estimate:
            if selector is None:
                raise Stop("no baseline for these sources yet: run once (or --workers 1 on a small "
                           "--modules) to make it")
            estimate(mutants, selector, meta, load_results(work / "results.jsonl"), args.workers, out)
            return 0
        return run_all(args, project, work, texts, mutants, stillborn, dropped, generated, meta,
                       selector, out)
    except Stop as error:
        print(f"mutate_run: {error}", file=sys.stderr)
        return 2


def run_all(args, project, work, texts, mutants, stillborn, dropped, generated, meta, selector, out):
    results_path = work / "results.jsonl"
    if (results_path.exists() and results_path.stat().st_size and not (args.resume or args.fresh)
            and not args.baseline):
        raise Stop(f"{results_path} exists: pass --resume to continue it or --fresh to start again")
    if args.fresh:
        old = work / time.strftime("old-%Y%m%d-%H%M%S")
        old.mkdir()
        for name in ("results.jsonl", "summary.json", "survivors.md"):
            if (work / name).exists():
                shutil.move(str(work / name), old / name)
        out(f"--fresh: previous results moved to {old}")
    plugin_dir = work / "plugin"
    plugin_dir.mkdir(exist_ok=True)
    (plugin_dir / "mut_plugin.py").write_text(PLUGIN)
    workers = [Worker(f"w{i + 1}", work / "workers" / f"w{i + 1}", project, plugin_dir, out)
               for i in range(max(args.workers, 1))]
    # the first worker also runs the baseline
    workers[0].prepare()
    if meta is None:
        meta = make_baseline(work, project, workers[0], out, args.rebaseline)
        selector = Selector(work, meta, workers[0].src, args.import_rule == "wide")
    elif args.rebaseline:
        meta = make_baseline(work, project, workers[0], out, True)
        selector = Selector(work, meta, workers[0].src, args.import_rule == "wide")
    else:
        out(f"baseline: reusing {work / 'baseline' / 'meta.json'} (made {meta['made']}; "
            "sources and tests unchanged)")
    if selector.unmapped:
        out(f"baseline: {len(selector.unmapped)} coverage contexts matched no collected test "
            f"(treated like import-time lines): {list(selector.unmapped)[:3]}")
    if args.baseline:
        out(f"baseline: {len(meta['items'])} tests in {len(selector.funcs)} test functions; coverage "
            f"pass {meta['seconds_coverage']} s, plain pass {meta['seconds_plain']} s, fixed cost of "
            f"one pytest run {meta['overhead_seconds']} s ({meta['probe_test']})")
        return 0
    results = load_results(results_path)
    jobs: queue.Queue = queue.Queue()
    todo = []
    rows_now = []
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
    for item in todo:
        jobs.put(item)
    ctx.total = len(todo)
    kinds = collections.Counter(k for _, _, k in todo)
    out(f"{generated} mutants generated, {len(dropped)} dropped by the caps (dropped.jsonl), "
        f"{len(stillborn)} stillborn, {sum(r['status'] == 'uncovered' for r in rows_now)} uncovered "
        f"(not run), {len(results)} already in results.jsonl (skipped), {len(todo)} to run "
        f"({kinds['line']} by line coverage, {kinds['file']} by file-wide selection), "
        f"{args.workers} workers")
    install_signal_handlers(ctx, workers)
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
        for module, text in texts.items():
            if (w.src / module).read_bytes() != text.encode():
                bad.append(f"{w.name}: {module} is still mutated")
        if tree_digest(w.dir / "tests") != tree_digest(project.root / "tests"):
            bad.append(f"{w.name}: tests/ differs from the original")
    pending = sum(1 for _ in range(jobs.qsize()))
    extra = {"project": str(project.root), "python": project.python, "seed": args.seed,
             "per_line": args.per_line, "max_per_module": args.max_per_module,
             "modules_filter": args.modules, "workers": args.workers,
             "timeout_factor": args.timeout_factor, "timeout_min": args.timeout_min,
             "generated": generated, "dropped": len(dropped), "dropped_file": "dropped.jsonl",
             "not_run_because_stopped": pending, "faults": ctx.faults + bad,
             "wall_seconds": round(time.monotonic() - ctx.started, 1),
             "baseline": {k: meta[k] for k in ("seconds_coverage", "seconds_plain",
                                              "overhead_seconds", "made")} | {
                 "tests_collected": len(meta["items"]),
                 "test_functions": len(selector.funcs)},
             "unmapped_contexts": len(selector.unmapped)}
    write_reports(work, texts, extra, out)
    for line in ctx.faults + bad:
        out(f"FAULT: {line}")
    if STOP.is_set() or ctx.faults or bad:
        out(f"stopped early; {pending} mutants not run; use --resume to continue")
        return 3
    return 0


def install_signal_handlers(ctx, workers):
    def handler(signum, frame):
        if not STOP.is_set():
            ctx.say(f"signal {signum}: stopping, killing running tests, restoring files ...")
        STOP.set()
        kill_all()

    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, handler)

    def leave():  # last line of defence, also on an exception in the main thread
        STOP.set()
        kill_all()
        for w in workers:
            restore_worker(ctx, w)

    import atexit

    atexit.register(leave)


if __name__ == "__main__":
    sys.exit(main())
