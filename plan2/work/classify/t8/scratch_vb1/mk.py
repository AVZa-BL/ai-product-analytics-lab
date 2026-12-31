import json
P = "analyst_iv_diagnose/verify_binding.py:"
T = "tests/test_gap_t8_verify_binding_1.py::"
APP = T + "test_an_apposition_may_use_the_small_words_that_join_the_events_own"
CASE = T + "test_an_event_is_named_in_any_case"
RATE = T + "test_a_sentence_that_quotes_a_rate_effect_cites_the_mix_effect_too"
OTHER = T + "test_an_enumeration_reads_the_split_of_the_headline_and_no_split_at_an_age"
OWN = T + "test_an_enumeration_reads_only_the_own_change_of_each_segment"
VERB = T + "test_the_enumeration_sign_line_says_the_verb_the_sentence_wrote"
LINE = T + "test_a_problem_line_tells_the_model_what_it_declared_and_what_is_allowed"
V = []
def add(i, verdict, why, evidence="", test=None, severity="none"):
    d = {"id": P + i, "verdict": verdict, "why": why, "evidence": evidence, "severity": severity}
    if test: d["test"] = test
    V.append(d)

add("112:38:elem:delete-2", "gap",
    "Without `the` in _SMALL, an apposition such as 'the new tutorial' is refused as foreign words, so a correct event sentence gets a false D13 line sent back to the model. The contract fixes 'the event's own words' but the existing test pins only a/an/with, so dropping `the` is unpinned.",
    "Original: passes twice. Mutant: [the new tutorial] fails with `assert ['D13 frame a...iption (ev5)'] == []`.",
    APP + "[the new tutorial]", "minor")
add("112:79:elem:delete-8", "gap",
    "Without `on` in _SMALL, 'a tutorial on SDK update' is refused as an apposition that holds foreign words. Same unpinned small-word list as `the`.",
    "Original: passes twice. Mutant: [a tutorial on SDK update] fails with `assert ['D13 frame a...iption (ev5)'] == []`.",
    APP + "[a tutorial on SDK update]", "minor")
add("128:28:elem:delete-0", "gap",
    "With the mix effect dropped from _MIX_RATE_EFFECTS, a sentence quoting only the rate effect (no mix effect cited) no longer gets the D10 'both effects' line, so a half-cited decomposition passes the check.",
    "Original: passes twice; a rate-only sentence gives `D10 both effects: ... it cites E123`. Mutant: fails with `assert [] != []`.",
    RATE, "result")
add("209:18:bool:True->False", "equivalent",
    "frozen only changes __hash__ (becomes None) and whether assignment raises; __eq__ is unchanged. No code hashes, sets, dict-keys, assigns to, replaces or caches a _Cited, and its `keys` field is a dict so hashing would raise in both versions.",
    "Differential: patched _Cited.__hash__ and _Event.__hash__ to raise and ran tests/test_verify_binding.py + tests/test_event_frames.py (204 passed, 0 hash calls). The mutation run already had all 4,487 tests pass.")
add("222:18:bool:True->False", "equivalent",
    "Same argument as for _Cited: only hashing and attribute assignment change, and neither is used on an _Event; the objects are built once per check and only read.",
    "Same differential run (hash patched to raise on _Event): 204 passed, 0 hash calls. Not verified: no static proof against code outside the module that may pickle or hash these private objects (none found by grep).")
add("246:58:cmp:Gt->GtE", "unreachable",
    "The `len(fields) > 2` test only differs from `>= 2` for a description with exactly 2 fields, and event descriptions in the ledger always have 5 fields (`id | days | kind | scope | text`). The guards are the pipeline-only ledger construction, the closed kind list and the change-log reader's `_holds_bar` refusal of ` | ` in a scope or text.",
    "Differential on _events with descriptions of 5..1 fields: all identical to the original except the 2-field one (mutant raises IndexError, original returns the text). Every event description in the case ledger has exactly 5 fields.")
add("246:60:int:2->3", "unreachable",
    "`len(fields) > 3` differs from `> 2` only for a 3-field description (the kind field is then read as empty), and the ledger always writes 5 fields. Same guards: pipeline-built ledger, closed kind list, `_holds_bar`.",
    "Differential on _events with 5..1 fields: only the 3-field description differs (kind becomes empty); the case ledger holds only 5-field descriptions.")
add("254:21:cond:ifexp-False", "gap",
    "_declared returns the string 'none' for an undeclared field, and that line goes back to the model in the repair loop; the mutant turns it into 'None'. The word is the vocabulary of the typed fields in the prompt, and no test asserts the end of the metric line.",
    "Original: passes twice. Mutant: fails with `assert 'the sentence declares none' in 'D5 metric differs: E64 is of Daily active players; the sen...`.",
    LINE + "[a field that is none]", "minor")
