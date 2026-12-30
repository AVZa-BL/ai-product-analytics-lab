"""Check the two commands of T38's section that can be run without a key: the function `run` of Step 3 (with `--replay`
in place of a model) and the script of Step 4. argv[1]: the section file; argv[2]: optional mutation name."""
import json, os, re, subprocess, sys, tempfile
from pathlib import Path

P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
S = P / "sandbox2/analyst-iv-diagnose"
W = P / "work/fixd-F20"
section = Path(sys.argv[1]).read_text(encoding="utf-8")
mutation = sys.argv[2] if len(sys.argv) > 2 else ""

func = re.search(r"^(run\(\) \{.*?^\})$", section, re.S | re.M).group(1)
step4 = re.search(r"python - [^\n]*<<'EOF'\n(.*?)\nEOF\n", section, re.S).group(1)

def mutate(text: str, old: str, new: str) -> str:
    assert text.count(old) == 1, old
    return text.replace(old, new)

if mutation == "no-refusal":
    func = re.sub(r'^  test ! -e .*\n', "", func, flags=re.M)
    assert "test ! -e" not in func
elif mutation == "refuse-new-name":
    func = mutate(func, 'test ! -e', 'test -e')
elif mutation == "text-raw":
    step4 = mutate(step4, "{text!r}", "{text}")
elif mutation == "line-raw":
    step4 = mutate(step4, "{line!r}", "{line}")
elif mutation:
    raise SystemExit(f"unknown mutation {mutation}")

fails = []
def check(ok: bool, what: str) -> None:
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        fails.append(what)

# ---- Part A: run() -----------------------------------------------------------------------------------------
live = Path(tempfile.mkdtemp(prefix="live.", dir=W))
env = dict(os.environ, PATH=f"{S}/.venv/bin:{os.environ['PATH']}", live=str(live))
subprocess.run(["python", "tests/case/make_files.py", str(live / "case")], cwd=S, env=env, check=True, capture_output=True)
(live / "short.json").write_text(json.dumps({"mapping": {"quotes": []}, "draft": []}))
script = f'live="{live}"\n{func}\n' + 'run "$1" "$live/case/brief.md" --replay "$live/short.json"\necho "returned $?"\n'
def run(name: str) -> subprocess.CompletedProcess:
    return subprocess.run(["bash", "-c", script, "bash", name], cwd=S, env=env, capture_output=True, text=True)
first = run("case")
check("case exit 4" in (live / "runs.txt").read_text(), "a run that fails leaves its line in runs.txt (exit 4)")
check((live / "case.stderr.txt").read_text().count("error:") == 1, "its messages are in case.stderr.txt")
(live / "case.stderr.txt").write_text("marker of the first run\n")
again = run("case")
check((live / "case.stderr.txt").read_text() == "marker of the first run\n", "a reused name leaves the earlier record alone")
check((live / "runs.txt").read_text().count("\n") == 1, "a reused name adds no line to runs.txt")
check("returned 2" in again.stdout and "case was used" in again.stderr, "a reused name returns 2 and says why")
other = run("case-2")
check(other.returncode == 0 and "returned" in other.stdout and (live / "case-2.stderr.txt").exists(), "a new name runs")
check((live / "runs.txt").read_text().count("\n") == 2 and (live / "case.stderr.txt").read_text() == "marker of the first run\n",
      "the rerun adds its own line and the first record is still there")

# ---- Part B: the Step 4 script -------------------------------------------------------------------------------
folder = W / "esc/out"
report = json.loads((folder / "diagnosis.json").read_text())
edited = W / "esc2/out"
edited.mkdir(parents=True, exist_ok=True)
for log in report["attempts"]:
    if log["stage"] == "draft":
        for attempt in log["attempts"]:   # a message of the checks that quotes the sentence, as the frame messages do
            attempt["problems"] = [line + " `\x1b[31mred\x1b[0m`" if "] S3:" in line else line for line in attempt["problems"]]
(edited / "diagnosis.json").write_text(json.dumps(report))
printed = subprocess.run([sys.executable, "-I", "-", str(folder), str(edited), str(folder.parent / "nothing")],
                         input=step4, capture_output=True, text=True)
check(printed.returncode == 0, "the script runs on a report whose dropped sentence holds an escape sequence")
bad = sorted({c for c in printed.stdout if c != "\n" and not c.isprintable()})
check(not bad, f"nothing printed acts on a terminal (not printable: {[hex(ord(c)) for c in bad]})")
check("no diagnosis.json" in printed.stdout and "dropped 1" in printed.stdout, "the usual lines are still printed")
print("\n".join("  | " + l for l in printed.stdout.splitlines()[:6]))
subprocess.run(["rm", "-rf", str(live), str(W / "esc2")])
print("RESULT", "green" if not fails else f"red ({len(fails)})")
sys.exit(1 if fails else 0)
