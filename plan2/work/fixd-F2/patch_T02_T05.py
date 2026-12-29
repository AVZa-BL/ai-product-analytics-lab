import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixd-F2/tools")
import secpatch as sp

S = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sections/"

# ---- T02: tests/test_reader_table.py loses its cap test
sp.swap_to_sandbox(S + "T02.md", "tests/test_reader_table.py")
sp.replace_text(S + "T02.md", "The five files collect 7, 6, 16, 18 and 25 tests", "The five files collect 7, 6, 16, 17 and 25 tests")
sp.replace_text(
    S + "T02.md",
    "| `test_a_file_with_many_bad_rows_lists_twenty_of_them` | Twenty-five rows of the wrong width give one refusal that counts all of them and quotes the first, and `InputError.problems` keeps twenty, the first and the last of the twenty checked. | A refusal that lists every bad row of a large file, one that stops counting at twenty, or one that is a row off. |\n",
    "",
)
sp.replace_text(
    S + "T02.md",
    "- None of the contract's 165 example sentences and none of its 9 battery rows can pass yet: the door reads the files, and nothing yet uses what it reads.\n",
    "- The cap of twenty problems that the table reader keeps (a file of 25 rows of the wrong width gives one refusal that counts all 25, quotes the first and lists twenty) is tried by no test of this task: one test of T33, `tests/test_reader_cap.py`, tries it for this reader and for each reader of the later tasks, once the last of them exists.\n"
    "- None of the contract's 165 example sentences and none of its 9 battery rows can pass yet: the door reads the files, and nothing yet uses what it reads.\n",
)

# ---- T05: tests/test_breakdown.py loses its cap test
sp.swap_to_sandbox(S + "T05.md", "tests/test_breakdown.py")
sp.replace_text(S + "T05.md", "The two files hold 16 tests and 79 rows", "The two files hold 15 tests and 78 rows")
sp.replace_text(
    S + "T05.md",
    "| `test_only_the_first_twenty_problems_are_kept` | 25 bad cells: the count is 25 and the error keeps the first 20 problems, rows 2 to 21. | A cap that is one too many or too few, or a count that stops at the cap. |\n",
    "",
)
sp.replace_text(
    S + "T05.md",
    "- None of the contract's 165 example sentences and none of its 9 battery rows can pass yet: nothing yet prints a check or reads a table for a report.\n",
    "- The cap of twenty problems that `read_breakdown` keeps (a table of 25 bad cells gives one refusal that counts 25, quotes the first and lists twenty) is tried by no test of this task: one test of T33, `tests/test_reader_cap.py`, tries it for this reader and for each reader of the later tasks, once the last of them exists.\n"
    "- None of the contract's 165 example sentences and none of its 9 battery rows can pass yet: nothing yet prints a check or reads a table for a report.\n",
)
