"""Hand-made changes of T36's code, each run against the tests; the file is put back after each.
Not committed. usage: python mut.py FIRST LAST  (indexes into MUTATIONS, half open)."""

import json
import os
import subprocess
import sys
from pathlib import Path

P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
PROJECT = P / "sandbox2" / "analyst-iv-diagnose"
SRC = "src/analyst_iv_diagnose/"
B, C, D = SRC + "verify_binding.py", SRC + "verify_claims.py", SRC + "draft.py"
H = "tests/rules_harness.py"
CORE = [
    "tests/test_retention_words.py",
    "tests/test_rules.py",
    "tests/test_each_form.py",
    "tests/test_retention_replay.py",
    "tests/test_completeness.py",
]
EXT = [*CORE, "tests/test_verify_claims.py", "tests/test_verify_binding.py", "tests/test_event_frames.py"]
REPLAY = ["tests/test_retention_replay.py"]
HARNESS = ["tests/test_harness.py", *CORE]

M = []


def mut(change, file, edits, tests=CORE):
    M.append({"change": change, "file": file, "edits": edits, "tests": tests})


mut("D10: one of the two effects is enough (both effects of a split no longer needed)", B,
    [("if not any(set(_MIX_RATE_EFFECTS) <= held for held in stats.values()):",
      "if not any(set(_MIX_RATE_EFFECTS) & held for held in stats.values()):")])
mut("D10: the dimension need not be named", B,
    [('if not re.search(rf"\\b{re.escape(dim)}s?\\b", text, re.IGNORECASE):', "if False:")])
mut("D10: `marginal` need not be written", B, [("if not _MARGINAL.search(text):", "if False:")])
mut("D10: `audience` no longer asks for the shares", B,
    [("if _AUDIENCE.search(text) or _SHIFTED.search(text):", "if _SHIFTED.search(text):")])
mut("D10: `mix shift` no longer asks for the shares", B,
    [("_AUDIENCE: Final = re.compile(r\"\\b(?:audience|mix shift)\\b\", re.IGNORECASE)",
      "_AUDIENCE: Final = re.compile(r\"\\baudience\\b\", re.IGNORECASE)")])
mut("D10: `shifted toward` no longer asks for the shares", B,
    [("if _AUDIENCE.search(text) or _SHIFTED.search(text):", "if _AUDIENCE.search(text):")])
mut("D10: `shifted toward` allowed for a share that stayed the same (<= made <)", B,
    [("and current.value <= base.value", "and current.value < base.value")])
mut("D10: `shifted toward` allowed for a falling share (the sign test removed)", B,
    [("and current.value <= base.value", "and current.value < base.value - 1000")])
mut("D10 reversal form: the rate terms of the segments are no longer exempt from seg", B,
    [("        exempt = found\n", "        exempt = set()\n")])
mut("D10 reversal form: the direction word is read against the opposite sign", B,
    [("(c.entry.value < 0 if verb == \"rose\" else c.entry.value > 0)",
      "(c.entry.value > 0 if verb == \"rose\" else c.entry.value < 0)")])
mut("D10 reversal form: stands whatever the reversal entry reads", B,
    [('if held and held[0].entry.text != "yes":', "if False:")])
mut("D10 reversal form: a segment's rate term need not be cited", B,
    [("if not_cited := [e.id for e in terms if e.id not in cited_terms]:", "if not_cited := []:")])
mut("D19: the definition entry need not be cited", B,
    [('if not any(c.family == "retention" and c.stat == "definition" for c in cited):', "if False:")])
mut("D19: two ages allowed", B, [("if len(ages) > 1:", "if len(ages) > 5:")])
mut("D19: the age may be written N-day", B,
    [("if found := _N_DAY.search(sentence.text):", "if False and (found := _N_DAY.search(sentence.text)):")])
mut("D19: the definition is asked of every sentence that declares an age, not only of a retention metric", B,
    [("if sentence.age is None or sentence.metric not in defined:", "if sentence.age is None:")], EXT)
mut("F5: the retention from the event is not read against rate_from", B,
    [('lines = _slot("the retention from the event", str(given["rate"]), entry("rate_from"))',
      "lines = []")])
mut("F5: the retention before it is not read against rate_before", B,
    [('lines += _slot("the retention before it", str(given["before"]), entry("rate_before"))', "pass")])
mut("F5: the days of a side are not read against days_each_side", B,
    [('lines += _slot("the days a side", str(given["n"]), entry("days_each_side"))', "pass")])
mut("F5: `day` and `days` are not told apart", B,
    [('lines += _day("the days before the event", str(given["n"]), str(given["day"]))', "pass")])
mut("F5: the date is not read against the event", B,
    [('lines += _date(reading, str(given["date"]))\n    if seg is not None', 'if seg is not None')])
mut("F5: the series is not read against the contrast", B,
    [('if seg is not None and given["series"] != _series(seg):', "if False:")])
