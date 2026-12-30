"""mutate.py FILE OLD NEW TESTS...  : copy the sandbox to W/mut, replace OLD (exactly once unless
COUNT env) by NEW in FILE (relative to the project), run the given tests (new tests, and, when
ORIG=path:relative is given, the original test file as well), print the failed ids."""
import os, pathlib, shutil, subprocess, sys
P = pathlib.Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
S = P / "sandbox2/analyst-iv-diagnose"
W = P / "work/fixd-F17"
M = W / "mut"
def fresh():
    if M.exists():
        shutil.rmtree(M)
    M.mkdir(parents=True)
    for name in ("src", "tests", "pyproject.toml"):
        a = S / name
        if a.is_dir():
            shutil.copytree(a, M / name, ignore=shutil.ignore_patterns("__pycache__"))
        else:
            shutil.copy(a, M / name)
def run(tests, extra=()):
    env = dict(os.environ, PYTHONPATH=f"{M}/src:{M}", PYTHONDONTWRITEBYTECODE="1", PYTEST_ADDOPTS="-p no:cacheprovider")
    r = subprocess.run([str(S / ".venv/bin/python"), "-m", "pytest", "-q", *(["-x"] if os.environ.get("X") else []), *tests, *extra], cwd=M, env=env, capture_output=True, text=True)
    out = r.stdout.splitlines()
    failed = [l for l in out if l.startswith(("FAILED", "ERROR"))]
    summary = [l for l in out if " passed" in l or " failed" in l or "error" in l]
    return (summary[-1] if summary else (out[-1] if out else r.stderr[-300:])), failed
def main():
    rel, old, new, *tests = sys.argv[1:]
    fresh()
    f = M / rel
    t = f.read_text(encoding="utf-8")
    n = int(os.environ.get("COUNT", "1"))
    assert t.count(old) == n, (t.count(old), old)
    f.write_text(t.replace(old, new), encoding="utf-8")
    last, failed = run(tests)
    print("NEW tests:", last)
    for l in failed[:12]:
        print("  ", l[:230])
    if os.environ.get("ORIG"):
        orig, relt = os.environ["ORIG"].split(":")
        shutil.copy(orig, M / relt)
        last, failed = run([relt])
        print("OLD tests:", last)
        for l in failed[:6]:
            print("  ", l[:230])
if __name__ == "__main__":
    main()
