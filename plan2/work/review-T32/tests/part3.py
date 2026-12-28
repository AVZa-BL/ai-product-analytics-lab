import json, sys
sys.path.insert(0, '.')
import exper
C2 = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T32/tests/copy2'
MUT = {
 # label: (edits, named test)
 "T28#17 unread phrases not deduplicated": ([("gates.py", "*dict.fromkeys(phrases)", "*phrases", 1)],
    "tests/test_gate_states.py::test_a_scope_that_is_no_column_of_the_table_has_no_relation_and_no_share"),
 "T28#29 rivals last-first": ([("hypotheses.py", "return tuple(found)", "return tuple(reversed(found))", 2)],
    "tests/test_gate_states.py::test_a_campaign_has_a_product_test_only_when_its_text_holds_no_pause_word"),
 "T28#64 fits read in opposite order": ([("hypotheses.py", "        for predicts in CAUSE_TABLE[cause_kind_of(event)].predicts\n        if predicts != \"none\"", "        for predicts in reversed(CAUSE_TABLE[cause_kind_of(event)].predicts)\n        if predicts != \"none\"", 1)],
    "tests/test_gate_states.py::test_a_scope_that_is_no_column_of_the_table_has_no_relation_and_no_share"),
 "T29#41 entries of the brief read as locations": ([("verify_reasons.py", "        if entry is not None and family_of(entry.location) is not None\n", "        if entry is not None\n", 1)],
    "tests/test_rules.py::test_a_row_is_met_by_the_checks_that_exist[claims_a:1:D3-pass]"),
 "T29#45 relation asked of an event not in ledger": ([("verify_reasons.py", " or event not in related", "", 1)],
    "tests/test_verify_reasons.py::test_a_reason_is_typed_as_the_cause_table_says[a-tracking-change-is-an-instrumentation-event]"),
 "T29#22 closed condition printed with prefix": ([("verify_reasons.py", '.removeprefix("closed: ")', "", 1)],
    "tests/test_rules.py::test_a_row_is_met_by_the_checks_that_exist[reasons:20:D16-campaigns-fail]"),
 "T30#46 precedes dropped from coincidence words": ([("verify_claims.py", '"coincides with", "coincide with", "is consistent with", "is one of", "precedes",\n        ),\n    ),\n    "singling_out"', '"coincides with", "coincide with", "is consistent with", "is one of",\n        ),\n    ),\n    "singling_out"', 1)],
    "tests/test_claims_b.py::test_the_classes_of_this_part_hold_the_forms_of_their_lists_and_no_other"),
 "T30#66 every count of days negative": ([("verify_figures.py", '(?= days? after the onset of\\b)", re.IGNORECASE), r"-\\1")', '(?= days?\\b)", re.IGNORECASE), r"-\\1")', 1)],
    "tests/test_rules.py::test_a_row_is_met_by_the_checks_that_exist[frames:1:D13-pass]"),
 "T30#36 last full stop kept": ([("verify_binding.py", '.removesuffix(".")', '', 1)],
    "tests/test_event_frames.py::test_a_sentence_about_an_event_is_read_frame_by_frame[the name]"),
 "T32#26 no-lifecycle basis said without a players file": ([("gates.py", "    if read and not offered:", "    if not offered:", 1)],
    "tests/test_end_to_end.py::test_the_clean_replay_gives_a_complete_diagnosis"),
 "T32#9 every row compared in tie-out": ([("quality.py", "        if row.dims == total_dims and row.value is not None:", "        if row.value is not None:", 1)],
    "tests/test_lifecycle_pipeline.py::test_the_day_pair_gives_the_flows_of_both_transitions_and_the_older_has_no_previous"),
 "T32#37 table windows in other order": ([("tables.py", "                for win in _WINDOW_WORDS\n            ),\n        ]\n        for stat in FAMILIES", "                for win in reversed(_WINDOW_WORDS)\n            ),\n        ]\n        for stat in FAMILIES", 1)],
    "tests/test_lifecycle_pipeline.py::test_the_command_reads_the_players_and_prints_the_lifecycle_after_where"),
}
only = sys.argv[1:]
for label, (edits, test) in MUT.items():
    if only and not any(o in label for o in only): continue
    r = exper.run(C2, edits, [test])
    print(label, "|", test.split("::")[1][:60], "->", r.get("summary") or r, "| failed:", [f.split('::')[-1][:50] for f in r.get("failed", [])], flush=True)
