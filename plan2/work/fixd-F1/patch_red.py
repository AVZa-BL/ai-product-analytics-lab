import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixd-F1/tools")
import secpatch as sp
S = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sections/"
R = sp.replace_text
R(S + "T28.red.txt", "E   ImportError: cannot import name 'CONDITION_TEXTS' from", "E   ImportError: cannot import name 'product_test_state' from")
R(S + "T28.md", "E   ImportError: cannot import name 'CONDITION_TEXTS' from", "E   ImportError: cannot import name 'product_test_state' from")
old = "the file cannot be collected because `CONDITION_TEXTS`, the first name it imports from the gates that does not exist yet (`product_test_state` is another), is missing,"
new = "the file cannot be collected because `product_test_state`, the first name it imports from the gates that does not exist yet, is missing,"
R(S + "T28.md", old, new)
R(S + "T28.tpl.md", old, new)
