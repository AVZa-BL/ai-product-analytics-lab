import sys

p = sys.argv[1]
t = open(p, encoding='utf-8').read()
lines = t.split('\n')
i25 = next(i for i, l in enumerate(lines) if l.startswith('25. **Built by the second fix run'))
assert i25 == len(lines) - 1 or all(not x.strip() for x in lines[i25 + 1:])
assert ' (s) ' in lines[i25] and ' (t) ' not in lines[i25]

# 1. corrections of earlier items that chunk 6 made false (each text must occur exactly once)
FIXES = [
 # item 22 (j): the missing example
 ("so the contract's 165 is not reproduced and the missing one is not identified (OWNER QUESTION: the contract's own count)",
  "so the contract's 165 is not reproduced: committed contract line 30 counts four repeats where the tables hold five (F21: contract 169 - 4 - 1 + 1 = 165, tables 170 - 5 - 2 + 1 = 164), and the one real difference is the fifth repeat, D15 Pass 1 = D8 Pass 1 (owner question Q1, closed by that count)"),
 # item 23 (a): the README prints no count of tests, rows or forms
 ("The package README states 4,136 tests, 209 rows of the rules data files (74 Pass, 135 Fail), 9 battery rows, 487 forms with 9 marker variants, 164 example sentences (not the contract's 165: the one that the tables do not print as a cell is not identified), 17 word classes,",
  "The package README prints no count of tests, rule rows or forms (F19 removed 4,136, 209 with its 74 and 135, and the sections What the tests guard, Decisions and the table of stand-ins for the model); it states 164 example sentences (not the contract's 165, see owner question Q1), 17 word classes,"),
 ("24 changes, 21 refused; the three not refused are prose by design (a method written in lower case, the status sentence, the test count).",
  "23 changes, 21 refused (the change of the test count went with the count); the two not refused are prose by design (a method written in lower case, the status sentence)."),
 # item 24 (j): the p_min print
 ("gates.py (lines 422 and 761) and verify_gates.py (line 40) still print p_min with :.4f (half to even; 1/32 prints 0.0312 against the p4 entry 0.0313); it needs 31 earlier changes and is recorded in T35's Limits, not fixed.",
  "F21 checked the claim that gates.py and verify_gates.py print p_min half to even (1/32 as 0.0312): it is false, the gate line prints the text of the range.p_min entry (gates.py reads Fraction(texts[(W1, p_min)])), so 1/32 prints 0.0313 as the entry does (checked on a 33-week case with n 31); the claim, the T35 Limits bullet and owner question Q18 are withdrawn (the numbering stays)."),
 # item 24 (l): the time bound of the segment-value cap
 ("because 60 values in 20 columns still took 21.5 s;",
  "because the time bound is the door's 20 MB file limit and not the number of columns (F21: about 22 s and 0.6 GB for 60 values over 7,900 cohort days; 20 columns of 3 values took 2.4 s; the figure 21.5 s did not reproduce);"),
 # item 2: seven of the eight modules carry an origin header
 ("(derived from slice 1's plan tree, quoted whole with an origin",
  "(seven of them derived from slice 1's plan tree, quoted whole with an origin"),
 ("`readers.docx`. Every `analyst_iv.<one of these>` above reads",
  "`readers.docx` (new, no origin header). Every `analyst_iv.<one of these>` above reads"),
 # item 20 (a): retention.ages is read by the header, not a parameters entry
 ("(3.x parameters, `retention.ages`)", "(`retention.ages`, read by the header and not an entry of `parameters`)"),
 # item 11 (d): the list of rules is the plan's choice
 ("`verification.rules` still lists D1 to D19 as 9.3 prescribes;",
  "`verification.rules` still lists D1 to D19 (the plan's choice, not 9.3's: owner question Q17);"),
 # stub text of section 10: the notice follows a free-text product_action
 ("then `tables.free_text_notice()` when a kept sentence has kind `acts`;",
  "then `tables.free_text_notice()` when a kept sentence has a free-text `product_action` (the amendment of T28, The notice beside a free-text action, not every sentence of kind `acts`);"),
]
for old, new in FIXES:
    assert t.count(old) == 1, (t.count(old), old[:80])
    t = t.replace(old, new)
lines = t.split('\n')
i25 = next(i for i, l in enumerate(lines) if l.startswith('25. **Built by the second fix run'))

