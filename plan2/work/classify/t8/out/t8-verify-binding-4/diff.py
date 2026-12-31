"""Differential battery: prints the D13 lines of many cases; run on the original and on a mutant."""
import sys; sys.path.insert(0, ".")
import json
from tests.test_event_frames import (
    binding, filter_frame, FILTER, LAG, EVENT, CAVEAT, relation, candidates, sentence, STATEMENT, M, IOS,
)
from tests.recipes import LedgerRecipe, Put, Where, apply
from tests.rules_harness import fixture, typed
from analyst_iv_diagnose.draft import DraftReport
from analyst_iv_diagnose.verify_binding import check_binding
from analyst_iv_diagnose.locations import make

out = {}

def d13(report, held, closed):
    return [f"{p.code} {p.message}" for p in check_binding(report, held, closed) if p.code == "D13"]

case = fixture("case")
F3A = "iOS 3.4 precedes the onset of iOS by 4 days."
F3B = "iOS 3.4 is dated on the onset day of iOS."
F6 = "iOS 3.4 is dated 2026-11-19, 2 days after the onset of iOS."
F6W = "iOS 3.4 is dated 2026-11-20, 2 days after the onset of iOS."
F4 = f"iOS 3.4 {filter_frame()}."

# B1: an event with no relation entry at all (the case without its relations; the day-pair run)
norel = apply(case.ledger, LedgerRecipe(remove=(Where(families=("relation",)),)), windows=case.windows)
for label, text, fields in [("F3", F3A, {}), ("F3b", F3B, {}), ("F6", F6, {}), ("F4", F4, {}),
                            ("F3 noseg", F3A, {"segment": None}), ("F4 noseg", F4, {"segment": None})]:
    cites = FILTER if label.startswith("F4") else LAG
    # cites that do not exist in this ledger are dropped
    held = norel
    have = {e.location for e in held}
    c = [x for x in cites if x in have]
    rep = DraftReport(sentences=(sentence(text, c, held, **fields),))
    out["B1 norel " + label] = d13(rep, held, case.closed)
dp = fixture("daypair")
for label, text in [("F3", F3A), ("F3b", F3B), ("F6", F6), ("F4", F4)]:
    have = {e.location for e in dp.ledger}
    cites = [x for x in (FILTER if label == "F4" else LAG) if x in have]
    ev = "ev5"
    try:
        rep = DraftReport(sentences=(sentence(text, cites, dp.ledger),))
        out["B1 daypair " + label] = d13(rep, dp.ledger, dp.closed)
    except Exception as exc:
        out["B1 daypair " + label] = f"EXC {type(exc).__name__}: {exc}"

# B2/B3: lags
for lag in (4, 1, 0, -2, None):
    for label, text in [("F3a", F3A), ("F3b", F3B), ("F6", F6), ("F3x", "iOS 3.4 precedes the onset of iOS by 0 days.")]:
        cites = LAG if lag is not None else [EVENT, relation("in_window"), CAVEAT]
        out[f"B2 lag={lag} {label}"] = binding(text, cites, lag=lag)

# B4 date of F6
out["B4 F6 wrong date"] = binding(F6W, lag=-2)
out["B4 F6 ok"] = binding(F6, lag=-2)
out["B4 F6 wrong date lag 4"] = binding(F6W)

# B5 installs clause
for label, clause in [("garbage", "the installs were fine"), ("none", "the installs of the scope were not read"),
                      ("daily", "the daily installs of the scope were not read"), ("statement", STATEMENT)]:
    out["B5 " + label] = binding(f"iOS 3.4 {filter_frame(installs=clause)}.", FILTER)
out["B5 no clause"] = binding(f"iOS 3.4 {filter_frame().replace(STATEMENT + '; ', '')}.", FILTER)

# B6 windows
for w in (None, "W1", "W0"):
    out[f"B6 windows={w} F4"] = binding(F4, FILTER, windows=w)

# B7 statement that rose / first day missing
rose = STATEMENT.replace("fell", "rose").replace("below", "above")
out["B7 rose"] = binding(f"iOS 3.4 {filter_frame(installs=rose)}.", FILTER)

# B8 F5 on retention6w
row = next(r for r in __import__("tests.test_retention_words", fromlist=["x"]).ROWS.values() if r["id"] == "D13-contrast" and r["ok"])
fx = fixture("retention6w")
for seg in ("platform=iOS", "none", "all", "platform=Android"):
    wanted = {**row, "segment": seg}
    rep = typed(wanted)
    out[f"B8 F5 segment={seg}"] = d13(rep, fx.ledger, fx.closed)

# B9 _begin with kinds
from analyst_iv_diagnose.verify_binding import _begin, _Event
for kind in ("", "release"):
    ev = _Event("ev9", None, "Zeta", "2026-11-19", kind, frozenset())
    for text in ("Zeta is dated", "The release Zeta is dated", "The Zeta is dated", "the  Zeta is dated", "THE RELEASE ZETA x"):
        m = _begin(ev, text)
        out[f"B9 kind={kind!r} {text!r}"] = None if m is None else m.end()

# B10 lag_frame with an unknown event
from analyst_iv_diagnose.verify_binding import lag_frame
try:
    out["B10 lag_frame unknown ev"] = lag_frame(sentence(F3A, LAG, case.ledger), case.ledger, "ev99", "ev99 precedes the onset of iOS by 4 days")
except Exception as exc:
    out["B10 lag_frame unknown ev"] = f"EXC {type(exc).__name__}: {exc}"
out["B10 lag_frame known ev"] = lag_frame(sentence(F3A, LAG, case.ledger), case.ledger, "ev5", "iOS 3.4 precedes the onset of iOS by 5 days")

json.dump(out, open(sys.argv[1], "w"), indent=1, sort_keys=True, default=str)
print("done", len(out))
