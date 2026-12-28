from lib import *
import json
exec(open(HERE/"p2_scenarios.py").read().split("G = [GOOD_MAPPING]")[0].split("from lib import *")[1])
G = [GOOD_MAPPING]
cases = {
  "bigint": '{"sentences": [' + "1" * 5000 + "]}",
  "deep": "[" * 200000,
  "deepobj": '{"sentences": ' + "[" * 100000 + "]" * 100000 + "}",
  "bigint_in_field": '{"sentences": [{"section": "what_moved", "text": "x", "cites": [], "kind": "describes", "metric": "Daily active players", "windows": "W1", "segment": "all", "event": "none", "age": ' + "9" * 5000 + ', "cause_kind": "none", "predicts": "none", "check": "none", "expect": "none", "action": "none"}]}',
  "nan": '{"sentences": NaN}',
  "surrogate": '{"sentences": [{"section": "what_moved", "text": "\\ud800", "cites": []}]}',
  "null_root": "null",
  "emptystr": "",
}
for name, txt in cases.items():
    rep = write_replay("H_"+name, mapping=G, drafts=[txt]*3)
    out = fresh("H_"+name); code, so, err = run(name, command(out, replay=rep))
    print(f"=== {name}: exit {code} | out exists {out.exists()} |", (err[-1] if err else "")[:230])
# premise hostile
for name, txt in {"pbigint": '{"size_quote": ' + "1"*5000 + "}", "pdeep": "["*200000, "pnull": "null"}.items():
    rep = write_replay("H_"+name, mapping=[txt]*3, drafts=[])
    out = fresh("H_"+name); code, so, err = run(name, command(out, replay=rep))
    print(f"=== {name}: exit {code} | out exists {out.exists()} |", (err[-1] if err else "")[:230])
