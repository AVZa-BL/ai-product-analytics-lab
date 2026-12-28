import json, sys, copy
sys.path.insert(0, '.')
from tests import rules_harness as h
ex = json.load(open('/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground/oracle-reuse/data/examples.json'))
keys = h.ROW_KEYS
def row(i, **over):
    r = {k: ex[i-1][k] for k in keys}
    r.update(over)
    return r
base155 = row(155)
cands = {
 '130 P2': row(130), '132 P4': row(132), '133 instr': row(133), '135 prod': row(135), '136 rel': row(136),
 '155 order pass noretention': base155,
 '155 no prior (cond7)': row(155, ok=False, why='D16 condition 7', prior=[]),
 '155 split_by': row(155, ok=False, why='D16 condition 7', prior=[['investigate','acquisition','split_by platform','platform=iOS']]),
 '155 android': row(155, ok=False, why='D16 condition 7', prior=[['investigate','acquisition','read_source acquisition_calendar','platform=Android']]),
 '155 dropped': row(155, ok=False, why='D16 condition 7', prior=[['investigate','acquisition','read_source acquisition_calendar','platform=iOS','dropped']]),
 '155 no gate.state': row(155, ok=False, why='D16 the event\'s gate entry is not cited', cites=[c for c in base155['cites'] if 'stat="state"' not in c or not c.startswith('gate')]),
 '155 20pct': row(155, ok=False, why='D16 expect figure', text=base155['text'].replace('10%','20%')),
 '155 no log may be incomplete': row(155, ok=False, why='D16 condition 5', text=base155['text'].replace('the log may be incomplete; ','')),
}
fx = h.fixture('noretention')
print('events:', [(g.ev, g.state, g.open) for g in fx.gates.events])
for name, r in cands.items():
    try:
        probs = h.run(r)
        print(name, '->', h.refusal(r, probs) or 'MET', '|', [f'{p.code} {p.message}'[:90] for p in probs])
    except Exception as e:
        print(name, 'ERROR', type(e).__name__, str(e)[:200])
