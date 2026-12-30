import json

P = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/"
mut_path = P + "work/T37/mutations.json"
res_path = P + "status/T37.result.json"

mut = json.load(open(mut_path, encoding="utf-8"))
gone = [m for m in mut if m["change"].startswith("README.md: change the count of tests in the status line")]
assert len(gone) == 1
mut = [m for m in mut if m is not gone[0]]
assert len(mut) == 23 and sum(m["caught"] for m in mut) == 21

res = json.load(open(res_path, encoding="utf-8"))
assert res["mutations"][:23] == mut
res["mutations"] = mut


def swap(lst, i, old, new):
    assert lst[i].count(old) == 1, (i, old[:60])
    lst[i] = lst[i].replace(old, new)


cuts, unv, notes = res["cuts"], res["unverified"], res["notes_for_later_tasks"]
swap(cuts, 0, "a test that matched the README's counts or status would only repeat its prose. Evidence: each check is refused by the mutations (21 of 24 entries), and the three it misses are prose.",
     "a test that matched the README's status would only repeat its prose. Evidence: each check is refused by the mutations (21 of 23 entries), and the two it misses are prose.")
assert cuts[1].startswith("No check of the README's other claims (counts, flags, exit codes, report sections)")
cuts[1] = ("No check of the README's other claims (flags, exit codes, report sections, what a live run sends): they are read from the code once; a check would "
           "restate them. Evidence: the full suite still passes with the README present, and the demo of the README ran as written (exit 0).")
cuts.append("The README's counts of tests, rule rows and forms, its table of the test files ('What the tests guard'), its second table of the test files ('How the tests "
            "stand in for the model') and its table of the owner's decisions were cut: nothing is missed without them. Evidence: the counts were wrong (4,136 tests against "
            "4,481 collected; 209 rows against the 263 that tests/test_completeness.py pins), the table of the test files already listed a file that is gone "
            "(test_gate_seeds_retention) and left out one that exists (test_reader_cap), and the three checks refuse the same 21 of 23 changes on the shorter README. "
            "What stays: the two sentences on what stands in for the model (no test calls a model, a guard in tests/conftest.py) and on what tests/test_completeness.py pins, "
            "now in 'Install and run'.")
swap(unv, 1, "The README's counts, flags, exit codes and descriptions of the report are written from the code and tests as read once;",
     "The README's flags, exit codes, descriptions of the report and account of what a live run sends are written from the code as read once;")
unv.append("What a live run sends was read from the requests that the code builds (the premise, the draft, the repair block and slice 1's proposer) and measured once on the "
           "synthetic case (353 entries, 69,008 characters of ledger); no check compares the README with the code, and what the provider does after a safety decline is "
           "taken from the comment of slice 1's proposer, not tried.")
assert notes[1].startswith("The README states 4,136 tests")
notes[1] = ("The README states 164 example sentences, 17 word classes, 21 header keys, exit codes 0 to 5, at most 30 events, a 20 MB cap, at most 6 propose() calls and at "
            "most 400,000 characters of ledger for a draft call: if a later task changes any of them, the README's text must be changed with it; nothing reads those numbers. "
            "It prints no count of tests, rule rows or forms.")
swap(notes, 2, "check 2 reads the section under '## Named and never computed' up to the next '## ' heading.",
     "check 2 reads the section under '## Named and never computed' up to the next '## ' heading or the end of the file (it is the last section).")
swap(notes, 4, "and the README's Status paragraph and 'What is not verified' must change only if that run is made and reported.",
     "and the README's Status paragraph (the one place that says the live run has not happened) and the bullet on the rates in 'What is not verified' must change only if that run is made and reported.")

for path, obj in ((mut_path, mut), (res_path, res)):
    open(path, "w", encoding="utf-8").write(json.dumps(obj, indent=1, ensure_ascii=False))
print("ok", len(mut), len(res["cuts"]), len(res["unverified"]))
