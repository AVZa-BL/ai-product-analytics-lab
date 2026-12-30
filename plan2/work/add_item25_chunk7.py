import sys
p = sys.argv[1]
t = open(p, encoding='utf-8').read()
lines = t.split('\n')
i25 = next(i for i, l in enumerate(lines) if l.startswith('25. **Built by the second fix run'))
assert i25 == len(lines) - 1 or all(not x.strip() for x in lines[i25 + 1:])
assert ' (t) ' in lines[i25] and ' (u) ' not in lines[i25]
new = (
 " (u) Totals and tallies (F24, the last group). The running tallies of the contract's example sentences are gone from the sections of T19 to T36 (Step 4 and Limits); the total is stated once, in T36 Limits (164, all but three are rows of the data files by text and verdict; the three are the D10 Pass and Fail whose rows end at D1 and a D13 Fail with the installs clause, which tests written in code try) and in the README. The chain by era (4 at T18, 18, 39, 46, 56, 64 at T23 to T26, 75, 82, 93, 98, 111, 132, 161 at T36, plus the 3 tried in code = 164) was reproduced by work/fixd-F24/era_count.py as matches of text and verdict against the latest quote of each task, not by a run of the tests at each task; it is the record of examples_passing of T18 to T37 and is not printed. The cut line is 64 (design step 4's 66 minus the two sentences the refinement names, D2 and the last D16 free-text Fail), and refinements() raises when the record of T25 says another number. The Index cells of T02 (96) and T09 (75) equal their Step 1 sentences; T02 Step 5 now says what 71 counts (71 distinct refusing tests, 68 of them the only test that refuses one of the changes). Q1 answers Count 164 and names the four committed statements of 165 (contract 1, design 11, design 12 step 4, design 15), built by a scan of the committed files that raises if the places differ. No row flag was added to the rules data files: rows do not map one to one to records (7 rows of retention_figures.json serve 13 records, 3 records have no row). Not changed: the unprinted fields of final.json (assertions, demo and writer_notes of T19 to T37 still hold the tallies and totals of their own time, for example T36 demo 4,136 tests), and T18 and T22, which say of the contract's 165 about their own rows (true increments)."
)
lines[i25] = lines[i25] + new
open(p, 'w', encoding='utf-8').write('\n'.join(lines))
print('ok', len(t), '->', len('\n'.join(lines)))
