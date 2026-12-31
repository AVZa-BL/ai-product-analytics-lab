import sys, collections, json
import pytest
from analyst_iv_diagnose import draft
counts = collections.Counter()
names = ["Sentence","Expect","DraftReport","Dropped","ClosedSets","SectionRule"]
for n in names:
    cls = getattr(draft, n)
    oh, oi = cls.__hash__, cls.__init__
    def mk_h(oh, n):
        def h(self): counts[("hash", n)] += 1; return oh(self)
        return h
    def mk_i(oi, n):
        def i(self, *a, **k):
            counts[("init", n)] += 1
            if a: counts[("positional", n)] += 1
            return oi(self, *a, **k)
        return i
    cls.__hash__ = mk_h(oh, n)
    cls.__init__ = mk_i(oi, n)
rc = pytest.main(sys.argv[1:])
print("PROBE rc", rc)
print("PROBE", json.dumps({f"{k[0]}:{k[1]}": v for k, v in sorted(counts.items())}))
