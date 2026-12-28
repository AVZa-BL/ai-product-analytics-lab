"""P7: a free-text product_action on an event whose log name is hostile: does it pass, and how is it printed?"""
import csv, io, json, sys
from common import *
from analyst_iv.proposers import ReplayProposer
from analyst_iv_diagnose.report import render_markdown, render_json, write_outputs
from analyst_iv_diagnose.tables import free_text_notice
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
from tests.rules_harness import id_of

M = "Daily active players"

def scenario(name_text, label, tweak=None):
    d = workdir("p7")
    base = (d / "changelog.csv").read_text().splitlines()
    out = io.StringIO(); w = csv.writer(out, lineterminator="\n")
    for line in base:
        row = next(csv.reader([line]))
        if row[5].startswith("iOS 3.4"):
            row[5] = name_text
        w.writerow(row)
    (d / "changelog.csv").write_text(out.getvalue())
    req = DiagnoseRequest(paths={r: d / r_file(r) for r in ("header", "breakdown", "changelog")}, current=None, base=None, no_model=False, max_repairs=0)
    run = prepare(req)
    gate = next(g for g in run.gates.events if g.ev == "ev5")
    entry = 'metric="Daily active players"|win="W1"|seg="platform=iOS"|ev="ev5"'
    platform = 'metric="Daily active players"|win="W1"|dim="platform"|seg="platform=iOS"'
    cites = ['event|ev="ev5"|stat="description"', f'relation|{entry}|stat="overlaps"', f'relation|{entry}|stat="overlaps_in_scope"',
             'gate|ev="ev5"|stat="state"', 'gate|ev="ev5"|stat="unread"', 'parameters|name="L"|stat="value"', 'coverage|stat="caveat"']
    texts = {h.location: h.text for h in run.ledger}
    days = texts['parameters|name="L"|stat="value"']
    overlaps, in_scope = texts[cites[1]], texts[cites[2]]
    text = (f"Hold back part of the iOS players from {gate.name}; "
            f"other listed events within {days} days of the onset: {overlaps}, {in_scope} of them in "
            f"its scope; the log may be incomplete; {', '.join(gate.unread)} could not be checked.")
    plain = dict.fromkeys(("metric", "segment", "relation", "within_days"), "none")
    typed = {"metric": M, "windows": "W1", "segment": "platform=iOS", "age": "none", "predicts": "none",
             "expect": {**plain, "share_percent": "none", "duration_weeks": "none"}}
    investigation = {**typed, "section": "recommendations", "text": "Read the acquisition calendar for the iOS players.",
                     "cites": [f'split|{platform}|stat="own_change_pct"'], "kind": "hypothesis", "event": "none",
                     "cause_kind": "acquisition", "check": "read_source acquisition_calendar", "action": "investigate"}
    action = {**typed, "section": "recommendations", "text": text, "cites": cites, "kind": "acts", "event": "ev5",
              "cause_kind": "release_content", "check": "none", "action": "product_action"}
    ledger = run.ledger
    def conv(s): return {**s, "cites": [id_of(ledger, c) for c in s["cites"]]}
    spy = Spy([json.dumps({"sentences": [conv(investigation), conv(action)]})])
    try:
        res = run_diagnosis(req, spy)
    except Exception as e:
        print(f"[{label}] EXC {type(e).__name__}: {str(e)[:300]}"); return
    md = render_markdown(res.diagnosis)
    kept = [s.action for s in res.diagnosis.kept.sentences]
    print(f"[{label}] name={gate.name!r} status={res.status} kept={kept} dropped={[ (x.sentence.id,[p.code+': '+p.message[:140] for p in x.problems]) for x in res.diagnosis.dropped]}")
    if res.status == "ok":
        for l in md.split("\n"):
            if "S2" in l or "Hold back" in l or free_text_notice()[:20] in l:
                print("    ", repr(l[:420]))
    return res

scenario("iOS 3.4: new tutorial and SDK update", "baseline")
scenario("iOS 3.4 `code` | bar [x](http://e.com) <b>b</b> &amp; $m$: new tutorial", "markdown name")
scenario("iOS 3.4\n# Heading: new tutorial", "newline in name")
scenario("iOS  3.4\tx: new tutorial", "double space and tab in name")
scenario("iOS 3.4 \u2028 ls: new tutorial", "U+2028 in name")
