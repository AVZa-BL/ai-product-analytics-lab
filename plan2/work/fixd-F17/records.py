"""Append the F17 mutations and notes to work/Tnn/mutations.json and status/Tnn.result.json (python3 -I)."""
import json
P = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2"
W = P + "/work/fixd-F17"

def load(path):
    raw = open(path, encoding="utf-8").read()
    obj = json.loads(raw)
    for ea in (False, True):
        for nl in ("\n", ""):
            if json.dumps(obj, indent=1, ensure_ascii=ea) + nl == raw:
                return obj, (ea, nl)
    raise SystemExit("unknown style " + path)

def save(path, obj, style):
    ea, nl = style
    open(path, "w", encoding="utf-8").write(json.dumps(obj, indent=1, ensure_ascii=ea) + nl)

FIG = "tests/test_figures.py::"
BLANK = FIG + "test_a_character_is_blank_when_it_draws_as_nothing_or_as_a_blank"
t19 = [
 ("figures.py: `_decimals_of` counts the exponent of a quotient that Python prints with an exponent as decimals (`abs(exponent)` for `max(-exponent, 0)`)", FIG + "test_scan_reads_each_number_as_it_is_written[a-quotient-that-python-prints-with-an-exponent-has-no-decimals]"),
 ("figures.py: `_within_the_limit` writes a decimal reference of zeros only with no digit (`digits` for `digits or '0'`)", FIG + "test_a_character_reference_is_written_out_however_many_digits_it_has (the row of 5,000 zeros)"),
 ("figures.py: `_within_the_limit` writes U+FFFD for a decimal reference of 7 digits (`> 6` for `> 7`)", FIG + "test_a_character_reference_is_written_out_however_many_digits_it_has (the row of 5,000 nines and `&#1114109;`)"),
 ("figures.py: a number with an exponent and a size word (`1.5e3 million`) is read as a figure (the nan guard of the size is dropped)", FIG + "test_digits_that_are_no_number_are_kept_whole_and_match_nothing[1.5e3 million]"),
 ("figures.py: `_as_fraction` writes one decimal more than the percentage (`+ 3` for `+ 2`)", FIG + "test_a_sentence_figure_matches_an_entry_only_at_the_rounding_it_states[0.40 pp-a lift of 0.4 pp-None-None-False]"),
 ("figures.py: a cell with a hyphen-minus (`-5`) is no negative number (the sign is read only when it is U+2212)", FIG + "test_a_cell_is_read_as_one_number_or_kept_as_text[-5-expected4]"),
 ("figures.py: a cell of 80 digits is text (`<` for `<=` the longest number)", FIG + "test_a_cell_is_read_as_one_number_or_kept_as_text[" + "1" * 80 + "-expected17]"),
 ("figures.py: a letter between digits (`24X7`) is read as a number format (`A-Z` added to the class of `_NUMBERISH`)", FIG + "test_a_cell_is_read_as_one_number_or_kept_as_text[24X7-expected13]"),
]
for s in json.load(open(W + "/sweep2.json")):
    if s["recorded"]:
        t19.append((f"figures.py: the range of blank characters `{s['ranges'].replace(',', '', 1).replace(' -> ', '` is widened to `', 1)[:-1]}` takes in U+{s['edge'][2:]}", FIG + s["failed"][0]))
t18 = [
 ("verify_evidence.py: `_ids` counts the rest of the repeated ids when none is left out (`rest >= 0` for `rest > 0`)", "tests/test_verify_evidence.py::test_D1_counts_the_repeated_ids_it_left_out_only_when_it_did_leave_some_out[20-E1019]"),
 ("verify_evidence.py: `_ids` counts the rest of the repeated ids only when more than one is left out (`rest > 1` for `rest > 0`)", "tests/test_verify_evidence.py::test_D1_counts_the_repeated_ids_it_left_out_only_when_it_did_leave_some_out[21-E1019 and 1 more]"),
]
VC = "tests/test_verify_claims.py::"
t36 = [
 ("verify_claims.py: `_quoted` counts the rest of the words when none is left out (`rest >= 0` for `rest > 0`)", VC + "test_a_rule_counts_the_words_it_left_out_only_when_it_did_leave_some_out[as-many-words-as-are-listed-have-no-rest-counted]"),
 ("verify_claims.py: `_quoted` counts the rest of the words only when more than one is left out (`rest > 1` for `rest > 0`)", VC + "test_a_rule_counts_the_words_it_left_out_only_when_it_did_leave_some_out[the-word-after-the-listed-ones-is-counted-too]"),
 ("verify_claims.py: `_unmarked` joins the parts of a name written with underscores (`ca_used` is read as `caused`)", VC + "test_emphasis_on_an_ordinary_word_or_a_name_with_an_underscore_changes_nothing[The flag ca_used of variant_b was off.]"),
 ("verify_claims.py: a name with an underscore is not one word of the gap of `...` (`[^\\W_]+` for `\\w+`), so `largest a_b test rise` is no phrase", VC + "test_three_dots_stand_for_up_to_three_words_none_of_them_to_or_out[The largest a_b test rise in the history.-True]"),
]
MUT = {"T19": t19, "T18": t18, "T36": t36}
for task, rows in MUT.items():
    mpath = f"{P}/work/{task}/mutations.json"
    rpath = f"{P}/status/{task}.result.json"
    muts, ms = load(mpath)
    res, rs = load(rpath)
    assert muts == res["mutations"], task
    muts = muts + [{"change": c, "caught_by": b, "caught": True} for c, b in rows]
    res["mutations"] = muts
    save(mpath, muts, ms)
    save(rpath, res, rs)
    print(task, len(muts))

