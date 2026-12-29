#!/usr/bin/env python3
"""Compare the tree that extract_plan.py wrote with (a) what replay_plan.parse says the blocks write and
(b) the project folder of the built tree. usage: compare_extract.py PLAN.md FRESH_DIR BASE_ARCHIVE_DIR SANDBOX_PROJECT"""
import hashlib, os, subprocess, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
P2 = Path(os.environ["PLAN_P2"])
sys.path.insert(0, str(P2 / "tools"))
os.environ.setdefault("PLAN_PROJECT", "analyst-iv-diagnose")
import replay_plan as rp

plan, fresh, base, sandbox = (Path(a) for a in sys.argv[1:5])
blocks = [b for b in rp.parse(plan.read_text(encoding="utf-8")) if b.task is not None]
expected = {}                      # path -> bytes for file blocks, latest wins
patches = copies = files = 0
# independent application: a scratch copy of the base, blocks applied in the replay tool's way
work = Path(tempfile.mkdtemp(prefix="cmp-"))
subprocess.run(["cp", "-a", f"{base}/.", str(work)], check=True)
for b in blocks:
    if b.kind == "file":
        p = work / b.path
        p.parent.mkdir(parents=True, exist_ok=True)
        data = b"" if b.end_line - b.line == 1 else (b.body + "\n").encode()
        p.write_bytes(data)
        files += 1
    elif b.kind == "patch":
        r = subprocess.run(["git", "apply", "--whitespace=nowarn", "-"], input=(b.body + "\n").encode(), cwd=work, capture_output=True)
        assert r.returncode == 0, r.stderr
        patches += 1
    elif b.kind == "copy":
        copies += 1
print(f"replay parser: {files} file blocks, {patches} patches, {copies} copies")

def tree(root):
    out = {}
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root)
        if ".git" in rel.parts or ".venv" in rel.parts or "__pycache__" in rel.parts or p.is_dir():
            continue
        out[str(rel)] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out

a, b = tree(fresh), tree(work)
diff = [k for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]
print(f"extract_plan tree vs replay-parser tree: {len(a)} vs {len(b)} files, {len(diff)} differences {diff[:5]}")

# the plan's file blocks (latest wins) against the built project
latest = {}
for bl in blocks:
    if bl.kind == "file":
        latest[bl.path] = b"" if bl.end_line - bl.line == 1 else (bl.body + "\n").encode()
proj = "analyst-iv-diagnose/"
mism, missing = [], []
for path, data in latest.items():
    if not path.startswith(proj):
        continue
    sp = sandbox / path[len(proj):]
    if not sp.is_file():
        missing.append(path)
    elif sp.read_bytes() != data:
        mism.append(path)
    fp = fresh / path
    if not fp.is_file() or fp.read_bytes() != data:
        mism.append("EXTRACTED!=BLOCK " + path)
print(f"project files in blocks: {sum(1 for p in latest if p.startswith(proj))}; not in the built tree: {missing}; differing from the built tree: {mism}")
# built tree files that no block writes (they must come from the base)
built = {str(p.relative_to(sandbox)) for p in sandbox.rglob("*") if p.is_file()
         and not ({".venv", ".pytest_cache", ".ruff_cache", "__pycache__", ".git"} & set(p.relative_to(sandbox).parts))}
extra = sorted(k for k in built if (proj + k) not in latest)
base_has = [k for k in extra if (fresh / proj / k).is_file()]
print(f"built-tree files that no block writes: {len(extra)}; of those present in the fresh base copy: {len(base_has)}; neither: {[k for k in extra if k not in base_has][:10]}")
differ_base = [k for k in base_has if (fresh / proj / k).read_bytes() != (sandbox / k).read_bytes()]
print(f"of those, differing from the built tree: {differ_base[:10]}")
