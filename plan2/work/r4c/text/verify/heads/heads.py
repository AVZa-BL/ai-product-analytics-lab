from analyst_iv_diagnose.draft import Sentence
from analyst_iv_diagnose.hypotheses import CAUSE_TABLE
from analyst_iv_diagnose.verify_reasons import _investigation
def mk(check, segment, text="x"):
    return Sentence(id="S1", section="recommendations", text=text, cites=(), kind="hypothesis", metric=None,
                    windows=None, segment=segment, event=None, age=None, cause_kind=None, predicts=None,
                    check=check, expect=None, action="investigate")
seen = set()
for kind,row in CAUSE_TABLE.items():
    for s in row.read_sources: seen.add(("read_source "+s))
    for s in row.audit_sources: seen.add(("instrumentation_audit "+s))
seen.add("break_location_by_age"); seen.add("split_by platform"); seen.add("split_by country")
for check in sorted(seen):
    for seg in (None, "platform=iOS", "platform=iOS;country=US"):
        r = _investigation(mk(check, seg))
        print(f"{check!r:45} seg={seg!r:28} ->", r[0][1] if r else "ok")
