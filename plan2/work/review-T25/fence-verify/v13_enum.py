import sys, os, json; sys.dont_write_bytecode=True
sys.path.insert(0, os.path.dirname(__file__))
from h import case
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare
from analyst_iv_diagnose.draft import closed_sets, draft_schema
def dups(node, path=""):
    out=[]
    if isinstance(node, dict):
        if "enum" in node and len(node["enum"]) != len(set(node["enum"])): out.append((path, node["enum"]))
        for k,v in node.items(): out += dups(v, path+"."+k)
    elif isinstance(node, list):
        for i,v in enumerate(node): out += dups(v, path+f"[{i}]")
    return out
for metric in ("Daily active players", "none", "all"):
    d = case("r13_"+metric.replace(" ","_"))
    h = (d/"header.md").read_text().replace("metric: Daily active players", f"metric: {metric}")
    (d/"header.md").write_text(h)
    req = DiagnoseRequest(paths={"header": d/"header.md","breakdown": d/"breakdown.csv"}, current=None, base=None, no_model=True, max_repairs=2)
    p = prepare(req)
    cs = closed_sets(p.ledger, p.header, p.gates, has_brief=False)
    sc = draft_schema(cs)
    print(f"metric {metric!r:24} closed.metrics={cs.metrics} duplicated enums: {dups(sc)}")
