import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixd-F17")
from rep import rep
BOTH = [
 ("and 33 go (the twin of an unadjusted figure, the cite of an image and the labels of a reason belong to no rule of the contract, and the rows that only repeated another).",
  "and 33 go (the twin of an unadjusted figure, the cite of an image and the labels of a reason belong to no rule of the contract, and the rows that only repeated another); slice 1's plan went on after the state that these tests come from (`d9a6907`) and its branch (`0f35ba6`) added 2 rows to this file (the listing of the repeated ids of a sentence, at 20 and at 21), which are carried as the 2 rows of `test_D1_counts_the_repeated_ids_it_left_out_only_when_it_did_leave_some_out`."),
 ("The three test files hold 20 tests and 59 rows", "The three test files hold 21 tests and 61 rows"),
 ("9 tests of 38 rows for Check 1", "10 tests of 40 rows for Check 1"),
 ("| `test_every_fault_is_said_and_the_problems_come_in_sentence_order` |",
  "| `test_D1_counts_the_repeated_ids_it_left_out_only_when_it_did_leave_some_out` (2 rows) | A sentence that cites 20 ids twice names the 20 (the last is `E1019`) and counts no rest; one that cites 21 ids twice names 20 and ends `E1019 and 1 more`. | A count of the rest said when nothing was left out, or left out when one id was. |\n| `test_every_fault_is_said_and_the_problems_come_in_sentence_order` |"),
 ("the cut at twenty lines and the count of the rest; repeats; each spelling of an id;", "the cut at twenty lines and the count of the rest; repeats and the count of the repeated ids that are left out; each spelling of an id;"),
 ("- The look-alike spellings of an id that are tried are the ones that the tests list,",
  "- Slice 1's plan added 2 rows to `test_verify_evidence.py` after the state these tests come from (its commit `3436a01`, from a mutation run of its own); both were read against the code of this task and both are carried, as the rows of 20 and 21 repeated ids: the change that counts the rest of the ids when none is left out (`rest >= 0`), and the change that counts it only when more than one is (`rest > 1`), passed every test of the first state and each fails one of the two rows. No row of that file was left out for it.\n- The look-alike spellings of an id that are tried are the ones that the tests list,"),
]
rep("T18.tpl.md", BOTH)
rep("T18.md", BOTH + [
 ("The writers made **67 hand-made changes** to the code of this task", "The writers made **69 hand-made changes** to the code of this task"),
 ("65 were refused by at least one test and 2 were refused by no test", "67 were refused by at least one test and 2 were refused by no test"),
])
