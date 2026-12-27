import shutil, subprocess, sys, os
from pathlib import Path
HERE = Path(__file__).resolve().parent
TREE = HERE / "tree"
PY = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/baseline2/venv/bin/python"
SRC = "src/analyst_iv_diagnose/"
MUTANTS = [
    ("the request is for another stage", SRC + "premise.py", 'stage="mapping"', 'stage="draft"'),
    ("the data-handling paragraph is left out of the system prompt", SRC + "premise.py", "        DATA_HANDLING,\n", ""),
    ("the minimum counts 7 characters (<= instead of <)", SRC + "premise.py", "if len(quote) < MIN_QUOTE_CHARS:", "if len(quote) <= MIN_QUOTE_CHARS:"),
    ("MIN_QUOTE_CHARS is 7", SRC + "quotes.py", "MIN_QUOTE_CHARS = 8", "MIN_QUOTE_CHARS = 7"),
    ("max_repairs is one more than given", SRC + "premise.py", "        max_repairs=max_repairs,\n        on_attempt=on_attempt,", "        max_repairs=max_repairs + 1,\n        on_attempt=on_attempt,"),
    ("the callback is not passed on", SRC + "premise.py", "        max_repairs=max_repairs,\n        on_attempt=on_attempt,", "        max_repairs=max_repairs,"),
    ("a quote is not stripped", SRC + "premise.py", "quoted[name].strip()", "quoted[name]"),
    ("a quote that is not found is sent back (check finds a problem)", SRC + "premise.py", "check=lambda quotes: (),", "check=lambda quotes: [p for p in [__import__('analyst_iv_diagnose.problems', fromlist=['Problem']).Problem(code='SCHEMA', where='x', message='y')] if not quotes.cause],"),
    ("the metric is not fenced", SRC + "premise.py", "{fence('metric', metric)}", "{metric}"),
    ("the closing instruction is left out", SRC + "premise.py", '        "Return only the JSON object."\n    )\n    return Request(', '        ""\n    )\n    return Request('),
    ("a snippet may begin inside a word", SRC + "quotes.py", 'r"(?<!\\w)(?<![0-9][.,])"', 'r"(?<![0-9][.,])"'),
    ("a snippet may end inside a word", SRC + "quotes.py", '+ r"(?!\\w)(?![.,][0-9])"', '+ r"(?![.,][0-9])"'),
    ("emphasis marks are a difference", SRC + "quotes.py", 'return " ".join(_EMPHASIS.sub("", plain).casefold().split())', 'return " ".join(plain.casefold().split())'),
]
only = [int(a) for a in sys.argv[1:]]
for i, (name, path, old, new) in enumerate(MUTANTS):
    if only and i not in only: continue
    d = HERE / "mut" / f"m{i}"
    if d.exists(): shutil.rmtree(d)
    shutil.copytree(TREE, d, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    f = d / path
    text = f.read_text()
    if text.count(old) != 1:
        print(i, name, "-> NOT APPLICABLE (pattern count", text.count(old), ")"); continue
    f.write_text(text.replace(old, new))
    r = subprocess.run([PY, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "tests/test_premise.py", "tests/test_quotes.py"],
                       cwd=d, env={**os.environ, "PYTHONPATH": "src"}, capture_output=True, text=True)
    last = [l for l in r.stdout.strip().split("\n") if l][-1]
    first_fail = next((l for l in r.stdout.split("\n") if l.startswith("FAILED") or l.startswith("ERROR")), "")
    print(i, name, "-> exit", r.returncode, "|", last, "|", first_fail[:150])
    shutil.rmtree(d)
