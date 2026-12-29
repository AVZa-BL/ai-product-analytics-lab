from lib import *
import json
from tests import rules_harness as hh
C='I1 odd cite ids'
fxc = fx('case')
def run_ids(text, idstrings, **kw):
    r = row(text, [], section='what_moved', kind='describes', metric=DAU, windows='W1', segment='all', **kw)
    own = {k: r[k] for k in ('section','kind','metric','windows','segment','event','age','cause_kind','predicts','check','action')}
    for k,v in list(own.items()):
        if v is None: own[k]='none'
    obj = hh._written(**own, text=text, cites=list(idstrings))
    closed = __import__('dataclasses').replace(fxc.closed, actions=hh.ACTIONS)
    try:
        rep = draft.parse_report(json.dumps({'sentences':[obj]}), closed)
    except Exception as e:
        return False, 'parse: '+str(e)[:100]
    avail={"report":rep,"ledger":fxc.ledger,"closed":fxc.closed,"gates":fxc.gates}
    out={}
    for name,check in hh.checks():
        wanted=inspect.signature(check).parameters
        probs=check(**{n:avail[n] for n in wanted})
        mine=[f'{p.code} {p.message}' for p in probs if p.where==rep.sentences[-1].id]
        if mine: out[name]=mine
    return (not out), '; '.join(f'{k}:{v[0][:80]}' for k,v in out.items())
CH = fxc.ledger.get  # noqa
chid = [e.id for e in fxc.ledger if e.location==mov('change_pct')][0]
print('change_pct id', chid)
T='Daily active players fell 7.99%.'
for label, ids in [
 ('plain', [chid]), ('lower e', [chid.lower()]), ('leading zero E064', ['E0'+chid[1:]]), ('space', [chid+' ']), ('fullwidth', [chid.replace('E','\uff25').replace('6','\uff16')]),
 ('cyrillic E', ['\u0415'+chid[1:]]), ('with brackets', ['['+chid+']']), ('with hash', ['#'+chid]), ('E64.0', [chid+'.0']), ('E+64', ['E+64']), ('E64 and duplicate', [chid, chid]),
 ('two ids same figure', [chid, [e.id for e in fxc.ledger if e.location==mov('change_pct')][0]]), ('empty', []), ('empty string', ['']),
 ('location string', [mov('change_pct')]), ('E64,E65 in one string', [chid+','+'E65']), ('E999999', ['E999999']), ('E0', ['E0']), ('E-1', ['E-1']),
 ('50 duplicates', [chid]*50), ('51 ids', [chid]+['E%d'%i for i in range(1,52)]),
]:
    ok, d = run_ids(T, ids)
    LOG.append(dict(cls=C,label=label,text=T,accepted=ok,legit=False,detail=d,kw={},cites=ids))
    pass
