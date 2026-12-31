"""Hand-built ledger with a second contrast series for ev5 and a second relation series: which segment preference shows."""
import sys; sys.path.insert(0, ".")
import json
from analyst_iv_diagnose.locations import make, parse, family_of
from tests.recipes import LedgerRecipe, Put, apply
from tests.rules_harness import fixture, typed
from analyst_iv_diagnose.verify_binding import check_binding
from tests.test_retention_words import CONTRAST
fx = fixture("retention6w")
puts = []
for e in fx.ledger:
    if family_of(e.location) == "contrast":
        k = parse(e.location).keys
        if k["ev"] == "ev5":
            for seg in ("all", "acquisition=paid"):
                loc = make("contrast", ev="ev5", age=k["age"], seg=seg, stat=k["stat"])
                puts.append(Put(location=loc, text=e.text, value=(e.value or 0) + 0.5 if e.value is not None else None))
held = apply(fx.ledger, LedgerRecipe(put=tuple(puts)), windows=fx.windows)
out = {}
for seg in ("platform=iOS", "none", "all", "acquisition=paid"):
    import dataclasses
    from analyst_iv_diagnose.draft import DraftReport
    rep = typed(CONTRAST)
    last = dataclasses.replace(rep.sentences[-1], segment=None if seg == "none" else seg)
    rep = DraftReport(sentences=(*rep.sentences[:-1], last))
    out[f"contrast seg={seg}"] = [f"{p.code} {p.message}" for p in check_binding(rep, held, fx.closed) if p.code == "D13"]
json.dump(out, open(sys.argv[1], "w"), indent=1, sort_keys=True)
print(len(out), sum(1 for v in out.values() if v))
