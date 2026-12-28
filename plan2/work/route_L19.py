import json
P = 'final.json'
d = json.load(open(P, encoding='utf-8'))
T = {t['id']: t for t in d['tasks']}
DIAG = 'analyst-iv-diagnose/src/analyst_iv_diagnose/diagnose.py'
TEND = 'analyst-iv-diagnose/tests/test_end_to_end.py'
GATES = 'analyst-iv-diagnose/src/analyst_iv_diagnose/verify_gates.py'

t = T['T28']
old = 'so diagnose.py is not edited.'
assert old in t['writer_notes']
if 'its final-text check is (next sentence)' not in t['writer_notes']:
    t['writer_notes'] = t['writer_notes'].replace(old, 'so the ledger code of diagnose.py is not edited; its final-text check is (next sentence).', 1)
    t['writer_notes'] += ' diagnose.py (+6): run_diagnosis builds must_hold from the blocker lines only (T25); when any kept sentence has kind `acts`, add tables.free_text_notice() to must_hold, so that a rendered text that lost the notice is a bug (exit 3, contract 4.4 and D17), with one pipeline test in tests/test_end_to_end.py (a kept free-text action whose notice is removed from the rendered text ends in exit 3; the notice present ends in 0). (From the review of the cut line, finding pipeline R1-01.)'
for p in (DIAG, TEND):
    if p not in t['modifies_existing']:
        t['modifies_existing'].append(p)

t = T['T29']
if 'From the review of the cut line, finding pipeline R1-02' not in t['writer_notes']:
    t['writer_notes'] += ' Decide in this task where conditions 5 and 7 live, and write the decision in your section: check_reasons re-runs on the kept set at every round of run_draft (verify(kept)), so a condition that fails on a sentence and names that sentence as its place makes the sentence drop and the loop repeat by itself. If conditions 5 and 7 are written there, then verify_reasons.conditions_on_kept_set (a stub returning () since T23; run_draft calls it every round) has no work: delete it, its call in verify.py and run_draft, and the fake-based test of T25, and say so under cuts. Only a condition that no single sentence can carry (a property of the set) goes into conditions_on_kept_set. Either way add one run_draft test of the real cascade: dropping an investigate sentence drops the dependent action. (From the review of the cut line, finding pipeline R1-02.)'

t = T['T36']
if 'finding rules R1-12' not in t['writer_notes']:
    t['writer_notes'] += ' D19 and D8 disagree inside the contract: the D19 Pass sentence (#71 or #107: "... 3 of 7 looks exceeded") cites looks.k and looks.m of the declared series and no range entry, whereas verify_gates (T20/T23) refuses the phrase "K of M looks exceeded" without a range entry of the declared series cited (message "D8 range phrase form ... needs an entry of the range family"). Decision (the lead, default): the looks phrase is allowed when the sentence cites looks.k and looks.m of the declared series, with no range entry; change verify_gates.py accordingly (it joins modifies_existing) and add the D19 Pass row. Record the change under contract_changes. (From the review of the cut line, finding rules R1-12.)'
if GATES not in t['modifies_existing']:
    t['modifies_existing'].append(GATES)

s = json.dumps(d, indent=1, ensure_ascii=False)
open(P, 'w', encoding='utf-8').write(s)
print('written', len(s))
