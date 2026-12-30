from analyst_iv_diagnose.draft import Sentence
from analyst_iv_diagnose.verify_evidence import _cap
def mk(kind, n):
    return Sentence(id="S1", section="what_coincides", text="x"*n, cites=(), kind=kind, metric=None, windows=None,
                    segment=None, event=None, age=None, cause_kind=None, predicts=None, check=None, expect=None, action=None)
for kind in ("coincides","describes"):
    for n in (400,401,476,500,501):
        print(kind, n, _cap(mk(kind,n)) or "ok")
