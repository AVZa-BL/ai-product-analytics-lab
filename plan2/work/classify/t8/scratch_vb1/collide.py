import sys, os, dataclasses, tempfile
sys.path.insert(0, os.getcwd())
from pathlib import Path
from tests.case_data import file_set, edited
from tests import recipes
from tests.rules_harness import _run
from analyst_iv_diagnose.locations import parse, family_of, make
from analyst_iv_diagnose.draft import DraftReport, Sentence
from analyst_iv_diagnose.verify_binding import check_binding

fs = file_set("B")
folder = Path(tempfile.mkdtemp(prefix="coll-"))
fs2 = edited(fs, "header", lambda t: t.replace("retention.metric: D1 retention of installs", "retention.metric: Daily active players"), folder)
fx = _run(recipes.Data(files=fs2))
led = fx.ledger
print(len(led))
for e in led:
    if family_of(e.location) == "split":
        k = parse(e.location).keys
        if k.get("dim") == "platform" and (k["stat"] in ("own_change_pct","rate_change_pp") or "age" in k):
            print(e.id, e.location, e.text)
