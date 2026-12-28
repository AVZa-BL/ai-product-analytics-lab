from lib import *
# P1: sanity run of own draft: moved, ios, us, conclusion, with a good mapping, as a real subprocess
rep = write_replay("p1", mapping=[GOOD_MAPPING], drafts=[{"sentences": [MOVED(), IOS(), US(), CONCL()]}])
out = fresh("p1")
code, so, err = run("p1", command(out, replay=rep))
print("exit", code, "stdout", repr(so)); print("\n".join(err))
md, js = outputs(out)
print(js["status"], js["replay_origin"], [s["id"] for s in js["sentences"]], js["dropped"])
print("\n".join(section(md, "## Provenance")))
