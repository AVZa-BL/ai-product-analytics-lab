"""Run the `changes` filter step of the patched ci.yml against simulated events in a scratch git repo."""
import os, subprocess, sys, tempfile, yaml
from pathlib import Path

ci = yaml.safe_load(Path(sys.argv[1]).read_text())
step = next(s for s in ci["jobs"]["changes"]["steps"] if s.get("id") == "filter")
script = step["run"]
work = Path(tempfile.mkdtemp(prefix="sim-", dir=sys.argv[2]))
def git(*a):
    return subprocess.run(["git", "-C", str(work), *a], check=True, capture_output=True, text=True,
                          env={**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                               "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}).stdout.strip()
git("init", "-q", "-b", "main")
(work / "README.md").write_text("x\n")
git("add", "."); git("commit", "-q", "-m", "base")
base = git("rev-parse", "HEAD")
events = {
    "push to main": ("push", []),
    "pr: .github/workflows/ci.yml": ("pull_request", [".github/workflows/ci.yml"]),
    "pr: analyst-iv-diagnose/src/a.py": ("pull_request", ["analyst-iv-diagnose/src/a.py"]),
    "pr: analyst-iv/src/a.py": ("pull_request", ["analyst-iv/src/a.py"]),
    "pr: referee/src/a.py": ("pull_request", ["referee/src/a.py"]),
    "pr: analyst-iv-diagnosex/a.py": ("pull_request", ["analyst-iv-diagnosex/a.py"]),
    "pr: analyst-ivory/a.py": ("pull_request", ["analyst-ivory/a.py"]),
    "pr: analytics-lab/a.py": ("pull_request", ["analytics-lab/a.py"]),
    "pr: tracewright/a.py": ("pull_request", ["tracewright/a.py"]),
    "pr: README.md": ("pull_request", ["README.md"]),
}
for name, (event, files) in events.items():
    git("checkout", "-q", "-B", "head", base)
    for f in files:
        p = work / f; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(name + "\n")
    if files:
        git("add", "."); git("commit", "-q", "-m", name)
    head = git("rev-parse", "HEAD")
    out = work.parent / "gh_output.txt"; out.write_text("")
    env = {**os.environ, "EVENT_NAME": event, "BASE_SHA": base, "HEAD_SHA": head, "GITHUB_OUTPUT": str(out)}
    r = subprocess.run(["bash", "-e", "-c", script], cwd=work, env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    flags = dict(l.split("=") for l in out.read_text().split())
    print(f"{name:40s} diagnose={flags['analyst_iv_diagnose']:5s} others={[k for k,v in flags.items() if v=='true' and k!='analyst_iv_diagnose']}")