# 2. the new sub-item (t)
new = (
 " (t) Chunk 6 of the second fix run (F19 to F23 and FD). F19: the package README prints no count of tests, rule rows or forms and has no What the tests guard, Decisions or stand-in table (two sentences stay in Install and run); the status sentence The live run has not happened stands once; a paragraph What is sent says what reaches the API (brief and header lines, change-log text, segment names with figures, base names of files, the closed schemas, on a repair the previous answer and the problem lines), at most 400,000 characters per draft call, possibly the provider's fallback model, and that the repository holds no production, customer or employer data; the fence sentence says untrusted text reaches a prompt only inside a fenced block and that segment and metric names also appear as enum values of the output schema, where the checks bind them; the false sentence a paraphrase that uses no listed word passes is corrected (inflected and hedged forms of listed words pass, 28 of 28 tried; the code is unchanged; Q6 recommends writing the inflections out and a two-filler rule for multiword causal phrases). T37 loses the mutation of the test count. F20: T38 prints the sentence text and every stored problem line with repr (stored problem lines quote the model's words raw: 1,484 of 135,603 in a fuzz of the rule rows), refuses a reused run name with test ! -e (tee -a was left out: after the refusal it changes nothing), and names the five runs of Step 3 as the list that Step 4 reads; the ledger of the draft call is measured by the assembly (common.MEASURE_SCHEMA 3, measured.json ledger_case holds case, six_weeks and limit): about 360 entries and 70,000 characters for the case, about 85,000 for the six-week input, far below 400,000. F21: Q1 is closed by the arithmetic (status closed), Q18 is withdrawn (numbering kept; 29 live questions of the first 30 entries, 38 of 39 after FD), Q5 gains 13 of 15 passing words and the refused two, Q9 and Q10 the measured bounds (22 s and 0.6 GB; an echoed cell at most 131,072 characters, a message at most 21 cells), Q11 the true effect of a column named (total) or (crossed), Q12 the true premise (a free-text product_action under another kind is refused by D16; only kind acts with a plain action passes), Q25 the 9.1 of the contract; question statuses are now five (open, default, answered, closed, withdrawn). F22: the refinement list grows by four entries (the cuts of a ratio dimension and the reversal of the crossed cells; what rows_complete finds in a ratio or funnel table; the reversal of a ratio split; a day with no denominator in a rate series) and the entry about parameters is rewritten (20 entries counted from the built file, three names of the table are not entries; contract 5 does hold the sentence that every parameter is printed); Amendment 2 counts the modules whose first line is # Origin: (seven) and names the one without; parameters.py gets a comment; T03, T07, T15, T23, T25, T28, T33 and T34 cite committed sections exactly. F23: final.json depends_on of 23 tasks equals the set named in each task's own Depends on line, and lint_document compares the two and the Step 5 wording of T00 to T17 with the Tried on column; the Base paragraph says the plan must be committed on a branch that holds 07c17df and gives the recovery (git merge 07c17df stops with one add/add conflict in slice 1's design file; git checkout --theirs, git add, git commit; then git rm the slice 1 plan that main does not hold), tried in a throwaway worktree and not on the real branch; glossary rows Mapping, Retention words, Reference papers and Writers; T06 says its vectors were typed from planning notes and checked against the formula only, neither paper could be read. FD: owner questions Q31 to Q39 (adv, roles, kind, pp, zero, rev, closing, livefail, raw; open, built differs from recommended for Q31 to Q35, Q37 and Q38); refinement 27 (the twelve generators of planted causes: no test asserts that a retention drop offers only predicts none and break_location_by_age); the deferred findings are recorded as Limits and unverified items (T14 gates._range, T20, T29, T32 ruff format, T35, T36 dimension word, T37 false-reject count) and as a subsection of the not-verified part that lists three wordings of the committed contract (lines 435, 256, 168) that the plan leaves as they are. Nothing of the committed contract or design is changed; the committed contract lines 424 and 441 (every form written out) stay contradicted by the closed lists, and committed design line 235 (the Decisions table moves to the README) is contradicted by the cut of that section."
)
lines[i25] = lines[i25] + new
open(p, 'w', encoding='utf-8').write('\n'.join(lines))
print('ok', len(open(p, encoding='utf-8').read()))
