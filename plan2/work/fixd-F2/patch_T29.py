import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixd-F2/tools")
import secpatch as sp
from pathlib import Path

S = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sections/"
MD, TPL = S + "T29.md", S + "T29.tpl.md"

text = Path(MD).read_text(encoding="utf-8")
_, _, body = sp.block_span(text, "tests/test_reasons_step5.py")
assert body == sp.orig_text("tests/test_reasons_step5.py"), "T29 block is not the file as it was"
sp.swap_to_sandbox(MD, "tests/test_reasons_step5.py")

old_row = ("| `test_the_prompt_tells_the_shapes_the_order_and_the_markers_that_code_checks` (1 row) | The two shapes of a typed test with its scope and the relation of its `expect`, "
           "the incomplete log, the investigation and every marker in the system prompt. | A rule that code checks and the model was never told. |")
new_row = ("| `test_the_prompt_lists_every_marker_that_code_checks` (1 row) | Every marker of `ACT_MARKERS` stands in the system prompt. "
           "| A marker that code refuses in a free-text action and that the prompt does not list, so that the model is never told it. |")
for f in (MD, TPL):
    sp.replace_text(f, old_row, new_row)

# the prompt is no longer tried by its sentences: Limits (both files)
limit = ("- The sentences of the system prompt are not tried, only that it lists every marker of `ACT_MARKERS`: a test that repeated the shapes of a typed test, "
         "the order of an investigation, the scope or the relation of an `expect` would fail with every rewording and guard nothing that code checks, so a change that "
         "leaves one of them out is refused by no test, and what the model makes of the prompt is shown only by the first call of a model (T38).\n")
for f in (MD, TPL):
    sp.replace_text(f, "- The changes of Step 5 are hand-made and not exhaustive.\n", limit + "- The changes of Step 5 are hand-made and not exhaustive.\n")

# Step 5: three changes are refused by no test (T29.md holds the expanded paragraph, the template the marker)
sp.replace_text(MD,
    "Every one was refused by at least one test.\nThe changes are to the words of a free-text action",
    "75 were refused by at least one test and 3 were refused by no test; the 3 are listed below with the reason given for it.\nThe changes are to the words of a free-text action")
for f in (MD, TPL):
    sp.replace_text(f,
        "and to the prompt (the scope, the relation and the words of the shapes). No test told four rules",
        "and to the prompt (the markers, the order of an investigation, the scope and the relation of a typed test). Three changes to the prompt are refused by no test: the one that leaves out the order of an investigation, the one that does not say what the scope of a typed test is and the one that does not say which relation an `expect` holds. The test of the prompt lists the markers only, since a test that repeated its sentences would guard nothing that code checks (see Limits). No test told four rules")
