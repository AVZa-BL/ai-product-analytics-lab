import re, sys, dis
from pathlib import Path
P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
BLOCK = re.compile(r"<!-- file: (?P<path>[^ ]+) -->\n(?P<fence>`{3,})[^\n]*\n(?:(?P=fence)\n|(?P<body>.*?)\n(?P=fence)\n)", re.S)
def lines_of(src):
    code = compile(src, "x", "exec")
    out = set()
    def walk(c):
        for _, _, ln in c.co_lines():
            if ln is not None: out.add(ln)
        for k in c.co_consts:
            if hasattr(k, "co_lines"): walk(k)
    walk(code)
    return out
import ast
def stmt_lines(src):
    tree = ast.parse(src)
    out = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.stmt) and not isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
            out.add(n.lineno)
        elif isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            out.add(n.lineno)
    return out
for d in ("sections-old", "sections"):
    t = (P / d / "T14.md").read_text()
    tot_co = tot_st = 0
    for m in BLOCK.finditer(t):
        p = m.group("path")
        if "/src/" in p:
            src = m.group("body") + "\n"
            a, b = len(lines_of(src)), len(stmt_lines(src))
            tot_co += a; tot_st += b
            print(d, p.split("/")[-1], a, b)
    print(d, "TOTAL co_lines", tot_co, "stmt", tot_st)
