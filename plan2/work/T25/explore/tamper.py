import sys, inspect, json
sys.path.insert(0, '.')
from dataclasses import replace
from tests.test_end_to_end import case_run, answer_text
from tests.rules_harness import checks, id_of
from analyst_iv_diagnose import draft
run = case_run()
report = draft.parse_report(answer_text("clean"), run.closed)
def verify(report):
    avail = {"report": report, "ledger": run.ledger, "closed": run.closed, "gates": run.gates}
    out = list(draft.check_sizes(report))
    for n, c in checks():
        out += c(**{k: avail[k] for k in inspect.signature(c).parameters})
    return out
print('base', verify(report))
def edit(i, **kw):
    ss = list(report.sentences)
    ss[i-1] = replace(ss[i-1], **kw)
    return draft.DraftReport(sentences=tuple(ss))
for s in report.sentences: print(s.id, s.section, s.kind, s.text[:60])
tries = {
 'q1': edit(10, text="The fall is concentrated in iOS, which holds a small part of the net change, 107.5%."),
 'q2': edit(10, text="The fall is concentrated in iOS, which holds half of the net change, 107.5%."),
 'q3': edit(10, text="The fall is concentrated in iOS, which holds only 107.5% of the net change."),
 'q4': edit(11, text="iOS is the only platform that fell, and holds most of the base."),
 'q5': edit(8, text="iOS accounts for a minority of the -7.99% change."),
 'q6': edit(8, text="iOS accounts for a minority of the -7.99% change, -8.59 pp."),
 'q7': edit(10, text="The fall is concentrated in iOS, which holds 107.5% of the net change and 71.2% of the base."),
 'q8': edit(10, text="The fall is concentrated in iOS, which holds 107.5% of the players."),
 'q9': edit(10, text="The fall is spread across platforms, iOS holds 107.5% of the net change."),
}
for k, r in tries.items():
    print('---', k)
    for p in verify(r): print('  ', p.where, p.code, p.message[:170])
