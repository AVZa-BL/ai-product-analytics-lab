import sys, os, json; sys.dont_write_bytecode=True
sys.path.insert(0, os.path.dirname(__file__))
from h import case, clean_replay
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare
from analyst_iv_diagnose.draft import closed_sets, parse_report
from analyst_iv_diagnose.premise import accept_quotes
d = case("r11")
req = DiagnoseRequest(paths={"header": d/"header.md","brief": d/"brief.md","breakdown": d/"breakdown.csv"}, current=None, base=None, no_model=False, max_repairs=2)
R = clean_replay(d)
p = prepare(req)
# draft: a sentence whose "text" key is given twice, 'sentences' twice
s0 = json.dumps(R["draft"][0]["sentences"][3])
dup = s0.replace('"text": ', '"text": "first value", "text": ', 1)
raw = '{"sentences": [' + dup + ']}'
rep = parse_report(raw, closed_sets(p.ledger, p.header, p.gates, has_brief=False))
print("draft duplicate 'text': parsed ok; kept text =", repr(rep.sentences[0].text[:50]), "(raw answer holds 'first value' first)") if hasattr(rep,"sentences") else print(rep)
# premise duplicate
q = '{"size_quote": "x", "direction_quote": "", "segment_quote": "", "cause_quote": "", "other_metric_quote": "", "size_quote": "fell 8% week over week"}'
pq = accept_quotes(q, tuple(prepare(req).inputs.ledger))
print("premise duplicate size_quote: kept size =", repr(pq.size))
