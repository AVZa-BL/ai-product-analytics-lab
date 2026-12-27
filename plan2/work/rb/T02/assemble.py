import json

old = json.load(open("old-mutations.json"))
res = json.load(open("results.json"))
assert len(old) == 134

# old entries that mutate the scan, the headers, slice 1's files or the byte-identity of support modules,
# or a text with no effect at run time that only the scan could see, and the entries about kept
# definitions, which are run again below because the scan was one of the tests that ran against them
drop = set(range(41, 54)) | {118} | set(range(120, 134))
rerun = set(range(32, 41)) | set(range(107, 115)) | {119}
assert not drop & rerun
kept = [c for i, c in enumerate(old) if i not in drop and i not in rerun]

R = {
 "errors: InputError is an Exception and not a ValueError": "a gap, a small one: every test catches the error as InputError, so its base class is not observed.",
 "errors: `problems` is a positional parameter, not keyword-only": "equivalent for the tests: the one caller passes `problems` by keyword, so the mark guards a call that is not made.",
 "errors: the problems are kept as a list, not a tuple": "a gap: the tests read the length and two items of `problems`, not its type.",
 "errors: an error given no problems lists one": "a gap: no test reads `problems` of an error that was raised without any.",
 "vocab: the trust levels are in another order": "a gap: the order (lowest to highest trust) is read by no module of this task.",
 "vocab: percentile and basis_points are units of an entry": "a gap: no row of this task gives a fact one of the two units that a sentence may use and an entry may not.",
 "vocab: the type of a trust level drops computed (no effect at run time)": "equivalent: a type alias has no effect at run time, and no type checker is in the gate.",
 "ledger: a fact is not frozen": "a gap: no test assigns to a fact.",
 "ledger: a fact is not keyword-only": "a gap: every test and every reader builds a fact by keyword.",
 "ledger: the entries of a ledger are kept as a list": "a gap: the tests compare the entries of two ledgers with `==` and read them by position, not their type.",
 "Word reader: the text part is read up to the cap plus 10 million bytes": "equivalent under the test, which lowers `MAX_PART` to 100 bytes: the change reads more than the cap, still sees that the part is past it and refuses it; only a part of about 20 MB tells it from the code, and the tests avoid one on purpose.",
 "Word reader: the text part is read whole, with no cap": "equivalent under the test: what the cap saves is memory, which no test observes, and the length check refuses the whole part all the same.",
 "Word reader: a text part of exactly the cap is refused": "a gap: the boundary has no row; the part of the test is 300 bytes against a cap of 100, never exactly 100.",
 "Word reader: the cap is 2,000,000 bytes": "a gap: the test lowers `MAX_PART` to 100, so the value of the module (20,000,000) is read by no test.",
 "Word reader: an unsupported compression is not refused (NotImplementedError let through)": "a gap: no test sends a zip whose compression method the standard reader does not support.",
 "Word reader: an encrypted file is not refused (RuntimeError let through)": "a gap: no test sends an encrypted zip.",
 "Word reader: a tracked move from is not looked for": "a gap: no row holds a tracked move; the rows hold an insertion and a deletion.",
 "Word reader: a tracked move to is not looked for": "a gap: no row holds a tracked move; the rows hold an insertion and a deletion.",
 "Word reader: the refusal of tracked changes leaves out the fix": "a gap: the rows match the start of the message, not the words that say what to do.",
 "Word reader: the refusal of hidden text leaves out the fix": "a gap: the rows match the start of the message, not the words that say what to do.",
 "Word reader: the text of a paragraph is not cleaned": "a gap: no Word file of the tests holds a control, invisible or no-break character.",
 "Word reader: the runs of a paragraph are joined with a space": "a gap: every paragraph of the tests is one run, and Word splits a paragraph into runs at each change of format, so this is the gap most likely to matter.",
 "Word reader: the paragraphs of a cell are joined without a line break": "a gap: no cell of the tests holds two paragraphs.",
 "Word reader: a document with no body is read as a body": "a gap: no test sends a file with no body; the change turns the refusal `has no text` into a TypeError.",
 "Word reader: a fact has a label": "a gap: the rows of the Word reader read the file, the trust and the value of a fact, not its label.",
 "table reader: the tab is no delimiter": "a gap: the tab entry has no row of its own, and the semicolon row shows the check but not this entry; the scan that held `_DELIMITERS` to slice 1's is gone.",
 "table reader: the pipe is no delimiter": "a gap: the pipe entry has no row of its own, and the semicolon row shows the check but not this entry; the scan that held `_DELIMITERS` to slice 1's is gone.",
 "table reader: a delimiter in a header of several columns is refused": "a gap: no header of the tests has a first column whose name holds a semicolon, a tab or a pipe, so the condition that only a one-column header is judged is read by no row.",
 "door: a less-than sign is allowed in a name": "a gap: no row has a name with a less-than sign; the quote row shows the set, not each of its members; the scan that held `_FORGEABLE` to slice 1's is gone.",
 "door: a greater-than sign is allowed in a name": "a gap: no row has a name with a greater-than sign; the quote row shows the set, not each of its members; the scan that held `_FORGEABLE` to slice 1's is gone.",
 "door: a backslash is allowed in a name": "a gap: no row has a file name with a backslash (a folder named with one is read); the quote row shows the set, not each of its members; the scan that held `_FORGEABLE` to slice 1's is gone.",
}
new = []
for r in res:
    if r["caught"]:
        new.append({"change": r["change"], "caught_by": r["caught_by"], "caught": True})
    else:
        new.append({"change": r["change"], "caught_by": R.pop(r["change"]), "caught": False})
assert not R, R
merged = kept + new
json.dump(merged, open("new-mutations.json", "w"), indent=1)
print(len(old), "old;", len(kept), "kept;", len(new), "new;", len(merged), "in all;", sum(1 for c in merged if not c["caught"]), "refused by no test")
