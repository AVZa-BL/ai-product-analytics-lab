import sys, json, copy
sys.path.insert(0,'.')
from lib import *
rows = json.load(open('copy/tests/data/rules/retention_words.json'))
R='D1 retention of installs'
def lk(stat): return f'looks|stat="{stat}"'
CITES_FULL = rows[25]['cites']
def probe(label, text, drop=(), add=(), base=25, fixture_name="case", ok=True):
    r = copy.deepcopy(rows[base]); r['text']=text
    r['cites'] = [c for c in r['cites'] if not any(d in c for d in drop)] + list(add)
    fx = fixture(fixture_name)
    ps = run_row(fx, r)
    print(f"{'ACCEPT' if not ps else 'refuse'} {label:44} {('' if not ps else '; '.join(p.code+' '+p.message[:90] for p in ps[:2]))}")
    return ps
S = "The change of -2.08 pp in D1 retention of installs is distinguishable from sampling noise (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95%% level; %s)."
probe("D19 control 3 of 7 looks exceeded", S % "3 of 7 looks exceeded")
probe("looks.k only cited", S % "3 of 7 looks exceeded", drop=('stat="m"',))
probe("looks.m only cited", S % "3 of 7 looks exceeded", drop=('stat="k"',))
probe("looks k,m + m_series cited, no change", S % "3 of 7 looks exceeded", add=(lk("m_series"),))
probe("wrong K", S % "4 of 7 looks exceeded")
probe("wrong M", S % "3 of 8 looks exceeded")
probe("'3 of the 7 looks exceeded'", S % "3 of the 7 looks exceeded")
probe("'3 out of 7 looks exceeded'", S % "3 out of 7 looks exceeded")
probe("'three of 7 looks exceeded'", S % "three of 7 looks exceeded")
probe("'3 of 7 looks' (no exceeded)", S % "3 of 7 looks")
probe("'3 of 7 looks were exceeded'", S % "3 of 7 looks were exceeded")
probe("'3 of 7 looks exceeded their threshold'", S % "3 of 7 looks exceeded their threshold")
probe("'3 of the run's 7 looks exceeded'", S % "3 of the run's 7 looks exceeded")
probe("'3 of 7 looks exceeded, one of them this'", S % "3 of 7 looks exceeded, one of them this one")
probe("'with 7 looks in all'", S % "7 looks in all")
probe("'looks: 3 of 7 exceeded'", S % "looks: 3 of 7 exceeded")
# other positions
T = "The change of -2.08 pp in D1 retention of installs has a Newcombe interval of -3.92 to -0.24 pp at the 95% level (binomial noise only); 3 of 7 looks exceeded."
probe("looks on a plain interval sentence", T, base=50, fixture_name="case", add=(lk("k"),lk("m")), drop=())
probe("same, no looks cited", T, base=50, fixture_name="case")
# a plain (not distinguishable) sentence with looks on an additive sentence
