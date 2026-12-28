from vcommon import *
import json
log_header = 'start,end,kind,scope,rollout_share,text\n'
def one(tag, row):
    paths = variant(tag, changelog=log_header + row + '\n')
    code, err, md, js = run(tag, paths, 'header','brief','breakdown','changelog')
    print('=====', tag, 'exit', code, err.strip()[:120].replace(str(RUNS),'<runs>'))
    for e in json.loads(js)['ledger']:
        loc = e['location']
        if loc.startswith('relation|') and any(s in loc for s in ('scope_share','scope_moved','onset_series')):
            k = loc.split('|stat=')[1]
            print('  relation', e['id'], k, repr(e['text']), 'withheld' if e['withheld'] else '')
    for l in md.split('\n'):
        if 'ev1' in l and ('gate' in l.lower() or 'scope' in l.lower()):
            print('  MD:', l[:300])
for tag,row in [('typo_value','2026-11-19,,release,platform=ios,,iOS 3.4: new tutorial'),
                ('good_value','2026-11-19,,release,platform=iOS,,iOS 3.4: new tutorial'),
                ('unknown_dim','2026-11-19,,release,region=EU,,iOS 3.4: new tutorial'),
                ('nonexistent_value','2026-11-19,,release,platform=Windows,,iOS 3.4: new tutorial')]:
    one(tag,row)
