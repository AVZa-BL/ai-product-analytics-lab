import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixd-F2/tools")
import secpatch as sp

S = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sections/"
T = S + "T36.tpl.md"
RED = S + "T36.red.txt"
NEW = ("tests/test_computed_table.py", "tests/test_tables.py", "tests/test_draft.py", "tests/test_gate_actions.py")

sp.replace_text(T, "`analyst-iv-diagnose/tests/test_table_72.py`, `analyst-iv-diagnose/tests/test_log_pipeline.py`\n- Delete:",
    "`analyst-iv-diagnose/tests/test_table_72.py`, `analyst-iv-diagnose/tests/test_log_pipeline.py`, "
    + ", ".join(f"`analyst-iv-diagnose/{p}`" for p in NEW) + "\n- Delete:")
sp.replace_text(T, "T35 (the contrast fits, the gate states on file sets B and C, and `tests/data/rules/contrast.json`). Through them:",
    "T35 (the contrast fits, the gate states on file sets B and C, and `tests/data/rules/contrast.json`). Four more tests are quoted whole below because they now take three helpers from `tests/recipes.py`: `tests/test_gate_actions.py` of T15, `tests/test_draft.py` of T16, `tests/test_tables.py` of T24 and `tests/test_computed_table.py` of T34 (T07 and T08 made the last two). Through them:")
sp.replace_text(T, "`tests/test_retention_words.py` holds 14 tests of 54 rows", "`tests/test_retention_words.py` holds 13 tests of 53 rows")
row = [l for l in open(T, encoding="utf-8").read().split("\n") if l.startswith("| `test_the_prompt_teaches_the_age_the_definition_and_the_two_effects`")]
assert len(row) == 1
sp.replace_text(T, row[0] + "\n",
    "| `test_a_ledger_recipe_can_name_the_headline_that_the_gates_read_it_under` (1 row, in `tests/test_harness.py`) | The recipe `ratio` gives a header whose headline is `retention`, and every event's gate state reads `closed: relations are computed for additive headlines`, as the contract's table of fixtures says. | A recipe that keeps the headline of its base, so that its gates close at condition 3 for a reason that has nothing to do with its figures, and a fixture that the rule rows name but that does not state what the contract says of it. |\n")

sp.replace_text(T, "which is what lets the rows that T35 left out run.",
    "which is what lets the rows that T35 left out run. A recipe may name the headline of the header that the gates read it under (`headline` of a `LedgerRecipe`), and the recipe `ratio` names `retention`: the harness then gives the header that headline and the metric of its retention table, since the gates read the range from the header, and without it `ratio` would keep the breakdown headline of its base and close every event at condition 3 (`the scope's share was not read`), where the contract's table of fixtures says `closed: relations are computed for additive headlines`.")
sp.replace_text(T, "`tests/test_harness.py` leaves the `gate` entries out of the entries that a ledger recipe changes, since the harness now writes them again. `tests/recipes.py` gains the data variant `lag1` (a retention lag of one day, so that every cell is provisional),",
    "`tests/test_harness.py` leaves the `gate` entries out of the entries that a ledger recipe changes, since the harness now writes them again, and gains the one test of the headline of a recipe. `tests/recipes.py` gains the data variant `lag1` (a retention lag of one day, so that every cell is provisional), the field `headline` of a ledger recipe and three builders that two test files each wrote twice before (`case_computed`, `two_weeks` and `event_gate`, used by the four tests quoted after these),")
sp.replace_text(T, "@@FILE analyst-iv-diagnose/tests/test_log_pipeline.py@@\n",
    "@@FILE analyst-iv-diagnose/tests/test_log_pipeline.py@@\n\n"
    "Four more tests change only in where their helpers come from, and each is quoted whole. `tests/test_computed_table.py` and `tests/test_tables.py` each built the computed case (`case_computed`) and `two_weeks`, the two-week table of the tests of the writers, in the same words; `tests/test_draft.py` and `tests/test_gate_actions.py` each wrote `event_gate`. All three are now imported from `tests/recipes.py`, which is also why these files are quoted here and not before: `recipes.py` first exists at T18, after the tasks that made them. `tests/test_draft.py` also loses the one call of the checker of the API's subset, which this plan no longer keeps, so that its test of the schema is named for what it holds.\n\n"
    + "\n\n".join(f"@@FILE analyst-iv-diagnose/{p}@@" for p in NEW) + "\n")
sp.replace_text(T, "tests/test_harness.py tests/test_table_72.py tests/test_log_pipeline.py -q@@",
    "tests/test_harness.py tests/test_table_72.py tests/test_log_pipeline.py " + " ".join(NEW) + " -q@@")
sp.replace_text(T, "tests/test_harness.py tests/test_table_72.py tests/test_log_pipeline.py@@",
    "tests/test_harness.py tests/test_table_72.py tests/test_log_pipeline.py " + " ".join(NEW) + "@@")
sp.replace_text(T, "analyst-iv-diagnose/tests/test_table_72.py analyst-iv-diagnose/tests/test_log_pipeline.py analyst-iv-diagnose/tests/case/case_numbers.py &&",
    "analyst-iv-diagnose/tests/test_table_72.py analyst-iv-diagnose/tests/test_log_pipeline.py " + " ".join(f"analyst-iv-diagnose/{p}" for p in NEW) + " analyst-iv-diagnose/tests/case/case_numbers.py &&")
sp.replace_text(T, "lines=102-192@@", "lines=101-190@@")
sp.replace_text(T, "to the `gate` entries that the harness writes after a ledger recipe, and to the sentence of the prompt.",
    "to the `gate` entries that the harness writes after a ledger recipe, to the headline and the metric that the harness gives a header for a recipe that names a headline, and to the sentence of the prompt.")
sp.replace_text(T, "The change that does not write the `gate` entries again after a ledger recipe is refused by `tests/test_harness.py` and by no rule row.",
    "The change that does not write the `gate` entries again after a ledger recipe is refused by `tests/test_harness.py` and by no rule row, and so is the one that leaves the headline out of the recipe `ratio`; the one that gives the header the headline and not the metric is refused by three rule rows (`retention_words` 27, 39 and 40) and by no test of the harness. The change to the sentence of the prompt that teaches the reversal form is refused by no test: the test that repeated the sentences of the prompt was cut, since it failed with every rewording and held nothing that a check reads (see Limits).")
sp.replace_text(T, "- The changes of Step 5 are hand-made and not exhaustive.",
    "- The sentences of the prompt that teach the age, the definition, the two effects and the installs clause are not tried by any test: a test of them would repeat the prose and fail with every rewording, and what a model makes of them is shown only by the first call of a model (T38). The rules themselves are tried by the rows of this task.\n- The changes of Step 5 are hand-made and not exhaustive.")
