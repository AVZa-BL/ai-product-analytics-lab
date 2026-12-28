from lib import *
import json

def show(name, code, so, err, out, extra=None):
    md, js = outputs(out)
    print(f"=== {name}: exit {code}; stdout {so!r}")
    for l in err: print("   err|", l[:230])
    if js is not None:
        print("   status", js["status"], "| origin", js["replay_origin"], "| kept", [s["id"] for s in js["sentences"]],
              "| dropped", [(d["id"], [p["code"] for p in d["problems"]]) for d in js["dropped"]])
        print("   attempts", [(a["stage"], len(a["attempts"])) for a in js["attempts"]])
        print("   provenance", [l[2:] for l in section(md, "## Provenance") if l.startswith("- ") and "attempt" in l])
        print("   not_supported", section(md, "## Not supported"))
        if extra: extra(md, js)
    else:
        print("   no outputs; out exists:", Path(out).exists())

def go(name, mapping, drafts, **kw):
    rep = write_replay(name, mapping=mapping, drafts=drafts, brief=kw.get("brief", True))
    out = fresh(name)
    code, so, err = run(name, command(out, replay=rep, **kw))
    show(name, code, so, err, out)
    return code, err, out

G = [GOOD_MAPPING]
S1 = sent('what_moved', 'Daily active players fell 7.90%.', [MOV('change_pct')])
# E:
go("E1_draft_gets_mapping", G, [json.dumps(GOOD_MAPPING)] * 3)
go("E2_mapping_gets_draft", [{"sentences": [MOVED()]}], [{"sentences": [MOVED(), IOS(), CONCL()]}])
# F: premise fails (garbage x3 / used up)
go("F1_premise_garbage", ["not json"] * 3, [{"sentences": [MOVED()]}])
go("F2_premise_once_garbage_then_ok", ["not json", GOOD_MAPPING], [{"sentences": [MOVED(), IOS(), CONCL()]}])
# G: no brief, replay holds a mapping that must stay unused
go("G_no_brief", G, [{"sentences": [MOVED(), IOS(), CONCL()]}], brief=False)