mut("F5: the age is not read against the contrast entry", B,
    [('if c.family == "contrast" and c.keys["ev"] == event.id and c.keys["age"] == age',
      'if c.family == "contrast" and c.keys["ev"] == event.id'),
     ('reading.entry("contrast", ev=event.id, seg=seg, age=age, stat=stat)',
      'reading.entry("contrast", ev=event.id, seg=seg, stat=stat)')])
mut("installs clause: any of the three clauses stands whatever the ledger holds", B,
    [("elif written != (allowed := _installs_allowed(reading)):",
      "elif False and (allowed := _installs_allowed(reading)):")])
mut("installs clause: a statement of days that rose (first_day_above_base) is not a statement", B,
    [('if stats & {"first_day_below_base", "first_day_above_base"}:',
      'if stats & {"first_day_below_base"}:')])
mut("installs clause: a ledger with no installs entry allows the daily clause", B,
    [('return "daily" if stats else "none"', 'return "daily"')])
mut("installs clause: the installs of every segment count, not those of the frames' series", B,
    [('if c.family == "installs" and (reading.seg is None or c.keys["seg"] == reading.seg)',
      'if c.family == "installs"')])
mut("words: the mix and rate class is not read", C,
    [('mixed = refuse("mix_and_rate", "D10") if _effect_cited(entries) else []', "mixed = []")])
mut("words: the mix and rate class is read after the compounds are removed", C,
    [('    mixed = refuse("mix_and_rate", "D10") if _effect_cited(entries) else []\n', ""),
     ("    plain, found, smallest = _registered(plain, sentence, entries)\n",
      "    plain, found, smallest = _registered(plain, sentence, entries)\n"
      '    mixed = refuse("mix_and_rate", "D10") if _effect_cited(entries) else []\n')])
mut("words: the mix and rate class is read in every sentence, not only one that cites an effect", C,
    [('mixed = refuse("mix_and_rate", "D10") if _effect_cited(entries) else []',
      'mixed = refuse("mix_and_rate", "D10")')])
mut("words: the reversal form is not a registered phrase (`both` is a quantifier in it)", C,
    [("for pattern in (_REVERSAL, _DISTINGUISHABLE, _BINOMIAL):",
      "for pattern in (_DISTINGUISHABLE, _BINOMIAL):")], REPLAY)
mut("words: `binomial noise only` is not a registered phrase (`noise` is refused in it)", C,
    [("for pattern in (_REVERSAL, _DISTINGUISHABLE, _BINOMIAL):",
      "for pattern in (_REVERSAL, _DISTINGUISHABLE):")])
mut("words: `distinguishable from sampling noise` is not a registered phrase", C,
    [("for pattern in (_REVERSAL, _DISTINGUISHABLE, _BINOMIAL):",
      "for pattern in (_REVERSAL, _BINOMIAL):")])
mut("D19 `distinguishable`: `binomial noise only` need not stand in the sentence", C,
    [("if said and binomial is None:", "if False:")])
mut("D19 `distinguishable`: the interval entries need not be cited", C,
    [('if missing := sorted(s for s in _INTERVAL if ("retention", s) not in cited):',
      "if missing := []:")])
mut("D19 `distinguishable`: the looks entries need not be cited", C,
    [('if said and not {("looks", "k"), ("looks", "m")} <= cited:', "if False:")])
mut("D19 `distinguishable`: allowed beside a contrast", C,
    [('if said and any(family == "contrast" for family, _ in cited):', "if False:")])
mut("D19: `cohort quality` and `the release hit everyone` refused in every kind", C,
    [('    if sentence.kind != "hypothesis":\n        lines += refuse("hypothesis_only", "D19")',
      '    if True:\n        lines += refuse("hypothesis_only", "D19")')])
mut("D19: `cohort quality` and `the release hit everyone` allowed in every kind", C,
    [('    if sentence.kind != "hypothesis":\n        lines += refuse("hypothesis_only", "D19")',
      "    pass")])
mut("D8: `K of M looks exceeded` still needs a range entry", C,
    [('if kind == "looks" and counted:', "if False:")])
mut("D8: `K of M looks exceeded` stands with the looks m alone", C,
    [('>= {"k", "m"}', '>= {"m"}')], [*CORE, "tests/test_verify_claims.py"])
mut("harness: a ledger recipe keeps the gates of the base fixture", H,
    [("gates = compute_gates(ledger, header=base.header, events=base.events, has_brief=True)",
      "gates = base.gates")], HARNESS)
mut("harness: the gate entries of the ledger are not written again after a recipe", H,
    [("ledger = recipes.apply(ledger, recipes.LedgerRecipe(put=say), windows=base.windows)",
      "pass")], HARNESS)
mut("prompt: the reversal form is not taught as written", D,
    [("although the rate rose in both <noun>", "although the rate rose in both <nouns>")],
    ["tests/test_retention_words.py"])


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
    out = P / "work" / "T36" / "mut_results.json"
    results = json.loads(out.read_text()) if out.exists() else {}
    for i in range(first, min(last, len(M))):
        results[str(i)] = run(i)
        out.write_text(json.dumps(results, indent=1))
        print(i, results[str(i)]["caught"], results[str(i)]["caught_by"][:110], "|", results[str(i)]["tail"], flush=True)
    print("total", len(M))
