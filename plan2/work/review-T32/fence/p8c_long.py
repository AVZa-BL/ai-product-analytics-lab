import csv, io, json
from common import *
from analyst_iv_diagnose.draft import build_request, closed_sets
for n, scope in ((30000, "platform=" + "A" * 30000), (3000, "platform=ios"), (60000, "platform=" + "B" * 60000)):
    d = workdir("p8c")
    buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
    w.writerow(["start","end","kind","scope","rollout_share","text"])
    w.writerow(("2026-11-19", "", "release", scope, "", "Hostile scope: x"))
    (d / "changelog.csv").write_text(buf.getvalue(), encoding="utf-8")
    p = prepare(request(d))
    if p.gates is None:
        print(f"scope len {len(scope)}: stopped, questions={[q.text[:150] for q in p.questions]}"); continue
    closed = closed_sets(p.ledger, p.header, p.gates, has_brief=True)
    req = build_request(p.ledger, p.gates, closed)
    print(f"scope len {len(scope)}: ledger={len(p.ledger.render())} chars, schema={len(json.dumps(req.schema))} chars, content={sum(len(b['text']) for b in req.content)}")
    print("   ev1 state:", p.gates.events[0].state)
