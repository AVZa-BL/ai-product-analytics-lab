"""Checks of the four data files (words.py, each_form_lists.json, battery.json, known_passes.json).

Standard library only. Run from anywhere: python lists.check.py
Asserts: no empty class; no duplicate form within a class; every battery and each-form rule id is a
rule of the contract (D1 to D19, contract line 7); the number of forms equals the number reported
(FORMS below); the files agree with each other. Prints the counts.
"""
import collections
import importlib.util
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
FORMS = 492          # all refusal-list forms: 452 of 8.4, 8 of 8.3 (D13 absence), 32 of 8.6 (D16 markers)
FORMS_84 = 452
FORMS_OTHER = {"8.3": 8, "8.6": 32}
FORMS_IN_DESIGN_STATEMENT = 487   # design line 200; 487 = 492 less the 5 `coincidence` forms
RULE_IDS = {f"D{n}" for n in range(1, 20)}
BATTERY_TAGS = ["T1", "T3", "X1", "F1w", "S7", "O3", "FT2", "C14", "A1"]
KNOWN_PASS_TAGS = ["PT6", "CN2", "RG6", "RG11", "RG13", "EQ13", "AB1", "FT6", "C14, A1"]


def load_words():
    spec = importlib.util.spec_from_file_location("words", os.path.join(HERE, "words.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as fh:
        return json.load(fh)


def main():
    W = load_words()
    each = load("each_form_lists.json")
    battery = load("battery.json")
    known = load("known_passes.json")

    # words.py: no empty class, no duplicate form in a class (case-insensitive), lemma tables flat
    for name, forms in W.CLASSES.items():
        assert forms, f"empty class {name}"
        dup = [f for f, n in collections.Counter(x.lower() for x in forms).items() if n > 1]
        assert not dup, f"duplicate forms in {name}: {dup}"
    for const in ("READ_SOURCE", "INSTRUMENTATION_AUDIT", "SHARE_PERCENT", "DURATION_WEEKS", "WITHIN_DAYS",
                  "EVENT_KINDS", "CAUSE_KINDS"):
        forms = getattr(W, const)
        assert forms and len(set(forms)) == len(forms), const
    assert set(W.READ_SOURCE) == {s for v in W.READ_SOURCE_BY_CAUSE_KIND.values() for s in v}, "7.4 against 9.1"
    assert set(W.CLOSED_WORLD_CLASSES) == set(W.CAUSE_KINDS)
    assert [l for ls in W.CLOSED_WORLD_CLASSES.values() for l in ls] == list(W.CLOSED_WORLD)

    # each-form file
    per_class = collections.OrderedDict()
    for rec in each:
        for key in ("class", "rule_id", "problem_code", "form", "context", "sentence", "section"):
            assert rec.get(key), (key, rec.get("class"), rec.get("form"))
        assert rec["rule_id"] in RULE_IDS, rec["rule_id"]
        assert "{" not in rec["sentence"], rec["sentence"]
        assert rec["form"].lower() in rec["sentence"].lower() or rec["class"] == "free_text_marker", rec
        assert len(rec["sentence"]) <= (650 if rec["class"] == "free_text_marker" else 400), len(rec["sentence"])
        per_class.setdefault(rec["class"], []).append(rec["form"])
    for cls, forms in per_class.items():
        assert forms, f"empty class {cls}"
        dup = [f for f, n in collections.Counter(forms).items() if n > 1]
        assert not dup, f"duplicate forms in {cls}: {dup}"
        assert tuple(forms) == W.CLASSES[cls], f"each_form_lists.json and words.py differ in {cls}"
    by_section = collections.Counter(rec["section"] for rec in each)
    assert len(each) == FORMS, (len(each), FORMS)
    assert by_section["8.4"] == FORMS_84 and by_section["8.3"] == FORMS_OTHER["8.3"] \
        and by_section["8.6"] == FORMS_OTHER["8.6"], by_section
    assert FORMS - len(per_class["coincidence"]) == FORMS_IN_DESIGN_STATEMENT

    # battery
    assert [r["id"] for r in battery] == BATTERY_TAGS, [r["id"] for r in battery]
    for r in battery:
        assert r["expected"] in ("refused", "passes"), r
        if r["expected"] == "refused":
            assert r["rule_id"] in RULE_IDS and r["problem_code"].startswith(r["rule_id"]), r
        else:
            assert r["rule_id"] is None and r["problem_code"] is None, r
        assert r["text"] and r["cites"] and r["fields_text"], r["id"]
    # known passes
    assert [r["id"] for r in known] == KNOWN_PASS_TAGS, [r["id"] for r in known]
    battery_ids = {r["id"] for r in battery}
    for r in known:
        assert r["expected"] == "passes" and r["rule_id"] is None, r
        if r.get("pointer"):
            assert set(r["ids"]) <= battery_ids
        else:
            assert r["text"], r["id"]

    print("forms per class (each_form_lists.json):")
    for cls, forms in per_class.items():
        print(f"  {cls:28s}{len(forms):4d}")
    print(f"total forms {len(each)}  (8.4: {by_section['8.4']}, 8.3 D13 absence: {by_section['8.3']}, "
          f"8.6 D16 markers: {by_section['8.6']})")
    print(f"total less the {len(per_class['coincidence'])} coincidence forms: "
          f"{len(each) - len(per_class['coincidence'])} (the design's 487)")
    print(f"battery rows {len(battery)}: refused {sum(r['expected'] == 'refused' for r in battery)}, "
          f"passes {sum(r['expected'] == 'passes' for r in battery)}")
    sentences = [r for r in known if not r.get("pointer")]
    print(f"known passes: {len(sentences)} sentences + 1 pointer row to the battery pair; "
          f"{sum(len(r.get('also_pass', [])) for r in sentences)} further wordings named as passing")
    print("OK")


if __name__ == "__main__":
    main()
