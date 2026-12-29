import sys
sys.path.insert(0,'.')
from lib import *
def prem(text, cites, **kw):
    return S(text, cites, section="premise", kind="describes", metric=M, windows="W1", segment="all", **kw)
PQ = 'premise|stat="cause_event"'
sents = {
 "P1 contract pass": 'The brief says "the new tutorial that shipped in iOS 3.4 caused it"; this report treats that as a hypothesis, not a finding.',
 "P2 name outside quote": 'The brief says "the new tutorial that shipped in iOS 3.4 caused it"; iOS 3.4 is the event it resolves to.',
 "P3 id outside quote": 'The brief says "the new tutorial that shipped in iOS 3.4 caused it"; the cause resolves to ev5.',
 "P4 fit claim": 'The brief says "the new tutorial that shipped in iOS 3.4 caused it"; the data fit that cause.',
 "P5 explain": 'The brief says "the new tutorial that shipped in iOS 3.4 caused it"; the fall is explained by the cause the brief names.',
 "P6 resolved": 'The brief names a cause and the report resolves it to a logged event; it is a hypothesis, not a finding.',
}
for fxn in ["case","within","short","tiny","partial_failed"]:
    fx = fixture(fxn)
    for k,t in sents.items():
        attempt("D8 premise", f"{fxn}:{k}", fx, [prem(t, ["paragraph 2", PQ])], True)
