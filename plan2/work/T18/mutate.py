"""Hand-made changes to T18's code: apply each, run the task's tests, restore, record."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
S = P / "sandbox2" / "analyst-iv-diagnose"
SRC = "src/analyst_iv_diagnose/verify_evidence.py"
HARNESS = "tests/rules_harness.py"
RECIPES = "tests/recipes.py"
FAST = ["tests/test_verify_evidence.py"]
SLOW = ["tests/test_harness.py", "tests/test_rules.py"]

# (file, old, new, change, test files in the order tried)
M = [
    (SRC, "    if not sentence.cites:\n", "    if sentence.cites is None:\n", "D1 does not refuse a sentence that cites nothing", FAST + SLOW),
    (SRC, "count > 1]", "count > 2]", "a cite written twice is not said to repeat", FAST + SLOW),
    (SRC, "times = Counter(sentence.cites)", "times = Counter(sentence.distinct_cites)", "repeats are dropped before they are counted, so none is refused", FAST + SLOW),
    (SRC, "len(times) > MAX_CITES", "len(times) >= MAX_CITES", "sixteen cites are one too many", FAST + SLOW),
    (SRC, "len(times) > MAX_CITES", "len(times) > MAX_CITES + 1", "seventeen cites are allowed", FAST + SLOW),
    (SRC, "len(times) > MAX_CITES", "len(sentence.cites) > MAX_CITES", "the cap counts cites as written, repeats included", FAST + SLOW),
    (SRC, "        return [\n            *found,\n            f\"too many cites", "        found += [\n            f\"too many cites", "a list that is too long is also searched for unknown and unwritten ids", FAST + SLOW),
    (SRC, "if not is_entry_id(cite):", "if False:", "a malformed id is no longer said to be malformed", FAST + SLOW),
    (SRC, "elif entry is None:", "elif entry is not None and False:", "a cite that is not in the ledger is not refused", FAST + SLOW),
    (SRC, "elif entry.withheld:", "elif False:", "a cite of a withheld entry is allowed", FAST + SLOW),
    (SRC, 'cite withheld: {cite} is withheld: a failed', 'withheld: {cite} is withheld: a failed', "the withheld message loses its phrase", FAST + SLOW),
    (SRC, "if written not in times", "if True", "an id written in the text is refused even when it is cited", FAST + SLOW),
    (SRC, "for written in _written(sentence.text, ledger)", "for written in []", "an id written in the text and not cited is not refused", FAST + SLOW),
    (SRC, 'unicodedata.normalize("NFKC", text)', "text", "full-width and mathematical spellings of an id are not read", FAST + SLOW),
    (SRC, '"\\u0435": "e"', '"\\u0435": "x"', "the Cyrillic look-alike of E is not read as E", FAST + SLOW),
    (SRC, "len(sentence.text) <= cap", "len(sentence.text) < cap", "a text of exactly the cap is over it", FAST + SLOW),
    (SRC, "        cap = TEXT_CHARS\n", "        cap = TEXT_CHARS_F4\n", "a describing sentence may hold 500 characters", FAST + SLOW),
    (SRC, "    elif sentence.kind == \"coincides\":", "    elif False:", "a coincides sentence has the cap of any other", FAST + SLOW),
    (SRC, "        cap = TEXT_CHARS_F4\n    else", "        cap = TEXT_CHARS_ACTION\n    else", "a coincides sentence may hold 650 characters", FAST + SLOW),
    (SRC, "sentence.action in _PRODUCT_ACTIONS", 'sentence.action == "product_action"', "a typed run_check has the cap of an ordinary sentence", FAST + SLOW),
    (SRC, "        cap = TEXT_CHARS_ACTION\n", "        cap = TEXT_CHARS_F4\n", "a product action may hold 500 characters", FAST + SLOW),
    (SRC, '_BODY = ("what_moved", "range", "where", "coincides")', '_BODY = ("what_moved", "range", "coincides")', "a conclusion may not restate what a where sentence cites", FAST + SLOW),
    (SRC, '_BODY = ("what_moved", "range", "where", "coincides")', '_BODY = ("premise", "what_moved", "range", "where", "coincides")', "a conclusion may restate what the premise cites", FAST + SLOW),
    (SRC, '_BODY = ("what_moved", "range", "where", "coincides")', '_BODY = ("what_moved", "range", "where", "coincides", "reasons")', "a conclusion may restate what a reason cites", FAST + SLOW),
    (SRC, 'if sentence.section != "conclusions":\n        return []', 'if True:\n        return []', "the conclusions rule is off", FAST + SLOW),
    (SRC, "if cite in ledger and cite not in stated", "if cite not in stated", "a cite that is not in the ledger is also said to be unstated", FAST + SLOW),
    (SRC, "if s.section in _BODY for c in s.cites", "for c in s.cites", "every sentence, whatever its section, states what a conclusion may cite", FAST + SLOW),
    (SRC, "*_cap(sentence),\n            *_conclusions(sentence, stated, ledger),", "*_conclusions(sentence, stated, ledger),\n            *_cap(sentence),", "the conclusions problem comes before the cap problem", FAST + SLOW),
    (SRC, "*_cites(sentence, ledger),\n            *_cap(sentence),", "*_cap(sentence),\n            *_cites(sentence, ledger),", "the cap problem comes before the cites problems", FAST + SLOW),
    (SRC, 'Problem(code="D1", where=sentence.id', 'Problem(code="V1", where=sentence.id', "the problem code is V1", FAST + SLOW),
    (SRC, 'where=sentence.id, message=message', 'where="S1", message=message', "every problem is placed at S1", FAST + SLOW),
    (SRC, "    return first_lines(found)\n", "    return found\n", "a sentence's cite problems are not cut at twenty lines", FAST + SLOW),
    (SRC, "\", \".join(ids[:MAX_PROBLEM_LINES])", "\", \".join(ids)", "the repeated ids of a sentence are all listed", FAST + SLOW),
    (HARNESS, "line.startswith(row[\"why\"])", "row[\"why\"] in line", "a Fail row is met by its phrase anywhere in the line", SLOW),
    (HARNESS, 'said = [f"{problem.code} {problem.message}" for problem in problems]', 'said = [f"{problem.message}" for problem in problems]', "a Fail row is judged by the message alone, not the code", SLOW),
    (HARNESS, '    if row["ok"]:\n        return', '    if row["ok"]:\n        return None\n        return', "a Pass row with problems is accepted", SLOW),
    (HARNESS, "return tuple(p for p in problems if p.where == report.sentences[-1].id)", "return tuple(problems)", "the problems of the context sentences count against the row", SLOW),
    (HARNESS, "p.where == report.sentences[-1].id", "p.where == report.sentences[0].id", "the first sentence of the draft is taken for the row's own", SLOW),
    (HARNESS, "if importlib.util.find_spec(module) is not None:", "if importlib.util.find_spec(module) is None:", "check discovery runs the modules that do not exist", SLOW),
    (HARNESS, "closed = dataclasses.replace(fx.closed, actions=ACTIONS)", "closed = fx.closed", "an action that the gates do not allow is a schema error", SLOW),
    (HARNESS, "closed = dataclasses.replace(fx.closed, actions=ACTIONS)", "closed = dataclasses.replace(fx.closed, actions=ACTIONS, segments=(*fx.closed.segments, 'platform=Windows'))", "a segment outside the closed sets of the run is typed", SLOW),
    (HARNESS, "        if not dropped:\n", "        if True:\n", "a dropped earlier sentence is typed", SLOW),
    (HARNESS, 'if row["others"]:', "if False:", "the other sentence is left out of the draft", SLOW),
    (HARNESS, "[*context, own]", "[own, *context]", "the row's own sentence comes first in the draft", SLOW),
    (HARNESS, "if len(found) != 1:", "if len(found) == 0:", "two entries at one location are not refused", SLOW),
    (HARNESS, 'size="fell 8% week over week"', 'size="fell 9% week over week"', "the size quote of the case is read against the wrong figure (9% for 8%)", SLOW),
    (HARNESS, "base = fixture(recipe.base)", 'base = fixture("case")', "a ledger recipe starts from the case, whatever its base", SLOW),
    (HARNESS, "for number, row in enumerate(json.loads(path.read_text()), start=1):", "for number, row in enumerate(json.loads(path.read_text())[1:], start=2):", "the first row of every file is not run", SLOW),
    (HARNESS, 'DATA: Final = Path(__file__).parent / "data" / "rules"', 'DATA: Final = Path(__file__).parent / "data" / "rule"', "the rows are looked for in a folder that does not exist", SLOW),
    (RECIPES, "rows[at] = replace(rows[at], text=put.text, value=put.value, unit=put.unit)\n            continue", "rows.append(replace(rows[at], text=put.text, value=put.value, unit=put.unit))\n            continue", "a put adds an entry beside the one it should replace", SLOW),
    (RECIPES, "replace(entry, id=f\"E{number}\") for number, entry in enumerate(rows, start=1)", "entry for entry in rows", "the ids are not numbered again after a remove", SLOW),
    (RECIPES, "if len(kept) == len(rows):", "if False:", "a remove that matches nothing is allowed", SLOW),
    (RECIPES, "(self.seg is None or found.keys.get(\"seg\") == self.seg)", "True", "a remove ignores its segment", SLOW),
    (RECIPES, "(self.families is None or found.kind in self.families)", "True", "a remove ignores its families", SLOW),
    (RECIPES, "554, 554, 554, 554, 554, 553, 553", "554, 554, 554, 554, 554, 553, 554", "the tier's second value changes by 1 on one day, so its change is not -3.10", SLOW),
    (RECIPES, 'data_through: 2026-11-29 14:00', 'data_through: 2026-11-30 00:00', "the partial window is complete after all", SLOW),
    (HARNESS, 'row["expect"] or dict(_NO_EXPECT)', "dict(_NO_EXPECT)", "the expect of a row is left out of its typed sentence", SLOW),
    (RECIPES, '(self.stats is None or found.keys.get("stat") in self.stats)', "True", "a remove ignores its statistics", SLOW),
    (RECIPES, "if family_of(location) is None:", "if False:", "a remove reads the location of a sender's own entry", SLOW),
    (RECIPES, "replace(rows[at], text=put.text, value=put.value, unit=put.unit)", "replace(rows[at], text=put.text, value=None, unit=put.unit)", "a put that replaces an entry drops its number", SLOW),
    (RECIPES, 'trust="computed"', 'trust="parsed"', "an entry that a recipe adds is trusted as a sender's", SLOW),
    (SRC, 'unicodedata.normalize("NFKC", text)', 'unicodedata.normalize("NFC", text)', "the text is normalised to NFC, not NFKC, before an id is looked for", FAST + SLOW),
    (SRC, "if char.isdecimal() else", "if False else", "a digit of another script is not read as a digit", FAST + SLOW),
    (SRC, 'unicodedata.normalize("NFKC", text).casefold()', 'unicodedata.normalize("NFKC", text)', "the case of the text is not folded before an id is looked for", FAST + SLOW),
    (SRC, "if cite in ledger and cite not in stated", "if cite in ledger and stated and cite not in stated", "a conclusion is not asked to cite what the body cites when no body sentence cites anything", FAST + SLOW),
]


def run(tests):
    env = {**os.environ, "PYTEST_ADDOPTS": "-p no:cacheprovider", "PYTHONDONTWRITEBYTECODE": "1"}
    out = subprocess.run([str(S / ".venv/bin/python"), "-m", "pytest", *tests, "-q", "-x", "--no-header"], cwd=S, env=env, capture_output=True, text=True)
    failed = re.findall(r"^(?:FAILED|ERROR) (\S+)", out.stdout, re.M)
    return out.returncode, (failed[0] if failed else out.stdout[-300:])


def main(selection):
    results = []
    for number, (name, old, new, change, order) in enumerate(M, start=1):
        if selection and number not in selection:
            continue
        path = S / name
        original = path.read_text()
        if original.count(old) != 1:
            results.append({"change": f"{change} [NOT APPLIED: {original.count(old)} matches]", "caught_by": "not applied", "caught": False})
            print(number, "NOT APPLIED", change, flush=True)
            continue
        path.write_text(original.replace(old, new))
        try:
            caught_by = None
            for tests in ([t] for t in order):
                code, first = run(tests)
                if code != 0:
                    caught_by = first
                    break
        finally:
            path.write_text(original)
        results.append({"change": change, "caught_by": caught_by or "no test failed", "caught": caught_by is not None})
        print(number, "CAUGHT" if caught_by else "SURVIVED", change, "|", caught_by, flush=True)
    out = P / "work" / "T18" / ("mutations.run.json" if not selection else "mutations.partial.json")
    out.write_text(json.dumps(results, indent=1) + "\n")


if __name__ == "__main__":
    main({int(a) for a in sys.argv[1:]})
