"""Merge examples.A.json and examples.B.json into examples.json; resolve every cite.

Run with the ref venv python. Writes: D/examples.json, D/examples.hidden.json,
G/unresolved_cites.json and G/work-reconcile/diffs.json (the A/B differences, for reconcile.md).
"""
import json, re, fnmatch, collections, copy
from align import A, B, KA, KB, Bp, D
from analyst_iv_diagnose import locations as L

G = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground/'
KEYS20 = ['id','ok','why','section','kind','text','cites','metric','windows','segment','event','age',
          'cause_kind','predicts','check','action','expect','fixture','others','prior']
EXTRA = ['row','cell','line','repeat_of','battery','notation_cites']
HEAD = 'Daily active players'; RET = 'D1 retention of installs'; PLAYERS = 'players'

# ---------------- ledgers ----------------
case = json.load(open(D + 'case_ledger.json'))['entries']
FIX = {f['name']: f for f in json.load(open(D + 'fixtures.json'))['fixtures']}
CASE_FAMS = {e['family'] for e in case}

def ledger_for(fixture):
    """location -> entry for the fixture; removed: set of removed locations (with the pattern)."""
    led = {e['location']: e for e in case}
    removed = {}
    f = FIX[fixture]
    puts = list(f.get('puts', []))
    if fixture == 'tier':  # data recipe; the contract gives no figure, fixtures.json holds the inferred put
        puts += f['inferred_ledger_form']['puts']
    for p in puts:
        led[p['location']] = {'id': None, 'location': p['location'], 'value': p.get('value'),
                              'family': p['location'].split('|')[0], 'withheld': False, 'put': True}
    for r in f.get('removes', []):
        pat = r['location']
        hit = [k for k in led if fnmatch.fnmatchcase(k, pat)]
        for k in hit:
            removed[k] = pat
            del led[k]
    return led, removed
LEDGERS = {n: ledger_for(n) for n in FIX}

# ---------------- notation -> location ----------------
SEG = {'iOS': 'platform=iOS', 'Android': 'platform=Android', 'US': 'country=US', 'ROW': 'country=ROW',
       'iOS;US': 'platform=iOS;country=US', 'tier=2': 'tier=2', 'all': 'all'}
def dim_of(seg):
    if seg == 'all': return 'platform'          # per-dimension statistic: the dimension named in the sentence, default platform
    if ';' in seg: return '(crossed)'
    return seg.split('=')[0]
PER_DIM_STATS = {'reversal','mix_effect_pp','rate_effect_pp','residual','cuts','shares_withheld','entry_exit'}
RX = re.compile(r'^(?P<fam>[a-z_]+)\.(?P<stat>\(all\)|[A-Za-z_0-9]+)(?:\((?P<args>[^)]*)\))?(?:\[(?P<tag>\w+)\])?$')
EVENT_STAT = {'ev1','ev2','ev3','ev4','ev5','ev6','ev7'}

