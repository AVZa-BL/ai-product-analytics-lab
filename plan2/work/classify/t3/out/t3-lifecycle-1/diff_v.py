from dataclasses import FrozenInstanceError
from fractions import Fraction
import analyst_iv_diagnose.lifecycle as lc
T = lc.Transition
kw = dict(win="W1", active_before=1, active_after=1, new=0, retained=1, resurrected=0, churned=0, identities=True, quick_ratio=None)
t = T(**kw)
def probe(label, f):
    try:
        print(label, "->", f())
    except Exception as e:
        print(label, "->", type(e).__name__)
def setit():
    t.new = 5
    return "allowed"
probe("write", setit)
probe("hash", lambda: type(hash(t)).__name__)
probe("positional", lambda: T(*kw.values()).new)
probe("eq", lambda: t == T(**kw))
probe("repr", lambda: repr(t)[:30])
probe("match_args", lambda: getattr(T, "__match_args__", None))
import inspect
probe("sig", lambda: str(inspect.signature(T))[:50])
