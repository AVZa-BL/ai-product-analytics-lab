import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixd-F1/tools")
from cut import cut
P = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/"
q = P + "assembly/templates/close-questions.md"
cut(q, "and a `product_action` under another kind. `verify_binding.KIND_RULES` is read by no check, and one test (`test_an_acts_sentence_of_another_action_needs_no_notice`) builds",
       "and a `product_action` under another kind. One test (`test_an_acts_sentence_of_another_action_needs_no_notice`) builds")
cut(q, "- Refuse both mismatches :: One rule in `verify_binding.py` and its rows; the test above needs another way to build its case.",
       "- Refuse both mismatches :: One rule in `verify_binding.py` and its rows, with the table of the typed fields that each kind may fill, which the plan does not carry; the test above needs another way to build its case.")
cut(q, "is writing something the contract does not allow, and the rule table exists already. It costs one rule in `verify_binding.py` with its rows, and the test named above needs another way to build its case.",
       "is writing something the contract does not allow. It costs one rule in `verify_binding.py` with its rows and the table of the typed fields that each kind may fill, which the plan does not carry, and the test named above needs another way to build its case.")
cut(q, "Meanwhile: The plan keys the notice on the action (T28); `KIND_RULES` is read by no check.",
       "Meanwhile: The plan keys the notice on the action (T28).")
c = P + "contract/CONTRACT.md"
cut(c, "`computed_table.label_of(location, *, windows)`: the non-empty parts", "`computed_table.label_of(location)`: the non-empty parts")
cut(c, " `verify_binding.KIND_RULES` holds which typed fields each kind may fill.\n", "\n")
cut(c, "(spliced from `gates.CONDITION_TEXTS`; the third column is when the condition is decided)", "(the third column is when the condition is decided)")
