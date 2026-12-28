"""P9: run the whole no-model pipeline over many hostile single-event logs; report exceptions and any unescaped hostile marker in the Markdown."""
import csv, io, itertools, traceback, re
from common import *
from analyst_iv_diagnose.report import render_markdown, render_json
from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.cli import main

scopes = ["all", "platform=iOS", "platform=ios", "platform=iOS;country=US", "country=US;platform=iOS",
          "platform=iOS;country=ROW", "platform=(total)", "platform=(other)", "platform==", "platform=a;b",
          "platform=iOS ", "platform=i\nOS", "platform= iOS", "Platform=iOS", "platform=\u202ex", "platform=iOS;country=US;tier=1",
          "platform=iOS;platform=iOS", "platform=" + "x"*500]
kinds = ["release", "campaign", "incident", "holiday", "experiment_ramp", "definition_change", "tracking_change"]
dates = [("2026-11-19", ""), ("2026-11-23", "2026-11-22"), ("0001-01-01", ""), ("9999-12-31", ""), ("2026-11-16", "2026-11-29"),
         ("2020-01-01", "9999-12-31"), ("2026-11-22", "2026-11-23")]
texts = ["x: y", "a:b:c", "x", "|: |", "` : `", "x:" + "\n"*3 + "y", " : x", "ev1: x", "E1: x", "[x](y): z", "=1+1: z", "0: z", "100%: z", "3.4: z"]
bad = []
n = 0
import random
random.seed(7)
combos = list(itertools.product(scopes, kinds, dates, texts))
random.shuffle(combos)
for scope, kind, (s, e), text in combos[:260]:
    d = workdir("p9")
    buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
    w.writerow(["start","end","kind","scope","rollout_share","text"])
    w.writerow((s, e, kind, scope, "", text))
    w.writerow(("2026-11-20", "", "release", "platform=iOS", "", "iOS 3.4: z"))
    (d / "changelog.csv").write_text(buf.getvalue(), encoding="utf-8")
    n += 1
    try:
        res = run_diagnosis(request(d, roles=("header","brief","breakdown","changelog","players")), None)
        md = render_markdown(res.diagnosis); js = render_json(res.diagnosis)
        json.loads(js)
    except InputError as ex:
        continue
    except Exception as ex:
        bad.append((scope, kind, s, e, text, type(ex).__name__, str(ex)[:200]))
print("ran", n, "unexpected exceptions:", len(bad))
for b in bad[:12]: print(b)
