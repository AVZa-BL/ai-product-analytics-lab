import json, sys
P = 'final.json'
raw = open(P, encoding='utf-8').read()
t = json.loads(raw)
assert json.dumps(t, indent=1, ensure_ascii=False) == raw, 'round trip differs'
tasks = {k['id']: k for k in t['tasks']}
P_ = 'analyst-iv-diagnose/'

def sub(tid, key, old, new, idx=None):
    x = tasks[tid]
    if idx is None:
        s = x[key]
        assert s.count(old) == 1, (tid, key, old[:60], s.count(old))
        x[key] = s.replace(old, new)
    else:
        s = x[key][idx]
        assert s.count(old) == 1, (tid, key, idx, old[:60], s.count(old))
        x[key][idx] = s.replace(old, new)

def drop(tid, key, item):
    assert tasks[tid][key].count(item) == 1, (tid, key, item)
    tasks[tid][key].remove(item)

def add(tid, key, items):
    for it in items:
        assert it not in tasks[tid][key], (tid, key, it)
        tasks[tid][key].append(it)

# F1
sub('T04', 'writer_notes', ', weekday_counts, earlier_windows(windows, n), PeriodError', ', PeriodError')
sub('T15', 'writer_notes', 'FIT_STATES (fits, `same sign, size not read`, does_not_fit, cannot_say), ', '')
sub('T22', 'writer_notes', 'check_binding(report, ledger, closed) and KIND_RULES (what each of the five claim kinds (describes, accounts, coincides, hypothesis, acts) must cite: contract 8.3): D5', 'check_binding(report, ledger, closed): D5')
sub('T26', 'writer_notes', ', candidates, coverage, evidence_level. L = 14', ', candidates, coverage. L = 14')
sub('T26', 'behaviours_guarded', '[10] coverage dates and evidence_level;', '[6] coverage dates;', idx=3)
sub('T27', 'writer_notes', 'printed with its evidence level from events.evidence_level and the chance count', 'printed with its evidence level (tables._evidence_level) and the chance count')
sub('T28', 'writer_notes', 'Condition, CONDITION_TEXTS (the seven conditions of 9.4), EventGate', 'Condition, EventGate')
# F2
drop('T16', 'test_files', P_ + 'tests/schemas.py')
sub('T16', 'assertions', 'The draft schema built for the case passes the API-subset checker of tests/schemas.py (3,104 bytes, 14 properties) and the three negative controls are refused',
    'The draft schema built for the case has 14 properties and equals the expected schema, whole (that the provider accepts it is checked only by the first call of T38)', idx=1)
sub('T16', 'demo', 'the draft schema passes the API subset (3,104 bytes) and the negative controls are refused.', 'the draft schema of the case equals the expected one, whole.')
sub('T16', 'risk_note', " schemas.py is a whole file block kept whole (origin line, no hash) from slice 1's plan tree.", '')
sub('T16', 'behaviours_guarded', '[6] the schema subset: the draft schema passes, the negative controls are refused; the prompt holds the fenced data',
    '[4] the draft schema of the case equals the expected one, whole; the request is the fenced ledger and the prompt holds the limits that code checks; missed otherwise: a text that a file wrote outside a fence', idx=2)
w = tasks['T16']['writer_notes']
a = w.index('tests/schemas.py: a whole file block (51 lines)')
b = w.index('Departs from the module table in nothing')
tasks['T16']['writer_notes'] = w[:a] + "The schema test compares the draft schema of the case with the expected one, whole; there is no subset checker, so that the provider accepts the two closed schemas (this one and the premise schema of T17) is checked only by the first call of T38. " + w[b:]
drop('T17', 'depends_on', 'T16')
add('T33', 'test_files', [P_ + 'tests/test_reader_cap.py'])
add('T33', 'depends_on', ['T31'])
drop('T35', 'test_files', P_ + 'tests/test_gate_seeds_retention.py')
add('T35', 'modifies_existing', [P_ + 'tests/test_gate_seeds.py'])
sub('T35', 'writer_notes', 'tests/test_gate_seeds_retention.py: ONE parametrized test over seeds 44, 1, 2 on the two-week table asserting the ORDER rule only',
    'tests/test_gate_seeds.py (made by T29): its one parametrized test gets the rows for seeds 44, 1, 2 on the two-week table, asserting the ORDER rule only')
add('T36', 'modifies_existing', [P_ + 'src/analyst_iv_diagnose/verify_reasons.py', P_ + 'tests/data/rules/reasons.json',
    P_ + 'tests/test_computed_table.py', P_ + 'tests/test_tables.py', P_ + 'tests/test_draft.py', P_ + 'tests/test_gate_actions.py'])
out = json.dumps(t, indent=1, ensure_ascii=False)
assert json.loads(out) == t
open(P, 'w', encoding='utf-8').write(out)
print('final.json written', len(raw), '->', len(out))
