import sys, json, contextlib, io
sys.path.insert(0, '.')
from common import *
from pathlib import Path
TR = Path('../../../sandbox2/analyst-iv-diagnose/tests/replays').resolve()
paths = variant('base')

def translated(rp, roles, name):
    code, err, md, js = run(name + '_pre', paths, *roles)
    led = json.loads(js)['ledger']
    byloc = {}
    for e in led: byloc.setdefault(e['location'], []).append(e['id'])
    src = json.loads((TR / rp).read_text())
    miss = []
    def conv(c):
        ids = byloc.get(c, [])
        if len(ids) != 1: miss.append((c, len(ids))); return c
        return ids[0]
    src['draft'] = [{'sentences': [{**s, 'cites': [conv(c) for c in s['cites']]} for s in a['sentences']]} for a in src.get('draft', [])]
    out = Path('variants') / (name + '.replay.json')
    out.write_text(json.dumps(src))
    return out, miss

for rp in ('clean.json', 'blockers.json'):
    for roles in (('header', 'brief', 'breakdown'), ('header', 'brief', 'breakdown', 'changelog'), ('header', 'brief', 'breakdown', 'changelog', 'players')):
        name = f"replay_{rp[:-5]}_{len(roles)}"
        rfile, miss = translated(rp, roles, name)
        code, err, md, js = run(name, paths, *roles, replay=rfile)
        print('=====', name, 'exit', code, '| unresolved cites', miss[:3])
        print('   ', err.strip().replace('\n', ' / ')[:500])
        if md:
            print('    ', [l for l in md.split('\n')[:8] if l.startswith('- status') or l.startswith('- run')])
            ns = section(md, 'Not supported')
            print('     not supported:', ns[:300].replace('\n', ' / '))
            print('     headings:', [l[3:] for l in md.split('\n') if l.startswith('## ')])
