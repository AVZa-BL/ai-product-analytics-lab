import sys, json
sys.path.insert(0, '.')
from common import *
from pathlib import Path
from analyst_iv.proposers import ReplayProposer
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare
from analyst_iv_diagnose.premise import run_premise
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
TR = Path('../../../sandbox2/analyst-iv-diagnose/tests/replays').resolve()
paths = variant('base')

def ids_for(roles, mapping):
    req = DiagnoseRequest(paths={r: paths[r] for r in roles}, current=None, base=None, no_model=False, max_repairs=DEFAULT_MAX_REPAIRS)
    quotes, _ = run_premise(prepare(req).inputs.ledger, ReplayProposer({'mapping': mapping}), metric='Daily active players', max_repairs=DEFAULT_MAX_REPAIRS)
    led = prepare(req, quotes).ledger
    by = {}
    for e in led: by.setdefault(e.location, []).append(e.id)
    return by

for rp in ('clean.json', 'blockers.json'):
    src0 = json.loads((TR / rp).read_text())
    for roles in (('header', 'brief', 'breakdown'), ('header', 'brief', 'breakdown', 'changelog'), ('header', 'brief', 'breakdown', 'changelog', 'players')):
        name = f"r2_{rp[:-5]}_{len(roles)}"
        by = ids_for(roles, src0['mapping'])
        miss = []
        def conv(c):
            ids = by.get(c, [])
            if len(ids) != 1: miss.append(c); return c
            return ids[0]
        src = dict(src0)
        src['draft'] = [{'sentences': [{**s, 'cites': [conv(c) for c in s['cites']]} for s in a['sentences']]} for a in src0['draft']]
        f = Path('variants') / (name + '.json'); f.write_text(json.dumps(src))
        code, err, md, js = run(name, paths, *roles, replay=f)
        print('=====', name, 'exit', code, 'unresolved', miss[:3])
        print('   ', err.strip().replace('\n', ' / ')[:300].replace(str(RUNS), '<runs>'))
        if md:
            print('     status:', [l for l in md.split('\n')[:8] if l.startswith('- status')], 'ns:', section(md, 'Not supported')[:120].replace('\n', ' / '))
            print('     headings:', [l[3:] for l in md.split('\n') if l.startswith('## ')])
