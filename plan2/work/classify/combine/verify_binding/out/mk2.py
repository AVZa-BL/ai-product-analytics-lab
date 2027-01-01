import json
import sys

J = sys.argv[1]
disp = json.load(open(f"{J}/out/dispositions_new.json"))
obj = {
    "name": "verify_binding",
    "file": "tests/test_pins_verify_binding.py",
    "lines": 572,
    "test_functions": 16,
    "dispositions": disp,
    "changes": [
        "Import-time side effect removed: g7 added four keys to test_verify_binding.VARIANTS; the combined file never touches VARIANTS. The four ledgers are built as the 'rich' ledger of test_verify_binding plus one Put (`extra`), which is the same content the VARIANTS entries gave (apply(ledger('rich'), put)); the extra Puts are `still(seg)` (own change exactly 0, for iOS and Android), the split at an age beyond the top segments, and the second share of Android.",
        "One helper `bound` replaces g7's use of test_verify_binding.lines and g8's own `bound`: same sentence fields and same widened closed lists (ev5, ev6, more segments) as `lines`, plus `variant` (a name of test_verify_binding.VARIANTS, read only), `extra` Puts and lenient cites (an id the ledger lacks is kept as written, as g8 needed). `ledger`, `put`, `split`, `rng` and the constants come from test_verify_binding; `binding`, `refused`, `sentence`, `filter_frame`, `FILTER`, `LAG`, `STATEMENT` from test_event_frames; `met`, `unmet`, `CONTRAST` from test_retention_words.",
        "Single copies of `cited` (g7 `cite`, g8 `cited`) and of the reversal-form cite list (g7 `without`, g8 inline comprehension); one IOS, D1, M, EVENT5, MOVE, all from test_verify_binding.",
        "Merged the identical test test_the_effects_of_the_reversal_form_are_those_of_the_split_of_its_reversal_entry (in both halves, same three mutants) into the reversal-form test as a fourth case, together with g7's three cases: one test with ids (another statistic of the movement, no reversal entry, no reversal entry and one effect, the effects of another split than the reversal entry's); the country_effects ledger recipe is installed by monkeypatch.",
        "Merged g7's test_an_event_is_named_in_any_case, test_a_problem_line_tells_the_model_what_it_declared_and_what_is_allowed and test_the_enumeration_sign_line_says_the_verb_the_sentence_wrote into one test (exactly one line starts with a phrase and a fragment is in it): 6 cases.",
        "Merged g7's test_an_enumeration_that_is_true_is_not_refused, test_the_two_shares_of_a_sentence_are_those_of_its_declared_segment, test_the_share_that_the_words_are_read_against_is_the_first_that_is_not_withheld, test_a_sentence_about_the_total_is_asked_for_no_range_of_a_segment and test_only_a_hypothesis_is_asked_for_the_entries_its_prediction_reads into one test (a line that starts with a phrase is given or not): 8 cases, in the style of CASES of test_verify_binding.",
        "Merged g8's four D13 'no refusal' tests (no window reads W1; installs clause of an event sentence) into one test with 4 cases, g8's three 'frame refused' tests (window W0 for the lag and the counts; the date of an f6 frame) into one test with 3 cases, and g8's two 'what the line says' tests (installs clause shapes; frame stands at / follows / no frame) into one test with 4 cases (`said` is a tuple of fragments).",
        "Kept as separate tests (different behaviour or different machinery): the apposition small words, the effects line ids, the zero rate term of the reversal form, both D19 tests, the contrast frame, the withheld first day, the apposition that no comma closes, the cap line, the brief paragraph quotation.",
        "Dropped no case: all 43 cases of both halves (after the identical reversal test was counted once) remain, and none is IDLE. The module docstring is new.",
        "No disposition changed: 53 'test' (all killed), 3 'evidence-only' (the three 30->31 excerpt widths of 1264:58, 1292:72, 1309:48).",
    ],
    "chk": "designated 53 not killed 0 idle 0",
    "issues_left": [],
    "notes": (
        "Evidence: ruff check and ruff format --check clean. The file passes on the original twice (43 passed each time, 35-55 s at load 8, most of it the first fixture('case') build shared with every test that uses it) and together with tests/test_verify_binding.py, pins file first (138 passed, 30 s), so no order dependence; it imports nothing from a test_gap_* or test_pins_* file and does not touch VARIANTS. chk_merged.py: every designated mutant KILLS, no IDLE; the failing test function of each mutant was cross-checked against the node ids given in dispositions. "
        "Unverified: chk_merged prints only the first three failing node ids, cut at 60 characters, so the per-mutant 'tests' lists are the old half node ids translated case for case to the new ids (translation checked by function name against the chk output), not a fresh per-case kill matrix. Cases that kill a mutant together with another case (the name and the id of an event in another case, none and a rate effect, the two D19 metrics, the two quotation cases) were kept because each pins its own branch or direction of the behaviour, although one of them alone would already kill the shared mutant. "
        "The widened `closed` of g7's `lines` now also applies to the three g8 tests that used case.closed; they still pass and kill their mutants. The chat was not renamed (this subagent does not own the chat). The scratch copy was removed."
    ),
}
json.dump(obj, open(f"{J}/out/combined.json", "w"), indent=1)
print(len(disp), sum(1 for d in disp if d["disposition"] == "test"))
