"""Hand-made changes to the fix of G3, one at a time, in a scratch copy: apply, run the tests that
cover report.py and tables.py, record the first failing test, restore. Scratch only."""
import json, re, subprocess, sys
from pathlib import Path

P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
W = P / "work" / "fixcut-G3"
MUT = W / "mut" / "analyst-iv-diagnose"
PY = P / "sandbox2" / "analyst-iv-diagnose" / ".venv" / "bin" / "python"
REPORT = "src/analyst_iv_diagnose/report.py"
TABLES = "src/analyst_iv_diagnose/tables.py"
TESTS = ["tests/test_report.py", "tests/test_report_sections.py", "tests/test_tables.py"]

MUTATIONS = [
    ("tables.py: `@` is not escaped (it left the class of marks)",
     [(TABLES, 'r"[\\\\`*~\\[\\]<>|&@$]|', 'r"[\\\\`*~\\[\\]<>|&$]|')]),
    ("tables.py: `$` is not escaped (it left the class of marks)",
     [(TABLES, '|&@$]|(?<![^', '|&@]|(?<![^')]),
    ("tables.py: the colon of `://` is not escaped",
     [(TABLES, '|:(?=//)|(?<=www)\\.")', '|(?<=www)\\.")')]),
    ("tables.py: the dot of `www.` is not escaped",
     [(TABLES, '|:(?=//)|(?<=www)\\.")', '|:(?=//)")')]),
    ("tables.py: every colon is escaped, not only that of `://`",
     [(TABLES, '|:(?=//)|', '|:|')]),
    ("tables.py: every dot is escaped, not only that of `www.`",
     [(TABLES, '|(?<=www)\\.")', '|\\.")')]),
    ("report.py: a part file is written with `Path.write_text` again, which follows a link",
     [(REPORT, '''    part.unlink(missing_ok=True)
    descriptor = os.open(part, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o666)
    with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
        handle.write(text)
''', '''    part.write_text(text, encoding="utf-8")
''')]),
    ("report.py: the name of a part file is not cleared before the file is created",
     [(REPORT, '''    part.unlink(missing_ok=True)
    descriptor =''', '''    descriptor =''')]),
    ("report.py: a part file is created without `O_EXCL`, so a link planted after the removal is followed",
     [(REPORT, 'os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o666', 'os.O_WRONLY | os.O_CREAT, 0o666')]),
    ("report.py: the stale name is resolved before it is removed, so the file that a link points to is deleted",
     [(REPORT, '''    part.unlink(missing_ok=True)
    descriptor =''', '''    part.resolve().unlink(missing_ok=True)
    descriptor =''')]),
]


def run():
    env = {"PATH": "/usr/bin:/bin", "PYTHONPATH": str(MUT / "src"),
           "PYTHONDONTWRITEBYTECODE": "1", "PYTEST_ADDOPTS": "-p no:cacheprovider"}
    out = subprocess.run([str(PY), "-m", "pytest", *TESTS, "-q", "-x", "--tb=no"],
                         cwd=MUT, env=env, capture_output=True, text=True).stdout
    return out, re.findall(r"^(?:FAILED|ERROR) (\S+)", out, re.M)


def main(only=None):
    results = []
    for number, (what, edits) in enumerate(MUTATIONS, 1):
        if only and number not in only:
            continue
        originals = {}
        try:
            for path, old, new in edits:
                current = (MUT / path).read_text()
                originals.setdefault(path, current)
                if current.count(old) != 1:
                    raise SystemExit(f"mutation {number}: {old!r} found {current.count(old)} times in {path}")
                (MUT / path).write_text(current.replace(old, new))
            out, failed = run()
        finally:
            for path, text in originals.items():
                (MUT / path).write_text(text)
        print(number, "CAUGHT" if failed else "NOT CAUGHT", failed[:1], "|", what, flush=True)
        results.append({"n": number, "change": what, "caught_by": failed[0] if failed else "", "caught": bool(failed)})
    (W / "mut_results.json").write_text(json.dumps(results, indent=1) + "\n")
    return results


if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]] or None)
