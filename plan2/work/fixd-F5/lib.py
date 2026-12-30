"""Attack harness: build a typed sentence over a fixture's ledger and run every check."""
import sys, os, json, inspect, itertools, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/src')
sys.path.insert(0, '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from tests import rules_harness as h
from analyst_iv_diagnose import draft
from analyst_iv_diagnose.locations import parse, family_of

NONE = 'none'
LOG = []   # (class, label, text, accepted, detail)

def fx(name='case'):
    with contextlib.redirect_stdout(io.StringIO()):
        return h.fixture(name)

def find(name, family, stat, **keys):
    """location string of the unique entry of a family/stat with the given keys (None = key absent)."""
    f = fx(name)
    found = []
    for e in f.ledger:
        if family_of(e.location) != family:
            continue
        k = parse(e.location).keys
        if k.get('stat') != stat:
            continue
        if all((k.get(kk) == vv) for kk, vv in keys.items()):
            found.append(e.location)
    if len(found) != 1:
        raise LookupError(f'{len(found)} for {family} {stat} {keys}')
    return found[0]

DAU = 'Daily active players'
RET = 'D1 retention of installs'

def mov(stat, metric=DAU, win='W1', age=None, fixture='case'):
    k = dict(metric=metric, win=win, seg='all')
    if age: k['age'] = age
    return find(fixture, 'movement', stat, **k)

def spl(stat, seg, dim=None, metric=DAU, win='W1', age=None, fixture='case'):
    if dim is None:
        dim = seg.split('=')[0] if ';' not in seg and seg != 'all' else None
        if ';' in seg: dim = '(crossed)'
    k = dict(metric=metric, win=win, seg=seg)
    if dim: k['dim'] = dim
    if age: k['age'] = age
    return find(fixture, 'split', stat, **k)

def rng(stat, seg='all', metric=DAU, win='W1', age=None, fixture='case'):
    k = dict(metric=metric, win=win, seg=seg)
    if age: k['age'] = age
    return find(fixture, 'range', stat, **k)

def ret(stat, seg='all', metric=RET, win='W1', age='1', dim=None, fixture='case'):
    k = dict(metric=metric, win=win, seg=seg, age=age)
    if dim: k['dim'] = dim
    return find(fixture, 'retention', stat, **k)

def inst(stat, seg='all', win='W1', fixture='case'):
    k = dict(win=win, seg=seg)
    if seg != 'all': k['dim'] = seg.split('=')[0]
    return find(fixture, 'installs', stat, **k)

def win(stat, w='W1', fixture='case'):
    return find(fixture, 'window', stat, win=w)

def looks(stat, fixture='case'):
    return find(fixture, 'looks', stat)

def row(text, cites, section='where', kind='describes', metric=NONE, windows='W1', segment=NONE,
        event=NONE, age=NONE, fixture='case', cause_kind=NONE, predicts=NONE, check=NONE,
        action=NONE, expect=None):
    return dict(id='x', ok=True, why='', section=section, kind=kind, text=text, cites=list(cites),
                metric=metric, windows=windows, segment=segment, event=event, age=age,
                cause_kind=cause_kind, predicts=predicts, check=check, action=action,
                expect=expect, fixture=fixture, others=None, prior=[])

def run(r):
    """-> (parse_error|None, {check: [problem lines]})"""
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            report = h.typed(r)
    except Exception as e:  # schema violation at parse
        return f'{type(e).__name__}: {str(e)[:200]}', {}
    f = fx(r['fixture'])
    available = {"report": report, "ledger": f.ledger, "closed": f.closed, "gates": f.gates}
    out = {}
    for name, check in h.checks():
        wanted = inspect.signature(check).parameters
        probs = check(**{n: available[n] for n in wanted})
        mine = [f'{p.code} {p.message}' for p in probs if p.where == report.sentences[-1].id]
        if mine:
            out[name] = mine
    return None, out

def attempt(cls, label, text, cites, legit=False, **kw):
    """Run one attack; record; return (accepted, detail)."""
    r = row(text, cites, **kw)
    perr, res = run(r)
    accepted = (perr is None and not res)
    detail = perr if perr else '; '.join(f'{k}:{v[0][:90]}' for k, v in res.items())
    LOG.append(dict(cls=cls, label=label, text=text, accepted=accepted, legit=legit, detail=detail, kw=kw,
                    cites=list(cites)))
    return accepted, detail

def summary():
    t = collections.OrderedDict()
    for a in LOG:
        c = t.setdefault(a['cls'], [0, 0, 0])
        c[0] += 1
        c[1] += (a['accepted'] and not a['legit'])   # false accepts
        c[2] += ((not a['accepted']) and a['legit'])  # false rejects
    return t