add("257:45:bool:True->False", "gap",
    "_whole defaults to a case-insensitive match; with ignore_case=False an event name or id written in another case ('US Thanksgiving' as 'us thanksgiving', 'EV6') is no longer detected as naming another event. The fence that stops a sentence from naming an event other than the declared one loses its case folding.",
    "Original: passes twice. Mutant: both cases fail with `assert [] == ['D5 text nam...declares ev5']`.",
    CASE, "result")
add("383:28:int:1->0", "gap",
    "The 'family not allowed' line names the allowed entry with only[1]; with only[0] it says 'other than its stat' (or 'name') instead of the real allowed value ('definition' or 'L'), so the model is told the wrong thing to cite. The line is model-facing and the existing tests assert only the phrase that starts it.",
    "Original: passes twice. Mutant: fails with `assert 'is a parameters entry other than its L, the only one that coincides cites' in 'D5 family not allowed: E21 is a parameter...`.",
    LINE + "[the one entry a section cites]", "minor")
add("394:18:cond:ifexp-False", "equivalent",
    "_fields.age is only compared with `keys['age'] != age`; age keys in the ledger are always str(int), so both None and 'None' differ from every key and the comparison is always True. The message uses sentence.age, not the field.",
    "Differential: 36 sentence cases (age None/1/2 x 3 metrics x 4 cite sets); the hash of all problem lines is identical on original and mutant (4e5b940371ff9f62), 18 cases with an age line. Not verified: a ledger with a literal age key 'None' (no writer produces one).")
add("480:31:cond:comp-True", "gap",
    "With the filter replaced by True, `own` in the enumeration also takes the other split entries a sentence cites (contribution_pp and others), so a negative contribution counts as one more segment that fell and a correct 'only platform that fell' sentence gets a false 'also fell' line.",
    "Original: passes twice. Mutant: fails with `assert ['D5 enumerat...75 also fell'] == []`. Also kills 480:51.",
    OWN, "result")
add("480:51:boolop:And->Or", "gap",
    "With `or`, every split entry counts as an own-change entry, which has the same effect as the previous mutant: a cited contribution_pp entry of the same split becomes a false 'also fell' segment. The same test kills it.",
    "Original: passes twice. Mutant: fails with `assert ['D5 enumerat...75 also fell'] == []`. Killed by the same test as 480:31.",
    OWN, "result")
add("505:16:str:append-X", "gap",
    "The group of split entries an enumeration compares must exclude entries that carry an age; with the key 'ageX' the age-bearing ratio entry of the same metric, dim and window joins the group, and its (other) segment makes a false 'enumeration incomplete' line. It needs a header whose metric equals the retention metric and a retention table with more than 10 platform values, which is contrived but accepted by the pipeline.",
    "Original: passes twice. Mutant: fails with `assert ['D5 enumerat...ntence lists'] == []`. Reachability: the header does not refuse metric == retention.metric and the retention reader allows 60 values against TOP_SEGMENTS=10.",
    OTHER, "minor")
add("529:21:cond:ifexp-False", "gap",
    "The verb of the enumeration sign line is always 'rose'; for a sentence that wrote 'fell' the line then states the opposite direction ('not the only one that rose'), which is sent to the model to repair its text.",
    "Original: passes twice. Mutant: fails with `assert ['platform=iO...ne that rose'] == ['platform=iO...ne that fell']` on the [fell] case.",
    VERB + "[fell]", "minor")
add("529:21:cond:ifexp-True", "gap",
    "The verb of the enumeration sign line is always 'fell'; for a sentence that wrote 'rose' the line says 'fell', the opposite of what was written.",
    "Original: passes twice. Mutant: fails with `assert ['platform=iO...ne that fell'] == ['platform=iO...ne that rose']` on the [rose] case.",
    VERB + "[rose]", "minor")

out = {
  "batch": "t8-verify-binding-1",
  "verdicts": V,
  "test_file": "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/classify/t8/out/t8-verify-binding-1/test_gap_t8_verify_binding_1.py",
  "notes": "Test file is tests/test_gap_t8_verify_binding_1.py (7 test functions, 11 cases); it adds one entry to tests.test_verify_binding.VARIANTS (lookup by key only). Unverified: 505:16 needs a header metric equal to the retention metric plus more than 10 segment values, shown reachable but not run end to end through the pipeline with a real model; 394:18 and the frozen mutants rest on grep plus differential runs. No session-title tool was used here; the user can run `/rename ✅ [done] <original title>`.",
}
json.dump(out, open("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/classify/t8/out/t8-verify-binding-1/classify.json", "w"), indent=1, ensure_ascii=False)
print(len(V))
