import sys
path = sys.argv[1]
t = open(path, encoding="utf-8").read()

def once(old, new):
    global t
    assert t.count(old) == 1, old[:80]
    t = t.replace(old, new)

once("what stands in for the model in the tests, what the tests guard and what is not verified;",
     "what stands in for the model in the tests, what a live run sends to the provider and what is not verified;")
once("This task adds no test file: a test that read the counts or the status of a README would only repeat its prose, and nothing in the lists below can be guarded by one that is not a check of the list against its source.",
     "This task adds no test file: a test that read the status of a README would only repeat its prose, and nothing in the lists below can be guarded by one that is not a check of the list against its source. The README prints no count of tests, of rule rows or of forms, because nothing reads such a number and it goes stale with the next test; `tests/test_completeness.py` pins the rows and the forms.")
once("The section of the README under `## Named and never computed`, up to the next heading, is searched",
     "The section of the README under `## Named and never computed`, up to the next heading or the end of the file, is searched")
once("then how to install beside slice 1 and run, the flag, the file and the exit code of each input role, what the report holds, what stands in for the model in each test file, what the tests guard, what is not verified, the limits, the imported names, the methods that are named and never computed, and the decisions of the owner as a table that stands alone.",
     "then how to install beside slice 1 and run (with what stands in for the model in the tests and what a live run sends to the provider: the paragraphs of the brief and the lines of the header, the text of the change log, the segment names and their figures, the closed schemas, and on a repair the previous answer and the problem lines, with the warning not to use it on files that may not be sent there), the flag, the file and the exit code of each input role, what the report holds, what is not verified, the limits, the imported names and the methods that are named and never computed.")
once("and the 15 methods stand as bullets under `## Named and never computed`, which ends at the next heading.",
     "and the 15 methods stand as bullets under `## Named and never computed`, the last section, which runs to the end of the file.")
once("Three changes are refused by no check. A method written in lower case (`holm and benjamini-hochberg`) still counts as named, on purpose: check 2 compares without regard to case. A status that says the live run happened, and a wrong count of tests, are read by no check: a test that matched that prose would only repeat the README, and the status is the sentence that a reader must read.",
     "Two changes are refused by no check. A method written in lower case (`holm and benjamini-hochberg`) still counts as named, on purpose: check 2 compares without regard to case. A status that says the live run happened is read by no check: a test that matched that prose would only repeat the README, and the status is the sentence that a reader must read.")
once("- Only three lists of the README are read by a check. Its counts (4,136 tests, 209 rows, 487 forms), its flags, its exit codes and its descriptions of the report are written from the code and the tests as they stand and are not compared with them; the counts of rows and forms are pinned by `tests/test_completeness.py`, the README's copy of them is not.",
     "- Only three lists of the README are read by a check. Its flags, its exit codes, its descriptions of the report and its account of what a live run sends to the provider are written from the code as it stands and are not compared with it. It prints no count of tests, rule rows or forms; `tests/test_completeness.py` pins the rows and the forms.")
open(path, "w", encoding="utf-8").write(t)
