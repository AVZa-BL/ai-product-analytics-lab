import json, re, sys
from pathlib import Path
P2 = Path(sys.argv[1])

# ---------- final.json ----------
t = (P2/'final.json').read_text(encoding='utf-8')
d = json.loads(t)
assert json.dumps(d, indent=1, ensure_ascii=False) == t, 'final.json round trip'
by = {x['id']: x for x in d['tasks']}
SRC = 'analyst-iv-diagnose/src/analyst_iv_diagnose/'
t30 = by['T30']
assert 'T29' not in t30['depends_on']
t30['depends_on'] = sorted(set(t30['depends_on'] + ['T29']), key=lambda s: int(s[1:]))
for f in ('verify_reasons.py', 'verify_gates.py'):
    assert SRC + f not in t30['modifies_existing']
    t30['modifies_existing'].append(SRC + f)
new_data = 'analyst-iv-diagnose/tests/data/forms/act_marker_variants.json'
assert new_data not in t30['test_files']
t30['test_files'].append(new_data)
old = 'This task shares a layer with the reasons task: their files are disjoint.'
assert t30['risk_note'].count(old) == 1
t30['risk_note'] = t30['risk_note'].replace(old,
    'This task shares a layer with the reasons task (T29). After the review of T26 to T32 it also quotes verify_reasons.py and verify_gates.py after T29\'s quote, so that a free-text action\'s later clauses, its lag frame and a reason\'s frame are read by the same helpers as the claims check (verify_binding.lag_frame, INSTALLS, BEFORE_ONSET).')

def sub(task, old, new):
    w = by[task]['writer_notes']
    assert w.count(old) == 1, (task, old[:50], w.count(old))
    by[task]['writer_notes'] = w.replace(old, new)

sub('T34', 'events.py (+20): relations(..., installs=...) now fills installs_lag = onset minus installs_onset (days, positive when installs fell first) for an event whose scope has an installs_onset that is a date and whose own onset is a date; ev5 on set C: 0. ',
    'events.py: no change is expected, because T26 built `relations(..., installs=...)` and `installs_lag` (onset minus installs_onset, in days, positive when installs fell first; CONTRACT.md 14 item 12 (b)). This task supplies the installs: in `diagnose._with_log`, the call `relations(events, computed.windows, computed.additive, onsets)` gets `installs={series: OnsetResult of the installs\' daily cohort sizes}` keyed `all` and `dimension=value` like `onsets` (only the series that an event\'s scope names); ev5 on set C: installs_lag 0. ')
sub('T34', '(the premise task completes the reading)',
    '(`premise._other_metric`, built by T17, already reads them, so `other_metric_agrees` is computed from this task on: `diagnose._read_premise` passes the retention table\'s metric name and its change in points in place of its two `None`s; T35 tests the reading on the case and writes no code for it)')
sub('T35', 'premise.py (+10): other_metric_agrees is computed (`yes: the brief says down; the computed change in D1 retention of installs is negative`, `no: ...`, else not_computable) when the quote names the retention metric (its name, or the words before `of`, as whole words, ignoring case); the pipeline task already passes retention_metric and retention_change_pp. ',
    'premise.py: no new code is expected. T17 built `_other_metric` (`yes: the brief says down; the computed change in D1 retention of installs is negative`, `no: ...`, else not_computable, when the quote names the retention metric: its name, or the words before `of`, as whole words, ignoring case) and T34 passes `retention_metric` and `retention_change_pp` in `diagnose._read_premise`; this task adds the case\'s reading as a test and changes premise.py only if that test finds a gap. ')
out = json.dumps(d, indent=1, ensure_ascii=False)
(P2/'final.json').write_text(out, encoding='utf-8')
print('final.json written', len(out))

# ---------- relay.md: regenerate the blocks of T26, T28, T29, T30, T32 from their results ----------
text = (P2/'work/relay.md').read_text(encoding='utf-8')
def block(tid):
    r = json.loads((P2/f'status/{tid}.result.json').read_text(encoding='utf-8'))
    b = f"## From {tid}\n"
    b += f"({r['title']}; {r['collected_tests']} tests; contract changes: {len(r['contract_changes'])})\n"
    for key, label in (("notes_for_later_tasks", "For later tasks"), ("deviations_from_task", "Where it differs from its task entry"), ("contract_changes", "Contract changes")):
        items = r.get(key) or []
        if items:
            b += f"\n{label}:\n" + "".join(f"- {i if isinstance(i, str) else json.dumps(i, ensure_ascii=False)}\n" for i in items)
    return b
for tid in ['T26', 'T28', 'T29', 'T30', 'T32']:
    m = re.search(rf"\n## From {tid}\n(.*?)(?=\n## |\Z)", text, re.S)
    assert m
    old = "## From " + tid + "\n" + m.group(1)
    tail = old[len(old.rstrip('\n')):]
    text = text.replace(old, block(tid).rstrip('\n') + tail, 1)
lead = """
## From the lead (after the fix run of the review of T26 to T32, 2026-12-28)
- T34, installs: `events.relations(..., installs=...)` and `installs_lag` exist since T26 (CONTRACT.md 14 item 12 (b)); `events.py` needs no change. The call site is `diagnose._with_log`, in the line `related = relations(events, computed.windows, computed.additive, onsets)`: pass `installs={series: OnsetResult of the installs' daily cohort sizes}` there, keyed `all` and `dimension=value` as `onsets` is.
- T34, premise: `premise._other_metric` is built (T17); `diagnose._read_premise` passes `retention_metric=None` and `retention_change_pp=None` until T34 passes the retention table's metric name and its change in points. T34 passes them; T35 only tests the reading on the case (no new code in `premise.py` unless a test finds a gap).
- T34 and T35, a statement added to an action (the installs figures, the retention contrast): `verify_reasons._statements` reads every clause after the first of a free-text action and of a typed test in its whole shape; add the new statement's shape there and a row to `tests/data/rules/frames.json`.
- T33 to T38: `quality.run_checks` gives `_players_tie_out` the three windows; a day of the before, base or current window that the players file lacks fails the tie-out when the breakdown counts players in that period. Build windows with the real three windows.
- A stat that can be blank (no text) must be decided for `computed_table._SHARES`, which now holds three pairs: split `share_of_change`, relation `scope_share` and lifecycle `new_change_pct`.
- A hand-built ledger that gives an event's fit a published `scope_share` must give `scope_moved` `yes` as well, or the fit reads `cannot_say` for `same sign`; a ledger for the fit of new players must hold `new` and `new_previous` beside `new_change_pct`.
- A typed `run_check` meant to be accepted holds the segment's value in its scope (`new iOS players`) and an `expect` with the sentence's metric and segment and the relation of its check; the check must be a key of `CAUSE_TABLE[cause kind].product_checks`.
- No reason may write `precedes the onset of` or `is dated on the onset day of` (D15 `frame in a reason`); the installs clause of a later row that writes `iOS installs` is the whole `verify_binding.INSTALLS` statement.
- `T27.md` and `T28.md` quote the test and source files of their own tasks and are patched by exact string when a later fix changes a file they quote; do not re-expand `T27.tpl.md` or `T28.tpl.md` (839 and 331 lines of later-era text would enter the frozen quotes).
"""
assert '## From the lead (after the fix run of the review of T26 to T32' not in text
text = text.rstrip('\n') + '\n' + lead
(P2/'work/relay.md').write_text(text, encoding='utf-8')
print('relay.md written')
