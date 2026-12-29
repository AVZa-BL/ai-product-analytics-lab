import sys, json, copy
sys.path.insert(0,'.')
from lib import *
rows = json.load(open('copy/tests/data/rules/retention_words.json'))
fx = fixture("case")
def probe(label, text, base=2, cites=None):
    r = copy.deepcopy(rows[base]); r['text']=text
    if cites is not None: r['cites']=cites
    ps = run_row(fx, r)
    print(f"{'ACCEPT' if not ps else 'refuse'} {label:40} {text[:140]!r}" + ('' if not ps else '  <- '+'; '.join(p.code+' '+p.message[:80] for p in ps[:2])))
probe("control (row 2)", rows[2]['text'])
probe("just a mix effect", "By platform, the marginal change of -2.08 pp in D1 retention of installs is just a mix effect of -2.99 pp and a rate effect of +0.91 pp.")
probe("only the mix effect", "By platform, the marginal change of -2.08 pp in D1 retention of installs is only a mix effect of -2.99 pp and a rate effect of +0.91 pp.")
probe("exclusively mix", "By platform, the marginal change of -2.08 pp in D1 retention of installs is exclusively the mix effect of -2.99 pp, beside a rate effect of +0.91 pp.")
probe("hyphen mix-effect", "By platform, the marginal change of -2.08 pp in D1 retention of installs is a mix-effect of -2.99 pp.")
probe("mix-effect only, cites mix only", "By platform, the marginal change of -2.08 pp in D1 retention of installs is a mix-effect of -2.99 pp.", cites=[rows[2]['cites'][0], rows[2]['cites'][1], rows[2]['cites'][3]])
probe("'mix' without 'effect' only mix cited", "By platform, the marginal change of -2.08 pp in D1 retention of installs is a mix shift of -2.99 pp.", cites=[rows[2]['cites'][0], rows[2]['cites'][1], rows[2]['cites'][3]])
probe("'the mix explains it', cites mix only", "By platform, the marginal change of -2.08 pp in D1 retention of installs sits with the mix at -2.99 pp.", cites=[rows[2]['cites'][0], rows[2]['cites'][1], rows[2]['cites'][3]])
probe("'no rate effect' wording w/o effect word", "By platform, the marginal change of -2.08 pp in D1 retention of installs has a mix effect of -2.99 pp and a rate effect of +0.91 pp, so nothing changed in what players do.")
probe("'no mix effects' control", "By platform, there was no mix effect and a rate effect of +0.91 pp in D1 retention of installs.")