def edit(task, fn):
    rpath = f"{P}/status/{task}.result.json"
    res, rs = load(rpath)
    fn(res)
    save(rpath, res, rs)

def f19(r):
    r["collected_tests"] = 709
    r["unverified"] = [u.replace("the 101 mutations are hand-made", "the 155 mutations are hand-made") for u in r["unverified"]]
    assert any("155 mutations" in u for u in r["unverified"])
    r["cuts"].append("tests/test_figures.py: of the 36 rows that slice 1's plan added after the tests of this task were taken from it (commits e2646f1 and 3436a01), 35 are carried and one is not: next-to-U+FFF9, a format character next to the range that ends at U+FFF8. It is blank through its category whatever the ranges hold, so the change that widens the range to it changes nothing, and the row of a format character outside the ranges keeps the category rule (removing it is refused by that row). Of the 34 changes that widen a range by one code point, 27 are refused each by the row of the character they add and 7 change nothing (six unassigned code points and U+FFF9).")
    r["notes_for_later_tasks"].append("test_figures.py holds 512 rows: the 477 of the earlier state and the 35 that slice 1's plan added later; each kills a change of figures.py that the 477 let pass. T19 is the last task to quote figures.py and test_figures.py.")
def f18(r):
    r["collected_tests"] = 61
    r["notes_for_later_tasks"].append("test_verify_evidence.py holds 40 rows: the 2 rows that slice 1's plan added after the state these tests come from (the listing of the repeated ids at 20 and at 21) are carried; no later row of that file is left out.")
def f20(r):
    r["cuts"].append("slice 1's test_verify_claims.py after the state these tests come from: 6 rows added by its plan (five gate states of one sentence with a flag named `roll_out` that must not be read as emphasis, and one with a name of one-letter parts in a phrase gap) are carried as 2 rows, `ca_used` and `a_b`, which T36 quotes with the file; slice 1's 2 rows of `test_verify.py` on the listing helper are carried as 2 rows of the same file (the test of the rest of the words left out). Nothing of the file was left out for them.")
def f24(r):
    r["cuts"].append("slice 1's test_report.py after the state these tests come from: 8 rows and 5 changed assertions added by its plan are not carried. They read what slice 2's report has no code for: the Referee effect table and its counts, the image of a figure, and the cut of an entry around a figure; slice 2 cuts an entry at 300 characters, tested by test_the_text_of_a_cited_entry_is_cut_at_300_characters in test_report_sections.py.")
def f25(r):
    r["cuts"].append("slice 1's test_verify.py after the state these tests come from: 2 rows added by its plan (the words that mix alphabets, listed twenty at most) are not carried as rows of this file, because the rule is left out; the boundary of the helper that lists words (`_quoted`: nothing counted when none is left out, `and 1 more` for one) is carried as 2 rows of test_verify_claims.py (T36 quotes the file).")
def f36(r):
    r["notes_for_later_tasks"].append("test_verify_claims.py holds 220 rows: the 4 rows that slice 1's plan added later (a name with underscores whose parts joined are a listed word, a name in a gap of `...`, and the two boundary rows of the count of words left out) are in the quote of this task, the last of the file; the whole suite is 4,481 after them.")
for task, fn in (("T19", f19), ("T18", f18), ("T20", f20), ("T24", f24), ("T25", f25), ("T36", f36)):
    edit(task, fn)
print("records done")
