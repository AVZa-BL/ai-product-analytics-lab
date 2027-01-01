import json, re, sys
J = sys.argv[1]
nodes = [l.rstrip("\n") for l in open(f"{J}/out/nodes.txt")]
P = "tests/test_pins_verify_binding.py::"
full = {n: n for n in nodes}
def node(fn, pid=None):
    cand = [n for n in nodes if n.startswith(P + fn + ("[" if pid is not None else ""))]
    if pid is not None:
        cand = [n for n in cand if n[len(P + fn) + 1 : -1].startswith(pid)]
    assert len(cand) == 1, (fn, pid, cand)
    return cand[0]
PL = "test_a_problem_line_tells_the_model_what_it_declared_and_what_is_allowed"
GV = "test_a_line_is_given_only_where_its_rule_reads"
RV = "test_the_reversal_form_needs_the_change_the_reversal_entry_and_both_effects_of_its_split"
FR = "test_a_frame_is_refused_where_the_entry_of_a_slot_is_not_the_one_it_reads"
IN = "test_an_installs_statement_is_read_in_the_window_and_the_series_that_holds_it"
SAY = "test_a_refusal_of_a_frame_says_what_the_model_can_write_and_what_stands_where_it_fails"
AP = "test_an_apposition_may_use_the_small_words_that_join_the_events_own"
old = {
 f"{AP}[the]": (AP, "the"), f"{AP}[on]": (AP, "on"),
 "test_an_event_is_named_in_any_case[the name]": (PL, "an event named by its name"),
 "test_an_event_is_named_in_any_case[the id]": (PL, "an event named by its id"),
 "test_a_problem_line_tells_the_model_what_it_declared_and_what_is_allowed[a field that is none]": (PL, "a declared field that is none"),
 "test_a_problem_line_tells_the_model_what_it_declared_and_what_is_allowed[the one entry a section cites]": (PL, "the one entry a section cites"),
 "test_an_enumeration_that_is_true_is_not_refused[no split at an age is read]": (GV, "a true enumeration: no split"),
 "test_an_enumeration_that_is_true_is_not_refused[only the own change of a segment is read]": (GV, "a true enumeration: only the own"),
 "test_an_enumeration_that_is_true_is_not_refused[a segment at zero has not fallen]": (GV, "a true enumeration: a segment at zero has not fallen"),
 "test_an_enumeration_that_is_true_is_not_refused[a segment at zero has not risen]": (GV, "a true enumeration: a segment at zero has not risen"),
 "test_the_enumeration_sign_line_says_the_verb_the_sentence_wrote[rose]": (PL, "the verb of an enumeration that rose"),
 "test_the_enumeration_sign_line_says_the_verb_the_sentence_wrote[fell]": (PL, "the verb of an enumeration that fell"),
 "test_the_share_that_the_words_are_read_against_is_the_first_that_is_not_withheld": (GV, "the words are read against"),
 "test_a_sentence_about_the_total_is_asked_for_no_range_of_a_segment": (GV, "a sentence about the total"),
 "test_only_a_hypothesis_is_asked_for_the_entries_its_prediction_reads": (GV, "only a hypothesis"),
 "test_the_effects_line_names_the_entries_the_sentence_cites[none]": ("test_the_effects_line_names_the_entries_the_sentence_cites", "none"),
 "test_the_effects_line_names_the_entries_the_sentence_cites[a rate effect]": ("test_the_effects_line_names_the_entries_the_sentence_cites", "a rate effect"),
 "test_the_two_shares_of_a_sentence_are_those_of_its_declared_segment": (GV, "the two shares are those"),
 "test_the_reversal_form_needs_the_change_the_reversal_entry_and_both_effects[another statistic of the movement]": (RV, "another statistic"),
 "test_the_reversal_form_needs_the_change_the_reversal_entry_and_both_effects[no reversal entry]": (RV, "no reversal entry]"),
 "test_the_reversal_form_needs_the_change_the_reversal_entry_and_both_effects[no reversal entry and one effect]": (RV, "no reversal entry and one effect"),
 "test_the_effects_of_the_reversal_form_are_those_of_the_split_of_its_reversal_entry": (RV, "the effects of another split"),
 "test_a_rate_term_of_zero_is_no_contradiction_of_the_word_rose_of_the_reversal_form": ("test_a_rate_term_of_zero_is_no_contradiction_of_the_word_rose_of_the_reversal_form", None),
 "test_a_retention_sentence_cites_the_definition_entry_and_no_other_of_the_retention": ("test_a_retention_sentence_cites_the_definition_entry_and_no_other_of_the_retention", None),
 "test_a_retention_metric_is_one_the_ledger_defines_by_a_definition_entry[a-metric-with-a-definition-entry]": ("test_a_retention_metric_is_one_the_ledger_defines_by_a_definition_entry", "a-metric-with-a-definition-entry"),
 "test_a_retention_metric_is_one_the_ledger_defines_by_a_definition_entry[a-metric-with-none]": ("test_a_retention_metric_is_one_the_ledger_defines_by_a_definition_entry", "a-metric-with-none"),
 "test_a_frame_reads_the_entries_of_the_window_that_its_sentence_declares[the lag of a relation]": (FR, "the lag of a relation"),
 "test_a_frame_reads_the_entries_of_the_window_that_its_sentence_declares[the counts of the candidates]": (FR, "the counts of the candidates"),
 "test_the_date_of_an_f6_frame_is_the_date_of_the_event": (FR, "the date of an f6 frame"),
 "test_an_unrecognised_installs_clause_is_told_the_three_shapes_that_can_be_written": (SAY, "an unrecognised installs clause"),
 "test_a_sentence_that_declares_no_window_reads_its_installs_statement_in_w1[the-filter-of-an-event-sentence]": (IN, "filter-with-no-window"),
 "test_a_sentence_that_declares_no_window_reads_its_installs_statement_in_w1[a-statement-of-no-event]": (IN, "statement-of-no-event-with-no-window"),
 "test_the_installs_clause_of_an_event_sentence_is_read_in_the_series_of_its_frames[describes]": (IN, "installs-clause-of-a-describes-sentence"),
 "test_the_installs_clause_of_an_event_sentence_is_read_in_the_series_of_its_frames[coincides]": (IN, "installs-clause-of-a-coincides-sentence"),
 "test_the_contrast_frame_reads_the_contrast_of_the_event_for_a_sentence_of_no_segment": ("test_the_contrast_frame_reads_the_contrast_of_the_event_for_a_sentence_of_no_segment", None),
 "test_an_installs_statement_whose_first_day_the_ledger_withholds_is_refused": ("test_an_installs_statement_whose_first_day_the_ledger_withholds_is_refused", None),
 "test_an_apposition_that_no_comma_closes_is_read_to_the_last_of_its_words": ("test_an_apposition_that_no_comma_closes_is_read_to_the_last_of_its_words", None),
 "test_the_refusal_of_a_frame_says_what_stands_where_the_frame_fails[a word that is no frame]": (SAY, "a word that is no frame"),
 "test_the_refusal_of_a_frame_says_what_stands_where_the_frame_fails[nothing after the name]": (SAY, "nothing after the name"),
 "test_the_refusal_of_a_frame_says_what_stands_where_the_frame_fails[a join that ends the sentence]": (SAY, "a join that ends the sentence"),
 "test_the_line_that_counts_the_rest_says_how_many_and_has_the_code_of_the_first_left_out": ("test_the_line_that_counts_the_rest_says_how_many_and_has_the_code_of_the_first_left_out", None),
 "test_only_a_cited_brief_paragraph_lends_its_words_to_a_quotation[a-quotation-of-a-cited-event-is-checked-like-any-text]": ("test_only_a_cited_brief_paragraph_lends_its_words_to_a_quotation", "a-quotation-of-a-cited-event"),
 "test_only_a_cited_brief_paragraph_lends_its_words_to_a_quotation[a-cite-the-ledger-lacks-is-for-the-evidence-check]": ("test_only_a_cited_brief_paragraph_lends_its_words_to_a_quotation", "a-cite-the-ledger-lacks"),
}
# the node ids in nodes.txt may be cut by the collector at the first space of a long id? no: keep as read
newmap = {}
for o, (fn, pid) in old.items():
    if pid is None:
        c = [n for n in nodes if n == P + fn]
    else:
        c = [n for n in nodes if n.startswith(P + fn + "[" + pid)]
    assert len(c) == 1, (o, c)
    newmap["tests/test_pins_verify_binding.py::" + o] = c[0]
disp = json.load(open(f"{J}/dispositions.json"))
out = []
missing = []
for d in disp:
    if d["disposition"] == "test":
        ts = []
        for t in d["tests"]:
            ts.append(newmap[t])
        ts = sorted(set(ts))
    else:
        ts = None
    r = {"id": d["id"], "disposition": d["disposition"], "reason": d["reason"]}
    if ts is not None:
        r["tests"] = ts
    out.append(r)
used = {t for r in out for t in r.get("tests", [])}
print(len(out), "dispositions;", len(used), "of", len(nodes), "node ids used; unused:", [n for n in nodes if n not in used])
json.dump(out, open(f"{J}/out/dispositions_new.json", "w"), indent=1)
