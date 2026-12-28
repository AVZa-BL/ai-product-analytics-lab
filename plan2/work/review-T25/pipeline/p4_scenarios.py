from lib import *
import json
exec(open(HERE/"p2_scenarios.py").read().split("G = [GOOD_MAPPING]")[0].split("from lib import *")[1])  # show, go

G = [GOOD_MAPPING]
rep_ok = write_replay("H_ok", mapping=G, drafts=[{"sentences": [MOVED(), IOS(), CONCL()]}])

# H1: --no-model with --replay -> exit 2
out = fresh("H1"); code, so, err = run("H1", command(out, "--no-model", replay=rep_ok)); show("H1 no-model+replay", code, so, err, out)
# H2: --no-model alone, with brief
out = fresh("H2"); code, so, err = run("H2", command(out, "--no-model")); show("H2 no-model with brief", code, so, err, out)
md, js = outputs(out)
print("   sentences", js["sentences"], "| verification", js["verification"], "| replay_origin", js["replay_origin"])
print("   headline", md.splitlines()[:5]); print("   mapping", section(md, "## Mapping")[-4:]); print("   prov", section(md, "## Provenance"))
print("   json mapping closed_sets", js["mapping"].get("closed_sets"), "| premise_state", js["mapping"].get("premise_state"), "| gates keys", list(js["gates"])[:6] if js["gates"] else None)
# H3: --no-model without brief
out = fresh("H3"); code, so, err = run("H3", command(out, "--no-model", brief=False)); show("H3 no-model no brief", code, so, err, out)
# H4: --no-model --model xxx (ignored)
out = fresh("H4"); code, so, err = run("H4", command(out, "--no-model", "--model", "whatever")); print("H4", code, err[-1][:60])

# I: replay file problems
for name, content in (("I1_missing", None), ("I2_notjson", "{nope"), ("I3_list", "[1]"), ("I4_stagekey_not_list", '{"draft": "x"}')):
    path = HERE / "replays" / f"{name}.json"
    if content is not None: path.write_text(content)
    out = fresh(name); code, so, err = run(name, command(out, replay=path)); print(f"=== {name}: exit {code}", err[-1][:200], "| out exists", out.exists())
# I5: misspelt stage key + extra keys: (main's reader accepts any key)
path = HERE/"replays"/"I5_misspelt.json"; path.write_text(json.dumps({"maping": [GOOD_MAPPING], "draft": []}))
out = fresh("I5"); code, so, err = run("I5", command(out, replay=path)); print("=== I5 misspelt key", code, err[-1][:200])

# K: header with a missing key -> questions (exit 5), with replay valid / replay missing / no replay
hdr = (HERE/"case"/"header.md").read_text().replace("current: 2026-11-23..2026-11-29\n", "")
(HERE/"case"/"header_nocurrent.md").write_text(hdr)
def cmd_with_header(out, header, replay=None, brief=True):
    case = HERE / "case"
    flags = ["--header", str(header), "--breakdown", str(case/"breakdown.csv")] + (["--brief", str(case/"brief.md")] if brief else [])
    if replay: flags += ["--replay", str(replay)]
    return ["diagnose", *flags, "--out", str(out)]
for name, replay in (("K1_questions_valid_replay", rep_ok), ("K2_questions_missing_replay", HERE/"replays"/"nope.json"), ("K3_questions_no_replay", None)):
    out = fresh(name); code, so, err = run(name, cmd_with_header(out, HERE/"case"/"header_nocurrent.md", replay)); show(name, code, so, err, out)
    md, js = outputs(out)
    if md: print("   headline", md.splitlines()[:4]); print("   prov", section(md, "## Provenance")); 
