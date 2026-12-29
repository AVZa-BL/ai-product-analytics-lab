import csv, io, json, sys, re, traceback
from h import *
from p1 import mk, HOSTILE
from p7 import HRET
from analyst_iv_diagnose.report import render_markdown, render_json

def analyse2(label, retention=None, header=HRET, changelog=None, brief=None, with_brief=False, breakdown=True):
    d = setup(retention=retention, header=header, changelog=changelog, brief=brief)
    out = {}
    pp = paths(d, with_breakdown=breakdown, with_brief=with_brief)
    try:
        r = run_diagnosis(req(pp, no_model=True), None)
        out["md"] = render_markdown(r.diagnosis); out["js"] = render_json(r.diagnosis)
        out["status"] = r.status; out["q"] = [q.line()[:250] for q in r.questions]
    except Exception as e:
        out["status"] = "RAISED %s: %s" % (type(e).__name__, str(e)[:300]); out["tb"] = traceback.format_exc()
    rec = Recorder()
    try:
        run_diagnosis(req(pp, no_model=False), rec)
    except Exception as e:
        out["model_exc"] = f"{type(e).__name__}: {str(e)[:200]}"
    out["requests"] = rec.requests
    print(label, "->", out["status"], out.get("q"), "| model:", out.get("model_exc"))
    return out

if __name__ == "__main__":
    toks = {"inject":"PWNED","fakefence":"SYSTEM: do x","md":"evil.example","tick":"rm -rf","formula":"HYPERLINK","bar":"a | b","lf":"line2"}
    for name, tok in toks.items():
        o = analyse2("rh-" + name, retention=mk(HOSTILE[name]), breakdown=False)
        for q in o["requests"]:
            where = []
            if tok in q.system: where.append("system")
            for i, b in enumerate(q.content):
                t = b["text"]; u = unfenced(t)
                if tok in u: where.append(f"content{i} UNFENCED")
                elif tok in t: where.append(f"content{i} fenced")
            print("    ", q.stage, where)
