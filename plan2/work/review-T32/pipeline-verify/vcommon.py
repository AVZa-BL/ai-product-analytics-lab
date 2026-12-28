"""Own helpers for the skeptic probes."""
from __future__ import annotations
import contextlib, io, shutil, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).parent
CASE = HERE.parent / "pipeline" / "case44"
RUNS = HERE / "runs"
from analyst_iv_diagnose.cli import main

FILES = {"header": "header.md", "brief": "brief.md", "breakdown": "breakdown.csv",
         "changelog": "changelog.csv", "retention": "retention.csv", "players": "players.csv"}

def variant(name, **files):
    folder = HERE / "variants" / name
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    paths = {}
    for role, fn in FILES.items():
        if role in files:
            if files[role] is None:
                continue
            (folder / fn).write_text(files[role])
        else:
            (folder / fn).write_bytes((CASE / fn).read_bytes())
        paths[role] = folder / fn
    return paths

def run(name, paths, *roles, flags=None):
    out = RUNS / name
    if out.exists():
        shutil.rmtree(out)
    argv = ["diagnose", "--out", str(out)]
    for r in roles:
        argv += [f"--{r}", str(paths[r])]
    argv += (flags or []) + ["--no-model"]
    err = io.StringIO()
    with contextlib.redirect_stderr(err):
        code = main(argv)
    md = (out / "diagnosis.md").read_text() if (out / "diagnosis.md").exists() else ""
    js = (out / "diagnosis.json").read_text() if (out / "diagnosis.json").exists() else ""
    return code, err.getvalue(), md, js

def section(md, title):
    out, on = [], False
    for line in md.split("\n"):
        if line.startswith("## "):
            on = line == f"## {title}"
            continue
        if on:
            out.append(line)
    return "\n".join(out).strip()
