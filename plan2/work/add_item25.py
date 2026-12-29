import json
# 1. CONTRACT.md: item 25
p = 'contract/CONTRACT.md'
s = open(p, encoding='utf-8').read()
assert s.rstrip('\n').split('\n')[-1].startswith('24. **Built by the fix run for the review of T33 to T37')
assert '\n25. ' not in s
item = (
 "25. **Built by the second fix run, for the critique of the whole plan.** "
 "(a) Definitions that nothing read are gone (F1): `periods.weekday_counts`, `periods.earlier_windows`, `hypotheses.FIT_STATES`, "
 "`verify_binding.KIND_RULES` and its `Kind` import, `verify_claims._empty` (cut only in T36, the last quote; T20, T21, T30 and T32 call it in their eras), "
 "`events.evidence_level` (the level that an event prints is `tables._evidence_level`), `gates.CONDITION_TEXTS` (the seven conditions are pinned by the test of the gate line) "
 "and the unread `windows` parameter of `computed_table.label_of`. Item 14 above names `verify_binding.KIND_RULES` and `gates.CONDITION_TEXTS`: both are gone, and so is the table of what each kind of claim may cite that section 8.3 states "
 "(a question for the owner would bring it back). `recipes.apply` keeps an unread `windows` keyword on purpose: dropping it touches sixteen call sites in eleven test files and about "
 "twenty-five quoted blocks, three of them frozen. "
 "(b) `tests/schemas.py`, slice 1's checker of the API's schema subset, is not kept (F2): the two closed schemas are compared whole with their expected text in `test_draft.py` and `test_premise.py`; "
 "section 5.4 above says that both pass `api_schema_problems` and the committed contract (section 7.3) and design (sections 3 and 11) say that they pass `schemas.py`; no test runs that checker now, "
 "and that the provider accepts both schemas is checked only by the first call of T38. "
 "(c) The ledger recipe `ratio` sets `header.headline` to retention (and the header metric to the retention metric), so that the gates read `closed: relations are computed for additive headlines` as the contract's ratio fixture says (`LedgerRecipe.headline`; the `fixture()` of `rules_harness.py`). "
 "(d) D16, the frame of an investigation (F3): every sentence of action `investigate`, in any section, reads `Read the <source> for <segment>: <observation>` or, for a `split_by` check, `Split the change by <dimension>: <observation>`; "
 "the contract gives the frame with an example for iOS only, so the plan's own readings are: the source is the sentence's own check with underscores as spaces ('sdk changelog', 'release notes'), 'break location by age' for `break_location_by_age`, "
 "the values of a crossed segment joined by a space ('iOS US'), 'the total' for the segment `all`. A product action that carries an investigation but not the frame, and a sentence that only says to ignore or not to read, discharge nothing: the order rule counts a sentence only if it has the frame. "
 "(e) D16, the clauses of a product action (F3): the installs clause is the one the ledger allows, as the filter of D13 has it (the statement where the days of the series are read, 'the daily installs of the scope were not read' where only its weeks are, 'the installs of the scope were not read' where the ledger has no installs entry); "
 "conditions 5 and 6 are read in the clauses after the first, each whole, and the first clause of a free-text action stays free, as the contract has it. The name of an event is not scanned for markers (an event named 'iOS 3.4 to improve onboarding' is no purpose marker). "
 "(f) The system prompt of the draft gains one clause that teaches the frame of (d). No model was run: whether a model writes the frame is not known until T38; the refusal prints the exact head, so one repair round should do."
)
open(p, 'w', encoding='utf-8').write(s.rstrip('\n') + '\n' + item + '\n' if s.endswith('\n') else s + '\n' + item)
print('CONTRACT.md: item 25 added')
# 2. final.json: one more spec_refinement
raw = open('final.json', encoding='utf-8').read()
t = json.loads(raw)
assert json.dumps(t, indent=1, ensure_ascii=False) == raw
t['spec_refinements'].append({
 "spec_text": "Contract 7.3 and design sections 3 and 11: the draft and premise schemas pass `schemas.py`, the checker of the API's schema subset written whole here.",
 "issue": "Only the two schema tests used the checker, and the comparison of each schema with its expected text refuses every mutant of the schema that the checker refused.",
 "plan_wording": "No `tests/schemas.py`; each closed schema is compared whole with its expected text; that the provider accepts both is checked only by the first call of the live run.",
})
open('final.json', 'w', encoding='utf-8').write(json.dumps(t, indent=1, ensure_ascii=False))
print('final.json: spec_refinements', len(t['spec_refinements']))
