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
# A: two repairs needed, third answer clean
go("A_two_repairs", G, [{"sentences": [MOVED(), IOS_WRONG(), CONCL()]}, {"sentences": [MOVED(), IOS_WRONG(), CONCL()]}, {"sentences": [MOVED(), IOS(), CONCL()]}])
# B: never gets clean
go("B_never_clean", G, [{"sentences": [MOVED(), IOS_WRONG(), US(), CONCL()]}] * 3)
# C: cascade: body sentence with wrong figure is the only one citing 'base'/'current'?  conclusion cites change_pct only; S1 cites change_pct too
S1 = sent("what_moved", "Daily active players fell 7.90%.", [MOV("change_pct")])
go("C_cascade", G, [{"sentences": [S1, IOS(), CONCL()]}] * 3)
# D: empty answer, then empty twice; and empty then good
go("D_empty_x3", G, [{"sentences": []}] * 3)
go("D2_empty_then_good", G, [{"sentences": []}, {"sentences": [MOVED(), IOS(), CONCL()]}])
# D3: everything dropped
go("D3_all_dropped", G, [{"sentences": [S1]}] * 3)
# E: wrong stage answers
go("E1_draft_gets_mapping", G, [GOOD_MAPPING] * 3)
go("E2_mapping_gets_draft", [{"sentences": [MOVED()]}], [{"sentences": [MOVED(), IOS(), CONCL()]}])
# F: premise fails (garbage x3 / used up)
go("F1_premise_garbage", ["not json"] * 3, [{"sentences": [MOVED()]}])
go("F2_premise_once_garbage_then_ok", ["not json", GOOD_MAPPING], [{"sentences": [MOVED(), IOS(), CONCL()]}])
# G: no brief, replay holds a mapping that must stay unused
go("G_no_brief", G, [{"sentences": [MOVED(), IOS(), CONCL()]}], brief=False)