def build(notation, rec, win_override=None):
    """The full location string for one explicit cite; raises on a form I do not know."""
    if notation.startswith('brief paragraph '):
        return 'paragraph ' + notation.rsplit(' ', 1)[1]
    m = RX.match(notation)
    if not m: raise ValueError(notation)
    fam, stat, args, tag = m['fam'], m['stat'], m['args'], m['tag']
    args = [a.strip() for a in args.split(',')] if args else []
    win = win_override or rec['windows']
    if win in ('none', None): win = 'W1'
    metric = RET if tag == 'D1' else (PLAYERS if tag == 'players' else HEAD)
    age = {'age': '1'} if tag == 'D1' else {}
    if fam == 'movement':
        return L.make('movement', metric=metric, win=win, seg='all', stat=stat, **age)
    if fam == 'split':
        seg = SEG[args[0]] if args else 'all'
        return L.make('split', metric=metric, win=win, dim=dim_of(seg), seg=seg, stat=stat, **age)
    if fam == 'range':
        seg = SEG[args[0]] if args else 'all'
        return L.make('range', metric=metric, win=win, seg=seg, stat=stat, **age)
    if fam == 'looks':
        return L.make('looks', stat=stat)
    if fam == 'check':
        if stat == '(all)': return L.make('check', name='(all)', stat='n_not_checkable')
        return L.make('check', name=stat, stat='state')
    if fam == 'window':
        return L.make('window', win=win, stat=stat)
    if fam == 'parameters':
        st = 'list' if stat in ('share_percent', 'duration_weeks', 'within_days', 'max_sentences') else 'value'
        return L.make('parameters', name=stat, stat=st)
    if fam == 'premise':
        return L.make('premise', stat=stat)
    if fam == 'event':
        if stat in EVENT_STAT: return L.make('event', ev=stat, stat='description')
        return L.make('event', ev=args[0], stat=stat)
    if fam == 'relation':
        seg, ev = (SEG[args[0]], args[1]) if len(args) == 2 else ('all', args[0])
        return L.make('relation', metric=HEAD, win=win, seg=seg, ev=ev, stat=stat)
    if fam == 'candidates':
        return L.make('candidates', win=win, seg=SEG[args[0]], stat=stat)
    if fam == 'coverage':
        return L.make('coverage', stat=stat)
    if fam == 'gate':
        return L.make('gate', ev=args[0], stat=stat)
    if fam == 'lifecycle':
        return L.make('lifecycle', metric=PLAYERS, win=win, seg='all', stat=stat)
    if fam == 'retention':
        return L.make('retention', metric=RET, win=win, age='1', seg='all', stat=stat)
    if fam == 'installs':
        if args: return L.make('installs', win=win, dim=dim_of(SEG[args[0]]), seg=SEG[args[0]], stat=stat)
        return L.make('installs', win=win, seg='all', stat=stat)
    if fam == 'contrast':
        return L.make('contrast', ev=args[1], age='1', seg=SEG[args[0]], stat=stat)
    raise ValueError(notation)

def reason(loc, fixture):
    led, removed = LEDGERS[fixture]
    if loc in led: return None
    if loc in removed: return f'removed by the {fixture} fixture (remove {removed[loc]})'
    fam = loc.split('|')[0] if '|' in loc else 'paragraph'
    if fam not in CASE_FAMS:
        return f'family absent at T17 (the case ledger holds {len(case)} entries in 8 of 18 families; none in {fam})'
    if f'metric="{RET}"' in loc:
        return f'entry of the retention metric absent at T17 ({fam} is present, but the T17 run takes no --retention table, so no entry carries metric "{RET}")'
    if fam == 'range':
        return 'range holds the total series only at T17 (seg all, W1 and W0); no entry for a segment series'
    if fam == 'window':
        extra = ' The supplementary T17 run ledger of this data recipe does hold it (work-fixtures/recipes/partial_failed-out/diagnosis.json, ledger[43]).' if fixture == 'partial_failed' else ''
        return 'window.data_through is not in the case ledger (it holds dates, basis, length_days, as_of and time_zone per window).' + extra
    return f'entry absent from the {fixture} ledger although the family {fam} is present'

# ---------------- merge ----------------
Bcell = {}
diffs = []   # (record key, field, A value, B value, answer)
def note(k, field, a, b, answer): diffs.append({'line': k[0], 'pf': k[1], 'nth': k[2], 'cellA': KA[k]['cell'], 'cellB': KB[k]['cell'],
                                                 'field': field, 'A': a, 'B': b, 'answer': answer})
