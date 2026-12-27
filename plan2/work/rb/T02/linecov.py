"""Line coverage of chosen modules by the T02 tests (stdlib only): prints the lines never executed."""
import ast
import os
import sys
import threading

tree = os.path.abspath(sys.argv[1])
mods = sys.argv[2].split(",")
files = {os.path.join(tree, "src/analyst_iv_diagnose", m) for m in mods}
hit: dict[str, set[int]] = {f: set() for f in files}


def tracer(frame, event, arg):
    name = frame.f_code.co_filename
    if name not in files:
        return None
    if event == "line":
        hit[name].add(frame.f_lineno)
    return tracer


def outer(frame, event, arg):
    if frame.f_code.co_filename in files:
        hit[frame.f_code.co_filename].add(frame.f_lineno)
        return tracer
    return None


sys.settrace(outer)
threading.settrace(outer)
import pytest  # noqa: E402

os.chdir(tree)
sys.path.insert(0, os.path.join(tree, "src"))
code = pytest.main(["-q", "-p", "no:cacheprovider", *sys.argv[3:]])
sys.settrace(None)
for f in sorted(files):
    src = open(f).read()
    lines = set()
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.stmt) and not isinstance(node, (ast.Import, ast.ImportFrom)):
            lines.add(node.lineno)
    # a docstring statement is an Expr of a Constant: skip
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
            lines.discard(node.lineno)
    missed = sorted(lines - hit[f])
    print(os.path.basename(f), "statements", len(lines), "missed", missed)
