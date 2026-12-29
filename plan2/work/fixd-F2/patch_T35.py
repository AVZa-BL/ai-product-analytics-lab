import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixd-F2/tools")
import secpatch as sp
from pathlib import Path

S = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sections/"
MD, TPL = S + "T35.md", S + "T35.tpl.md"

# the block: the file that T35 used to add as a twin is the file of T29, quoted whole in its new form
text = Path(MD).read_text(encoding="utf-8")
_, _, body = sp.block_span(text, "tests/test_gate_seeds_retention.py")
assert body == Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixd-F2/test_gate_seeds_retention.orig.py").read_text(encoding="utf-8"), "block differs"
sp.add_block_after(MD, "tests/test_gate_seeds_retention.py", "tests/test_gate_seeds.py")
sp.drop_block(MD, "tests/test_gate_seeds_retention.py")

both = lambda old, new: [sp.replace_text(f, old, new) for f in (MD, TPL)]
both("- Create: `analyst-iv-diagnose/tests/test_gate_states_retention.py`, `analyst-iv-diagnose/tests/test_gate_seeds_retention.py`, `analyst-iv-diagnose/tests/data/rules/contrast.json`",
     "- Create: `analyst-iv-diagnose/tests/test_gate_states_retention.py`, `analyst-iv-diagnose/tests/data/rules/contrast.json`")
both("`analyst-iv-diagnose/tests/test_report_sections.py`, `analyst-iv-diagnose/tests/data/rules/reasons.json`\n",
     "`analyst-iv-diagnose/tests/test_report_sections.py`, `analyst-iv-diagnose/tests/test_gate_seeds.py`, `analyst-iv-diagnose/tests/data/rules/reasons.json`\n")
both("and `tests/test_gate_seeds_retention.py` one test of 3 rows.",
     "and `tests/test_gate_seeds.py`, which T29 made for set A and this task changes to try set B as well, one test of 6 rows.")
both("| `test_a_holdout_waits_for_the_investigation_of_its_rival_on_every_seed_with_the_table` (3 rows) | On seeds 44, 1 and 2 of the two-week case the rival of the iOS release is read, a holdout with no investigation before it is refused by the order rule, and one with it is not. | An order rule that holds on one seed's figures only. |",
     "| `test_a_holdout_waits_for_the_investigation_of_its_rival_on_every_seed` (6 rows) | On seeds 44, 1 and 2, with the change log and no table (set A, where the rival cannot be read) and with the two-week case (set B, where the rival is read), a holdout with no investigation before it is refused by the order rule, and one with it is not. | An order rule that holds on one seed's figures only, or on one file set only. |")
sp.replace_text(MD, "| `test_a_holdout_waits_for_the_investigation_of_its_rival_on_every_seed_with_the_table` (3 rows)",
                "| `test_a_holdout_waits_for_the_investigation_of_its_rival_on_every_seed` (6 rows)") if False else None
both("@@FILE analyst-iv-diagnose/tests/test_gate_seeds_retention.py@@", "@@FILE analyst-iv-diagnose/tests/test_gate_seeds.py@@") if False else None
sp.replace_text(TPL, "@@FILE analyst-iv-diagnose/tests/test_gate_seeds_retention.py@@",
                "The test of the order rule that T29 made is changed, and not twinned: its one body takes the file set, the rules file and the fixture as parameters, so that the two-week case (set B, with `contrast.json`) is tried on the same three seeds as the change log (set A, with `reasons.json`). It is quoted whole.\n\n@@FILE analyst-iv-diagnose/tests/test_gate_seeds.py@@")
sp.replace_text(MD, "<!-- file: analyst-iv-diagnose/tests/test_gate_seeds.py -->",
                "The test of the order rule that T29 made is changed, and not twinned: its one body takes the file set, the rules file and the fixture as parameters, so that the two-week case (set B, with `contrast.json`) is tried on the same three seeds as the change log (set A, with `reasons.json`). It is quoted whole.\n\n<!-- file: analyst-iv-diagnose/tests/test_gate_seeds.py -->")

# Step 2: the command selects the merged file by `seeds`, and the failing run is recorded again
both('python -m pytest tests/test_gate_states_retention.py tests/test_gate_seeds_retention.py tests/test_rules.py -k "retention or contrast or reasons:14" -q --tb=line',
     'python -m pytest tests/test_gate_states_retention.py tests/test_gate_seeds.py tests/test_rules.py -k "retention or contrast or reasons:14 or seeds" -q --tb=line')
sp.replace_text(MD, "57 failed, 35 passed, 129 deselected in 0.XXs", "57 failed, 38 passed, 129 deselected in 0.XXs")
both("the 35 that pass are 8 rows of this file that the code already meets (the two phrases for no table and no installs, the blockers of a run with no table and of a retention headline, and the premise and the range at the first age), the 3 seeds,",
     "the 38 that pass are 8 rows of this file that the code already meets (the two phrases for no table and no installs, the blockers of a run with no table and of a retention headline, and the premise and the range at the first age), the 6 rows of the seeds (the order rule already holds on both file sets),")

# Step 4 and 6
both("@@RUN python -m pytest tests/test_gate_seeds_retention.py -q@@", "@@RUN python -m pytest tests/test_gate_seeds.py -q@@") if False else None
sp.replace_text(TPL, "@@RUN python -m pytest tests/test_gate_seeds_retention.py -q@@", "@@RUN python -m pytest tests/test_gate_seeds.py -q@@")
old_line = "...                                                                      [100%]"
sp.replace_text(MD, "$ python -m pytest tests/test_gate_seeds_retention.py -q\n" + old_line + "\n3 passed in 0.XXs",
                "$ python -m pytest tests/test_gate_seeds.py -q\n" + "......" + " " * (len(old_line) - 6 - 6) + "[100%]" + "\n6 passed in 0.XXs")
both("tests/test_gate_states_retention.py tests/test_gate_seeds_retention.py tests/test_report_sections.py@@" , "tests/test_gate_states_retention.py tests/test_gate_seeds.py tests/test_report_sections.py@@") if False else None
sp.replace_text(TPL, "tests/test_gate_states_retention.py tests/test_gate_seeds_retention.py tests/test_report_sections.py@@",
                "tests/test_gate_states_retention.py tests/test_gate_seeds.py tests/test_report_sections.py@@")
sp.replace_text(MD, "$ ruff check src/analyst_iv_diagnose/hypotheses.py src/analyst_iv_diagnose/gates.py tests/test_gate_states_retention.py tests/test_gate_seeds_retention.py tests/test_report_sections.py",
                "$ ruff check src/analyst_iv_diagnose/hypotheses.py src/analyst_iv_diagnose/gates.py tests/test_gate_states_retention.py tests/test_gate_seeds.py tests/test_report_sections.py")
both("analyst-iv-diagnose/tests/test_gate_states_retention.py analyst-iv-diagnose/tests/test_gate_seeds_retention.py analyst-iv-diagnose/tests/data/rules/contrast.json",
     "analyst-iv-diagnose/tests/test_gate_states_retention.py analyst-iv-diagnose/tests/test_gate_seeds.py analyst-iv-diagnose/tests/data/rules/contrast.json")
