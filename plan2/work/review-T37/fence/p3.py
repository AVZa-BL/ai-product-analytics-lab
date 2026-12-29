import csv, io, json, sys, re, traceback
from h import *
from p1 import mk
from analyst_iv_diagnose.report import render_markdown, render_json

def analyse(label, retention=None, header=None, changelog=None, brief=None, with_brief=False):
    d = setup(retention=retention, header=header, changelog=changelog, brief=brief)
    out = {}
    try:
        r = run_diagnosis(req(paths(d, with_brief=with_brief), no_model=True), None)
        md = render_markdown(r.diagnosis); js = render_json(r.diagnosis)
        out["nomodel"] = (r.status, len(md), len(js))
        out["md"] = md; out["js"] = js
        out["questions"] = [q.line()[:200] for q in r.questions]
    except Exception as e:
        out["nomodel"] = "RAISED %s: %s" % (type(e).__name__, str(e)[:300])
        out["tb"] = traceback.format_exc()
    rec = Recorder()
    try:
        run_diagnosis(req(paths(d, with_brief=with_brief), no_model=False), rec)
    except Exception as e:
        out["model_exc"] = f"{type(e).__name__}: {str(e)[:200]}"
    out["requests"] = rec.requests
    print(label, "->", out["nomodel"], out.get("questions", ""), "| model:", out.get("model_exc"))
    return out

if __name__ == "__main__":
    rows = list(csv.reader(open(BASE / "retention.csv", encoding="utf-8")))
    def colname(newname):
        buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
        w.writerow(rows[0][:6] + [newname]); w.writerows(r for r in rows[1:]); return buf.getvalue()
    for label, name in [("col_total", "(total)"), ("col_crossed", "(crossed)"), ("col_Age", "Age"), ("col_period", "period"), ("col_value", "value"), ("col_bar", "plat|form"), ("col_md", "**x**"), ("col_eq", "a=b"), ("col_semi", "a;b"), ("col_all", "all"), ("col_nl", "pl\nat"), ("col_tick", "pl`at")]:
        o = analyse(label, retention=colname(name))
        if "tb" in o: print(o["tb"][-600:])
