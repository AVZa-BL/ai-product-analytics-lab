"""Verifier differential battery (own design): prints one line per case; run on original and on a mutant."""
import sys; sys.path.insert(0, ".")
import dataclasses, json, re
from analyst_iv_diagnose.draft import DraftReport
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.verify_binding import check_binding, _begin, _Event, lag_frame, squeezed
from tests.rules_harness import fixture, typed
from tests.recipes import LedgerRecipe, Put, Where, apply
from tests.test_event_frames import (FILTER, LAG, EVENT, CAVEAT, STATEMENT, filter_frame, ledger, relation, sentence, IOS, M)
from tests.test_retention_words import CONTRAST, met

out = {}
def d13(rep, held, closed):
    return [f"{p.code} {p.message}" for p in check_binding(rep, held, closed) if p.code == "D13"]
case = fixture("case")
closed = case.closed
SEGS = [IOS, None, "all", "platform=Android", "platform=zzz"]
WINS = ["W1", None, "W0"]
TEXTS = {
    "F3a": "iOS 3.4 precedes the onset of iOS by 4 days.",
    "F3w": "iOS 3.4 precedes the onset of iOS by 1 day.",
    "F3z": "iOS 3.4 precedes the onset of iOS by 0 days.",
    "F3b": "iOS 3.4 is dated on the onset day of iOS.",
    "F6": "iOS 3.4 is dated 2026-11-19, 2 days after the onset of iOS.",
    "F6w": "iOS 3.4 is dated 2026-11-21, 2 days after the onset of iOS.",
    "F6total": "iOS 3.4 is dated 2026-11-19, 9 days after the onset of the total.",
    "F4": f"iOS 3.4 {filter_frame()}.",
    "F4d": f"iOS 3.4 {filter_frame(installs='the daily installs of the scope were not read')}.",
    "F4n": f"iOS 3.4 {filter_frame(installs='the installs of the scope were not read')}.",
    "F4g": f"iOS 3.4 {filter_frame(installs='the installs were fine')}.",
}
# A: the case ledger as the tests build it (hand-added total relation), lag variants and withheld lag
for lag in (4, 1, 0, -2, None):
    held0 = ledger(lag=lag)
    variants = {"plain": held0}
    ids = [e.id for e in held0 if e.location == relation("lag_start")]
    if ids:
        variants["withheld"] = held0.withhold(ids)
        for e in held0:
            if e.location == relation("lag_start"):
                pass
    for vn, held in variants.items():
        have = {e.location: e.id for e in held}
        for tn, text in TEXTS.items():
            cites = [c for c in (FILTER if tn.startswith("F4") else LAG) if c in have]
            for seg in SEGS:
                for win in WINS:
                    try:
                        rep = DraftReport(sentences=(sentence(text, cites, held, segment=seg, windows=win),))
                        out[f"A lag={lag} {vn} {tn} seg={seg} win={win}"] = d13(rep, held, closed)
                    except Exception as exc:
                        out[f"A lag={lag} {vn} {tn} seg={seg} win={win}"] = f"EXC {type(exc).__name__}: {exc}"
# B: ledgers with no relation (pipeline-like: case without relations, day pair)
norel = apply(case.ledger, LedgerRecipe(remove=(Where(families=("relation",)),)), windows=case.windows)
nocand = apply(case.ledger, LedgerRecipe(remove=(Where(families=("candidates",)),)), windows=case.windows)
dp = fixture("daypair")
for lname, held, clo in (("norel", norel, closed), ("nocand", nocand, closed), ("daypair", dp.ledger, dp.closed), ("case-pipeline", case.ledger, closed)):
    have = {e.location: e.id for e in held}
    for tn, text in TEXTS.items():
        cites = [c for c in (FILTER if tn.startswith("F4") else LAG) if c in have]
        for seg in SEGS:
            try:
                rep = DraftReport(sentences=(sentence(text, cites, held, segment=seg),))
                out[f"B {lname} {tn} seg={seg}"] = d13(rep, held, clo)
            except Exception as exc:
                out[f"B {lname} {tn} seg={seg}"] = f"EXC {type(exc).__name__}: {exc}"
# C: F5 on the fixtures with a contrast, with the sentence's segment varied, and with the contrast removed
for fname in ("retention6w", "campaign_logged"):
    fx = fixture(fname)
    row = dict(CONTRAST); row["fixture"] = fname
    held_cites = {e.location for e in fx.ledger}
    row["cites"] = [c for c in row["cites"] if c in held_cites]
    nocon = apply(fx.ledger, LedgerRecipe(remove=(Where(families=("contrast",)),)), windows=fx.windows)
    for seg in ("platform=iOS", "none", "all", "platform=Android", "platform=zzz"):
        r = {**row, "segment": seg}
        try:
            rep = typed(r)
        except Exception as exc:
            out[f"C {fname} seg={seg}"] = f"EXC typed {type(exc).__name__}: {exc}"; continue
        out[f"C {fname} seg={seg}"] = d13(rep, fx.ledger, fx.closed)
        out[f"C {fname} nocontrast seg={seg}"] = d13(rep, nocon, fx.closed)
        # F5 text variants: wrong series, wrong age
        for old, new in (("has iOS installs", "has Android installs"), ("at D1 from", "at D7 from")):
            r2 = {**r, "text": r["text"].replace(old, new)}
            out[f"C {fname} seg={seg} {new}"] = d13(typed(r2), fx.ledger, fx.closed)
# D: _begin on squeezed texts, kind '' and non-empty
for kind in ("", "release", "bank holiday"):
    for name in ("iOS 3.4", "the Zeta", "Zeta", "x"):
        ev = _Event("ev9", None, name, "2026-01-01", kind, frozenset())
        for text in ("iOS 3.4 is dated", "The release iOS 3.4 is dated", "the bank holiday iOS 3.4 x", "the Zeta is dated",
                     "Zeta is dated", "the the Zeta", "the release the Zeta is", "x", "", "the  Zeta is dated", "The   release  iOS 3.4"):
            for t in (text, squeezed(text)):
                m = _begin(ev, t)
                out[f"D begin kind={kind!r} name={name!r} text={t!r}"] = None if m is None else (m.start(), m.end())
# E: lag_frame on known and unknown ids (unknown: the call path of the verifier never gives one)
held = ledger()
for evid in ("ev5", "ev1", "ev99"):
    try:
        rep = sentence("iOS 3.4 precedes the onset of iOS by 4 days", LAG, held)
        out[f"E lag_frame {evid}"] = lag_frame(rep, held, evid, "iOS 3.4 precedes the onset of iOS by 4 days.")
    except Exception as exc:
        out[f"E lag_frame {evid}"] = f"EXC {type(exc).__name__}: {exc}"
print(len(out))
json.dump(out, open(sys.argv[1], "w"), indent=0, sort_keys=True, default=str)
