"""Apply each change to one sandbox file, run the figure tests to the first failure, restore the file."""
import json
import os
import re
import subprocess
import sys

SB = os.environ["SB"]
SRC = SB + "/src/analyst_iv_diagnose/"
VF, FG = SRC + "verify_figures.py", SRC + "figures.py"
TESTS = ["tests/test_verify_figures.py", "tests/test_figures.py", "tests/test_rules.py"]

MUTANTS = [
    # name, file, old, new
    ("fg-day-31", FG, "|3[01])\\.(?P<month>", "|3[0-2])\\.(?P<month>"),
    ("fg-month-12", FG, '|1[0-2])\\."', '|1[0-3])\\."'),
    ("fg-day-0", FG, '(?P<day>0?[1-9]|', '(?P<day>0?[0-9]|'),
    ("fg-month-0", FG, '(?P<month>0?[1-9]|', '(?P<month>0?[0-9]|'),
    ("fg-two-digit-year", FG, "(?P<year>[0-9]{4})(?!\\.?[0-9])", "(?P<year>[0-9]{2,4})(?!\\.?[0-9])"),
    ("fg-no-left-edge", FG, '(?<![\\w.])(?P<day>', '(?P<day>'),
    ("fg-no-right-edge", FG, '(?P<year>[0-9]{4})(?!\\.?[0-9])', '(?P<year>[0-9]{4})'),
    ("fg-day-month-swapped", FG, 'day = date(int(match["year"]), int(match["month"]), int(match["day"])).isoformat()',
     'day = date(int(match["year"]), int(match["day"]), int(match["month"])).isoformat()'),
    ("fg-missing-date-dropped", FG, "        except ValueError:\n            day = match.group()\n",
     "        except ValueError:\n            continue\n"),
    ("fg-text-order-lost", FG, "return tuple(stamp for _, stamp in sorted(found, key=lambda item: item[0]))",
     "return tuple(stamp for _, stamp in found)"),
    ("fg-dotted-not-read", FG, "    for match in _DOTTED.finditer(plain):", "    for match in []:"),
    ("vf-after-no-up-down", VF, "(below|above|(?:up|down)(?!\\s+(?:to|by)\\b))", "(below|above)"),
    ("vf-after-no-up", VF, "(?:up|down)(?!\\s+(?:to|by)\\b)", "(?:down)(?!\\s+(?:to|by)\\b)"),
    ("vf-after-no-down", VF, "(?:up|down)(?!\\s+(?:to|by)\\b)", "(?:up)(?!\\s+(?:to|by)\\b)"),
    ("vf-after-to-not-excluded", VF, "(?!\\s+(?:to|by)\\b))(?!\\w)", "(?!\\s+by\\b))(?!\\w)"),
    ("vf-after-by-not-excluded", VF, "(?!\\s+(?:to|by)\\b))(?!\\w)", "(?!\\s+to\\b))(?!\\w)"),
    ("vf-after-nothing-excluded", VF, "(?:up|down)(?!\\s+(?:to|by)\\b))(?!\\w)", "(?:up|down))(?!\\w)"),
    ("vf-after-word-edge", VF, "(?!\\s+(?:to|by)\\b))(?!\\w)", "(?!\\s+(?:to|by)\\b))"),
    ("vf-falls-lists-rises", VF, "if sign < 0)  # for the advice", "if sign > 0)  # for the advice"),
    ("vf-markup-any-mark", VF, "return _AROUND.get(after) if before[-1:] == after else None",
     "return _AROUND.get(after)"),
    ("vf-markup-code-span-not-read", VF, ', "`": "a code span"}', "}"),
    ("vf-markup-emphasis-not-read", VF, '{"*": "Markdown emphasis", ', "{"),
    ("vf-near-miss-no-markup-branch", VF, "                if markup is not None:\n", "                if False:\n"),
    ("vf-markup-always-told", VF, "                if markup is not None:\n", "                if True:\n"),
    ("vf-markup-not-passed", VF, "judge(figure, word, sources, level, _markup(plain, figure))", "judge(figure, word, sources, level, None)"),
]


def run(name, path, old, new):
    text = open(path).read()
    assert text.count(old) == 1, (name, text.count(old))
    open(path, "w").write(text.replace(old, new))
    try:
        out = subprocess.run(
            [os.environ.get("PY", SB + "/.venv/bin/python"), "-m", "pytest", "-x", "-q", "--no-header", "-rf", *TESTS],
            cwd=SB, capture_output=True, text=True,
            env={**os.environ, "PYTEST_ADDOPTS": "-p no:cacheprovider", "PYTHONPATH": SB + "/src", "PYTHONDONTWRITEBYTECODE": "1"},
        ).stdout
    finally:
        open(path, "w").write(text)
    failed = re.findall(r"^FAILED (.+?\])(?: - |$)", out, re.M)
    return failed[0] if failed else None, out.strip().splitlines()[-1]


only = sys.argv[1:]
results = []
for name, path, old, new in MUTANTS:
    if only and name not in only:
        continue
    caught_by, last = run(name, path, old, new)
    print(("CAUGHT   " if caught_by else "SURVIVED "), name, "<-", caught_by or last, flush=True)
    results.append({"name": name, "caught_by": caught_by, "last": last})
json.dump(results, open(os.environ["OUT"], "w"), indent=1)
