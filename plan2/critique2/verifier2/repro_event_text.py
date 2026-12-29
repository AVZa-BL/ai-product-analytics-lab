"""VERB2-04: a word that a cited event's description writes is exempt in EVERY word class, anywhere in the sentence."""
from repro_common import *
from tests import recipes
from tests.recipes import LedgerRecipe, Put
TEXT = "ev5 | 2026-11-19 | release | platform=iOS | iOS 3.4: new tutorial and SDK update that caused sessions to fail, due to a bug, after the app boost"
recipes.LEDGER["evtext"] = LedgerRecipe(put=(Put(location=ev("ev5"), text=TEXT),))
ACT0 = "Hold back the iOS 3.4 tutorial from 10% of new iOS players for 2 weeks and compare daily active players with the exposed group"
rows = []
for fx in ("case", "evtext"):
    for lab, first in [("acts control", ACT0), ("acts: as the update caused the iOS fall", ACT0 + ", as the update caused the iOS fall"),
                       ("acts: the fall is due to the update", ACT0 + ", the fall is due to the update")]:
        r = ctx_acts(first); r["fixture"] = fx; rows.append((f"{fx}: {lab}", r))
    r = ctx_hyp("A change in the iOS 3.4 tutorial that caused sessions to fail"); r["fixture"] = fx; rows.append((f"{fx}: hypothesis subject 'caused sessions to fail'", r))
report([l for l, _ in rows if l.startswith("evtext") and "control" not in l], rows)
