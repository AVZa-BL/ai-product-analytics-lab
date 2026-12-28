import sys, json
sys.path.insert(0, '.')
from common import *
H = "start,end,kind,scope,rollout_share,text\n"
for name, scope in (('lower_ios', 'platform=ios'), ('combo', 'platform=iOS;country=US'), ('web', 'platform=Web')):
    paths = variant('sc_' + name, changelog=H + f'2026-11-19,,release,{scope},,iOS 3.4: new tutorial\n')
    code, err, md, js = run('sc_' + name, paths, 'header', 'brief', 'breakdown', 'changelog')
    print('=====', name, scope, 'exit', code)
    for e in json.loads(js)['ledger']:
        if e['location'].startswith('relation') and any(k in e['location'] for k in ('onset_series', 'scope_share"', 'scope_moved', 'scope_share_base')):
            print('   ', e['location'].split('|', 3)[3] if e['location'].count('|') >= 3 else e['location'], '=>', repr(e['text']))
    g = [l for l in section(md, 'What coincides').split('\n') if l.startswith('  3 ') or ' gate.state ' in l]
    print('   ', g)
    nsh = [l[:200] for l in section(md, 'Not shown').split('\n') if 'scope' in l or 'onset' in l or 'log' in l[:12]]
    print('    not shown:', nsh)
    ev = [l for l in section(md, 'Mapping').split('\n') if 'event' in l]
    print('    mapping:', ev[:2])
