import json
import sys

O = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/classify/merge/out/g7-binding-a"
ROWS = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/classify/merge/g7-binding-a/rows.json"
chk = sys.argv[1]

P = "tests/test_pins_verify_binding.py::"
F = "test_pins_verify_binding.py"
rows = json.load(open(ROWS))
appo = P + "test_an_apposition_may_use_the_small_words_that_join_the_events_own"
case = P + "test_an_event_is_named_in_any_case"
prob = P + "test_a_problem_line_tells_the_model_what_it_declared_and_what_is_allowed"
enum = P + "test_an_enumeration_that_is_true_is_not_refused"
verb = P + "test_the_enumeration_sign_line_says_the_verb_the_sentence_wrote"
rev = P + "test_the_reversal_form_needs_the_change_the_reversal_entry_and_both_effects"
eff = P + "test_the_effects_of_the_reversal_form_are_those_of_the_split_of_its_reversal_entry"
line = P + "test_the_effects_line_names_the_entries_the_sentence_cites"
shares = P + "test_the_two_shares_of_a_sentence_are_those_of_its_declared_segment"

T = {
    "112:38": ([appo + "[the]"], "The closed list of small words that may join an apposition: without `the` a correct apposition ('the new tutorial') is falsely refused by D13; the refusal of a correct sentence is observable."),
    "112:79": ([appo + "[on]"], "Same list: without `on` the apposition 'a tutorial on SDK update' is falsely refused; same parametrized test as `the`."),
    "128:28": ([P + "test_a_sentence_that_quotes_a_rate_effect_cites_the_mix_effect_too", line + "[one]"], "Result: D10 cites both effects of one split; without mix_effect_pp in the set a sentence that cites only a rate effect is not refused."),
    "254:21": ([prob + "[a field that is none]"], "The problem line sent to the model writes an unset field in the contract's vocabulary `none` (not Python None); pinned by the short fragment 'declares none'."),
    "257:45": ([case + "[the name]", case + "[the id]"], "Result: the D5 fence on an event named in another case ('us thanksgiving', 'EV6') is lost when the default ignore_case is False; name and id are looked up by separate calls."),
    "383:28": ([prob + "[the one entry a section cites]"], "The line tells the model which entry it may cite (the value, not the key); pinned by the fragment 'other than its L', not by the whole sentence."),
    "480:31": ([enum + "[only the own change of a segment is read]"], "Result: an enumeration reads only the own_change_pct entries; a contribution entry of the declared segment must not count as one more segment that fell."),
    "480:51": ([enum + "[only the own change of a segment is read]"], "Result: the same filter with And->Or; same case."),
    "505:16": ([enum + "[no split at an age is read]"], "Key `age` that the ledger's locations carry: an age-bearing split under the headline's metric with an (other) group must not be read by the enumeration (reachable end to end, per the verifier)."),
    "527:58": ([enum + "[a segment at zero has not fallen]"], "Result: a segment at exactly 0 has not fallen, so the true enumeration 'the only platform that fell' is not refused."),
    "527:85": ([enum + "[a segment at zero has not risen]"], "Result: the zero boundary of the rose side; a flat segment has not risen."),
    "529:21:cond:ifexp-False": ([verb + "[fell]"], "The enumeration sign line names the verb the sentence wrote (the direction sent to the model); routing pinned by the fragment 'not the only one that fell'."),
    "529:21:cond:ifexp-True": ([verb + "[rose]"], "Same routing for `rose`; same test."),
    "584:43": ([P + "test_the_share_that_the_words_are_read_against_is_the_first_that_is_not_withheld"], "Withheld-share fence: the words are read against the first share that is not withheld; reachable with two dimension columns whose dim=value strings coincide (the verifier refuted the equivalence)."),
    "633:39": ([P + "test_a_sentence_about_the_total_is_asked_for_no_range_of_a_segment"], "Reference value `all` (the total): a sentence that declares the total is asked for no segment range (D11)."),
    "652:55": ([P + "test_only_a_hypothesis_is_asked_for_the_entries_its_prediction_reads"], "Kind gate: D5 asks for the entries that `predicts` reads only of a hypothesis; another kind with predicts is D15's to refuse."),
    "710:62": ([line + "[none]", line + "[one]"], "Format: the D10 both-effects line ends with the ids of the effects cited, or `none`; the ids are content sent back to the model."),
    "735:11": ([shares], "Result: the two shares of D10 are those of the declared segment; the shares of another segment must not satisfy the rule."),
    "736:8": ([shares], "Result: the same filter with And->Or; same test."),
    "769:34:cond:ifexp-False": ([eff], "Result: the effects of the reversal form are those of the split of its reversal entry; the effects of another split beside it are refused."),
    "769:34:cond:ifexp-True": ([rev + "[no reversal entry]", rev + "[no reversal entry and one effect]"], "Result: with no reversal entry the form is refused (the mutant crashes with IndexError instead)."),
    "769:63": ([rev + "[no reversal entry and one effect]"], "Result: with no reversal entry and one effect the form is refused (the mutant reads effects[1] and crashes)."),
    "771:38": ([rev + "[another statistic of the movement]"], "Result: only the movement's change_pp is the overall change of D10; another movement statistic does not satisfy the cite."),
    "771:7": ([rev + "[no overall change]", rev + "[another statistic of the movement]"], "Result: the overall change is a required cite of the reversal form (D10)."),
    "772:8": ([rev + "[no overall change]", rev + "[another statistic of the movement]"], "Result: the reversal form without the overall change is refused with a D10 reversal-form line."),
    "773:7": ([rev + "[no reversal entry]"], "Result: the reversal entry must be cited (D10); a sentence that cites all else passes every check without it."),
    "774:8": ([rev + "[no reversal entry]"], "Result: the reversal form without its entry is refused with a D10 reversal-form line."),
    "775:65": ([eff], "Result: the effects counted are those of the split of the reversal entry, not of any split."),
}

out = []
for r in rows:
    tail = r["id"].split("verify_binding.py:")[1]
    key = next(k for k in sorted(T, key=len, reverse=True) if tail == k or tail.startswith(k + ":"))
    tests, reason = T[key]
    out.append({"id": r["id"], "disposition": "test", "file": F, "tests": tests, "reason": reason})

assert len({d["id"] for d in out}) == len(rows) == 28
notes = (
    "All 28 rows are disposition test; none is evidence-only (no record_flag row, and no minor row is a "
    "pure wording change: the minor rows pin a closed word list, a reference value or key, a gate or "
    "fence, or a short routing fragment of a line sent to the model). The 13 test functions (24 cases) of "
    "test_pins_verify_binding.py merge the 16 first test functions of five test_gap_* files; the three "
    "first tests with the same assertion shape (a true enumeration is not refused: 505, 480, 527) are one "
    "parametrized test, the t7u reversal tests are dropped because the t8_3 reversal cases kill their "
    "mutants (772:8, 774:8) on the same `D10 reversal form` phrase. Assertions that matched whole "
    "sentences (D5 text names an event, enumeration sign, family not allowed) are short fragments. "
    "Unverified: 584:43 needs two dimension columns whose dim=value strings coincide, a contrived CSV "
    "that the test builds by putting a second share entry into the ledger, not through the reader; the "
    "file adds keys to test_verify_binding.VARIANTS at import (as the first tests did), which only "
    "ledger() reads. Whole file runs in about 55 s."
)
res = {"group": "g7-binding-a", "files": [F], "dispositions": out, "chk": chk, "notes": notes}
json.dump(res, open(O + "/merged.json", "w"), indent=1)
print(json.dumps(res)[:200])
