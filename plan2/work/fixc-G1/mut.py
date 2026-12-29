"""Hand-made changes of G1's fix of verify_binding.py, each run against the tests; the file is put back
after each. Not committed. usage: python mut.py FIRST LAST (indexes into MUTATIONS, half open)."""

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
PROJECT = P / "sandbox2" / "analyst-iv-diagnose"
B = "src/analyst_iv_diagnose/verify_binding.py"
EXT = [
    "tests/test_retention_words.py",
    "tests/test_rules.py",
    "tests/test_completeness.py",
    "tests/test_event_frames.py",
    "tests/test_verify_binding.py",
]

spec = importlib.util.spec_from_file_location("t36mut", P / "work" / "T36" / "mut.py")
t36 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t36)

M = []


def mut(change, edits, tests=EXT, file=B):
    M.append({"change": change, "file": file, "edits": edits, "tests": tests})


# the mutations of T36 that touch the code this fix changed, run again on the new text
AGAIN = {3, 5, 6, 7, 12, 13, 14, 23, 24, 25, 26}
for i in sorted(AGAIN):
    old = t36.M[i]
    M.append({**old, "tests": EXT})
M.append({
    "change": t36.M[15]["change"],
    "file": B,
    "edits": [("if sentence.age is None or not (contrast or sentence.metric in defined):", "if sentence.age is None:")],
    "tests": EXT,
})

mut("D19: a sentence that writes another age than it declares is met",
    [("    elif ages != [str(sentence.age)]:", "    elif False:")])
mut("D19: a sentence that writes no age is met",
    [("    elif not ages:\n        lines.append(", "    elif not ages:\n        pass\n    elif False:\n        lines.append(")])
mut("D19: the age a sentence must write is D1, whatever it declares",
    [("    elif ages != [str(sentence.age)]:", '    elif ages != ["1"]:')])
mut("D19: a sentence that cites a contrast entry is no retention sentence (only the metric makes it one)",
    [("    contrast = any(c.family == \"contrast\" for c in cited)", "    contrast = False")])
mut("D13 installs: the percent is not read against change_pct",
    [('    lines = _slot("the percent", percent, stats.get("change_pct"), -1 if found["fell"] else 1)',
      "    lines = []")])
mut("D13 installs: the days are not read against days_below_base or days_above_base",
    [('    lines += _slot(f"the days {side} the base week", found["days"], stats.get(f"days_{side}_base"))', "")])
mut("D13 installs: the length of the window is not read against window.length_days",
    [('    lines += _slot("the days of the window", found["length"], length)', "")])
mut("D13 installs: the first day is not read against first_day_below_base or first_day_above_base",
    [('    elif first.text != found["date"]:', "    elif False:")])
mut("D13 installs: the side that the statement says (below or above) is always below",
    [('    side = "below" if found["below"] else "above"', '    side = "below"')])
mut("D13 installs: a statement that rose is read with the sign of a fall",
    [('-1 if found["fell"] else 1)', "-1)")])
mut("D13 installs: a statement that fell is read with the sign of a rise",
    [('-1 if found["fell"] else 1)', "1)")])
mut("D13 installs: the entries of every segment are read, not those of the series",
    [('        if c.family == "installs" and c.keys["seg"] == seg and c.keys["win"] == win',
      '        if c.family == "installs" and c.keys["win"] == win')])
mut("D13 installs: a sentence that declares no segment reads the entries of no series",
    [('sentence.segment or "all", sentence.windows or "W1")', 'sentence.segment or "platform=iOS", sentence.windows or "W1")')])
mut("D13 installs: a statement outside the filter of an event sentence is not read",
    [("    lines: list[_Line] = []\n    for clause in squeezed(sentence.text).split(\";\"):",
      "    lines: list[_Line] = []\n    for clause in []:")])
mut("D13 installs: a sentence with an event is never read outside its frames (a product action)",
    [('    if sentence.kind in ("describes", "coincides") and _event_of(sentence, cited, events, written):',
      "    if _event_of(sentence, cited, events, written):")])
mut("D13 installs: the clause of the filter is not read slot by slot",
    [("    elif statement:\n        seg = reading.seg", "    elif False:\n        seg = reading.seg")])
mut("D13 installs: the length of the window is not among the entries that are read",
    [('            "installs",\n            "window",\n            "contrast",', '            "installs",\n            "contrast",')])
mut("D10: `shifted towards` is not `shifted toward`",
    [('_SHIFTED: Final = re.compile(r"\\bshifted towards?\\b", re.IGNORECASE)',
      '_SHIFTED: Final = re.compile(r"\\bshifted toward\\b", re.IGNORECASE)')])


def run(index):
    m = M[index]
    path = PROJECT / m["file"]
    original = path.read_text(encoding="utf-8")
    text = original
    for old, new in m["edits"]:
        assert text.count(old) == 1, (index, old[:70], text.count(old))
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")
    env = {**os.environ, "PYTEST_ADDOPTS": "-p no:cacheprovider", "RUFF_NO_CACHE": "true"}
    try:
        done = subprocess.run(
            [str(PROJECT / ".venv/bin/python"), "-m", "pytest", "-x", "-q", "--tb=no", *m["tests"]],
            cwd=PROJECT, env=env, capture_output=True, text=True, timeout=900,
        )
    finally:
        path.write_text(original, encoding="utf-8")
    failed = [ln[len("FAILED "):].split(" - ")[0] for ln in done.stdout.splitlines() if ln.startswith("FAILED ")]
    return {
        "change": m["change"],
        "caught_by": failed[0].replace("tests/", "", 1) if failed else "",
        "caught": bool(failed),
        "tail": done.stdout.strip().splitlines()[-1] if done.stdout.strip() else done.stderr[-200:],
    }


if __name__ == "__main__":
    first, last = int(sys.argv[1]), int(sys.argv[2])
    out = P / "work" / "fixc-G1" / "mut_results.json"
    results = json.loads(out.read_text()) if out.exists() else {}
    for i in range(first, min(last, len(M))):
        results[str(i)] = run(i)
        out.write_text(json.dumps(results, indent=1))
        print(i, results[str(i)]["caught"], results[str(i)]["caught_by"][:120], "|", results[str(i)]["tail"], flush=True)
    print("total", len(M))