recs = []
unresolved = []
for k in sorted(KA, key=lambda k: KB[k]['cell']):
    a, b = KA[k], KB[k]
    r = {}
    r['id'] = b['id']
    for f in KEYS20[1:]:
        r[f] = copy.deepcopy(a[f])
    r['segment'] = b['segment']
    r['expect'] = copy.deepcopy(b['expect'])
    unsettled = []
    if a['metric'] != b['metric']:
        r['metric'] = b['metric']; unsettled.append('metric of a lifecycle sentence: the contract gives no string')
    r['row'] = a['row']; r['cell'] = b['cell']; r['line'] = a['line']
    r['repeat_of'] = b['repeat_of']; r['battery'] = a['battery']; r['notation_cites'] = copy.deepcopy(a['notation_cites'])
    # cites
    win_over = None
    cl = a['cites']
    if k == (434, 'F', 2) or (a['row'].startswith('8.4 Range phrases') and any('@W0' in x for x in b['cites'])):
        pass
    built = []
    for x, bx in zip(cl, b['cites']) if len(cl) == len(b['cites']) else [(x, None) for x in cl]:
        wo = 'W0' if (bx and bx.endswith('@W0')) else None
        built.append((x, build(x, a, wo)))
    if set(a['cites']) != set(b['cites']) and [c.replace('@W0', '') for c in b['cites']] != a['cites']:
        pass
    r['cites'] = [loc for _, loc in built]
    if a['others'] is not None: r['others'] = [build(x, a) for x in a['others']]
    # order difference of the five check entries (line 464, F2)
    if sorted(a['cites']) == sorted(b['cites']) and a['cites'] != b['cites']:
        unsettled.append('order of the five check cites: the contract does not name them or their order')
    led = LEDGERS[a['fixture']][0]
    un = []
    for (nota, loc) in built:
        why = reason(loc, a['fixture'])
        if why:
            un.append(nota)
            unresolved.append({'record': r['id'], 'cell': r['cell'], 'line': r['line'], 'row': r['row'], 'ok': r['ok'], 'fixture': a['fixture'],
                               'notation': nota, 'location': loc, 'reason': why})
    if un: r['cites_unresolved'] = un
    if unsettled: r['unsettled'] = True; r['_why_unsettled'] = unsettled
    # differences
    for f in ('id', 'segment', 'metric', 'expect', 'cell', 'repeat_of'):
        va = a[f]; vb = b[f]
        if va != vb: note(k, f, va, vb, None)
    if a['cites'] != b['cites']: note(k, 'cites', a['cites'], b['cites'], None)
    if a['notation_cites'] != b['notation_cites']: note(k, 'notation_cites', a['notation_cites'], b['notation_cites'], None)
    recs.append(r)

def order(r):
    o = {f: r[f] for f in KEYS20}
    for f in EXTRA: o[f] = r[f]
    for f in ('unsettled', 'cites_unresolved'):
        if f in r: o[f] = r[f]
    return o
why_unsettled = {r['id'] + '#' + str(r['cell']): r['_why_unsettled'] for r in recs if '_why_unsettled' in r}
final = [order(r) for r in recs]

# the hidden example: the D8 Pass on a `within` series (contract line 30), run but not printed
f1 = next(r for r in final if r['line'] == 434 and not r['ok'] and r['text'].startswith('The change of -7.99% is within the range of the 12'))
hid = copy.deepcopy(f1)
hid.update(ok=True, why='', fixture='within', cell=None, repeat_of=None, notation_cites=['range.current', 'range.n', 'range.p_min', 'looks.m'], unsettled=True)
hid.pop('cites_unresolved', None)
assert hid['cites'] == [build(x, hid) for x in ['range.current', 'range.n', 'range.p_min', 'looks.m']]
for x, loc in zip(['range.current', 'range.n', 'range.p_min', 'looks.m'], hid['cites']):
    assert reason(loc, 'within') is None, loc
final.append(order(hid))
why_unsettled['D8-range#hidden'] = ['the contract says the example exists (line 30) but prints no text; both readers proposed the F1 sentence of the row on the within fixture']

json.dump(final, open(D + 'examples.json', 'w'), ensure_ascii=False, indent=1)
json.dump(why_unsettled, open(G + 'work-reconcile/why_unsettled.json', 'w'), ensure_ascii=False, indent=1)
json.dump(diffs, open(G + 'work-reconcile/diffs.json', 'w'), ensure_ascii=False, indent=1)
json.dump(unresolved, open(G + 'unresolved_cites.json', 'w'), ensure_ascii=False, indent=1)
print(len(final), 'records;', len(unresolved), 'unresolved cites;', sum(1 for r in final if 'cites_unresolved' in r), 'records with unresolved;', sum(1 for r in final if r.get('unsettled')), 'unsettled')
print(collections.Counter(d['field'] for d in diffs))
