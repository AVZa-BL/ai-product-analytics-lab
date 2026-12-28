"""Hand-made changes of the G3 fix, each run in a private copy of the project (3 at a time)."""
import json
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
SB = P / "sandbox2/analyst-iv-diagnose"
WORK = P / "work/fixb-G3"
S = "src/analyst_iv_diagnose/"
TESTS = ["tests/test_reasons_step5.py", "tests/test_verify_reasons.py", "tests/test_rules.py", "tests/test_each_form.py"]
KIND = "if event.kind not in CAUSE_TABLE[kind].product_checks.get(check, ()):"
MUT = [
 (S + "verify_reasons.py", KIND, "if check not in CAUSE_TABLE[kind].product_checks:",
  "a product check is read against the checks of the cause table and not against the event kinds that each offers"),
 (S + "verify_reasons.py", KIND, "if False:",
  "the product check is not read against the cause table at all"),
 (S + "verify_reasons.py", '        "metric": sentence.metric or "none",\n', "",
  "expect.metric is not compared with the sentence's metric"),
 (S + "verify_reasons.py", '        "segment": sentence.segment or "none",\n', "",
  "expect.segment is not compared with the sentence's segment"),
 (S + "verify_reasons.py", '        "relation": relation,\n', "",
  "expect.relation is not read"),
 (S + "verify_reasons.py", 'read, relation = ("share_percent", "duration_weeks"), "none"', 'read, relation = ("share_percent", "duration_weeks"), "inside_range"',
  "a check that holds a share out is expected to bring the metric back inside its range"),
 (S + "verify_reasons.py", 'read, relation = ("within_days",), "inside_range"', 'read, relation = ("within_days",), "none"',
  "a rollback or a pause expects no relation"),
 (S + "verify_reasons.py", '_FIGURES: Final = ("within_days", "share_percent", "duration_weeks")', '_FIGURES: Final = ("share_percent", "duration_weeks")',
  "the days of a check that reads none are not required to be none"),
 (S + "verify_reasons.py", '_FIGURES: Final = ("within_days", "share_percent", "duration_weeks")', '_FIGURES: Final = ("within_days", "duration_weeks")',
  "the share of a check that reads none is not required to be none"),
 (S + "verify_reasons.py", '_FIGURES: Final = ("within_days", "share_percent", "duration_weeks")', '_FIGURES: Final = ("within_days", "share_percent")',
  "the weeks of a check that reads none are not required to be none"),
 (S + "verify_reasons.py", "of {re.escape(scope)} for (\\d+) weeks", "of .+? for (\\d+) weeks",
  "the scope slot is any text, as it was"),
 (S + "verify_reasons.py", "of {re.escape(scope)} for (\\d+) weeks", "of new \\w+ players for (\\d+) weeks",
  "the scope slot is any one word between `new` and `players`"),
 (S + "verify_reasons.py", 'found = re.match(rf"{shape}(?=;|\\Z)", text)', 'found = re.match(rf"{shape}", text)',
  "a typed test may go on after its last slot with no `;`"),
 (S + "verify_reasons.py", 'return [*lines, *_statements(clauses, gate, "typed test")]', "return lines",
  "the clauses after the first `;` of a typed test are not read"),
 (S + "verify_reasons.py", "        framed = clause.startswith((*frames, f\"{segment} installs \"))\n        stated = clause == \"the log may be incomplete\" or \"could not be checked\" in clause\n        if not (framed or stated):",
  "        framed = clause.startswith((*frames, f\"{segment} installs \"))\n        stated = clause == \"the log may be incomplete\" or \"could not be checked\" in clause\n        if not stated:",
  "a clause that opens with a frame is not accepted (the installs statement and the counts)"),
 (S + "verify_reasons.py", 'return [*lines, *_statements(rest, gate, "free text")]', "return lines",
  "the clauses after the first of a free-text action are not read"),
 (S + "verify_reasons.py", "subject, _, rest = sentence.text.strip().partition(_FRAME)", "subject, _, rest = sentence.text.partition(_FRAME)",
  "the white space around a reasons sentence is read as part of it"),
 (S + "draft.py", "experiment; <scope> is `new <value> players`, with the value of the sentence's segment, \"\n    \"or `new players` for all) or", "experiment) or",
  "the prompt does not say what the scope of a typed test is"),
 (S + "draft.py", "the relation inside_range for a rollback or a pause and none for any other \"\n    \"check, and none in every figure it does not write", "none in every figure it does not write",
  "the prompt does not say which relation an expect holds"),
]


def prepare(n):
    dest = WORK / f"copy{n}"
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir()
    for part in ("src", "tests"):
        shutil.copytree(SB / part, dest / part, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(SB / "pyproject.toml", dest / "pyproject.toml")
    return dest


def run(slot, number):
    rel, old, new, change = MUT[number]
    dest = WORKERS[slot]
    orig = (SB / rel).read_text()
    if orig.count(old) != 1:
        return {"n": number + 1, "change": change, "caught_by": f"OLD STRING FOUND {orig.count(old)} TIMES", "caught": False}
    (dest / rel).write_text(orig.replace(old, new))
    env = {"PATH": "/usr/bin:/bin", "PYTHONPATH": f"{dest}/src:{dest}", "PYTEST_ADDOPTS": "-p no:cacheprovider"}
    out = subprocess.run([str(SB / ".venv/bin/python"), "-m", "pytest", *TESTS, "-x", "-q", "--tb=no", "-p", "no:randomly"],
                         cwd=dest, env=env, capture_output=True, text=True, timeout=1500).stdout
    (dest / rel).write_text(orig)
    failed = [line for line in out.splitlines() if line.startswith(("FAILED", "ERROR"))]
    by = failed[0].split(" - ")[0].replace("FAILED ", "") if failed else ""
    print(number + 1, "CAUGHT" if failed else "MISSED", by, "|", change, flush=True)
    return {"n": number + 1, "change": change, "caught_by": by, "caught": bool(failed)}


if __name__ == "__main__":
    only = [int(x) - 1 for x in sys.argv[1:]]
    todo = only or list(range(len(MUT)))
    WORKERS = [prepare(i) for i in range(3)]
    env = {"PATH": "/usr/bin:/bin", "PYTHONPATH": f"{WORKERS[0]}/src:{WORKERS[0]}", "PYTEST_ADDOPTS": "-p no:cacheprovider"}
    base = subprocess.run([str(SB / ".venv/bin/python"), "-m", "pytest", *TESTS, "-q", "--tb=line", "-p", "no:randomly"], cwd=WORKERS[0], env=env, capture_output=True, text=True)
    print("baseline:", base.stdout.strip().splitlines()[-1], flush=True)
    if base.returncode != 0:
        sys.exit("the unmutated copy fails: " + base.stdout[-3000:])
    def chain(slot):
        return [run(slot, n) for n in todo[slot::3]]
    with ThreadPoolExecutor(3) as pool:
        parts = list(pool.map(chain, range(3)))
    results = sorted((r for part in parts for r in part), key=lambda r: r["n"])
    suffix = "_" + "_".join(map(str, (n + 1 for n in only))) if only else ""
    (WORK / f"mutations_run{suffix}.json").write_text(json.dumps(results, indent=1) + "\n")
