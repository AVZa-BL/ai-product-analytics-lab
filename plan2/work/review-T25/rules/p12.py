from lib import *
from tests.test_verify_gates import gates_of
IOS="platform=iOS"
MV=[mv("change_pct")]
T="Daily active players fell 7.99%."
for sec in ["premise","what_moved","range","where","coincides","reasons","conclusions","recommendations"]:
    for kind in ["describes","accounts","coincides","hypothesis","acts"]:
        got=run(T,MV,section=sec,kind=kind,context=[(T,MV,{"section":"what_moved"})] if sec=="conclusions" else ())
        kinds_allowed={"premise":["describes"],"what_moved":["describes"],"range":["describes"],"where":["describes","accounts"],"coincides":["coincides","describes"],"reasons":["hypothesis"],"conclusions":["describes","accounts","coincides"],"recommendations":["describes","hypothesis","acts"]}[sec]
        refused=any(g.startswith("D5 kind") or "kind" in g.split(":")[0] for g in got)
        # report only mismatches vs contract table: allowed but accepted-all, or disallowed and no kind refusal
        mine=[g for g in got if g.startswith("D5") and "kind" in g]
        if (kind in kinds_allowed) == bool(mine):
            print("MISMATCH",sec,kind,"allowed" if kind in kinds_allowed else "disallowed",mine[:1],got[:2])
print("matrix done")
# window mixing
probe("w-mix","D5","Daily active players fell 7.99%, against a change of 0.14% in the base window.",[mv("change_pct"),rg("current","W0")],section="range")
probe("w-header-line-in-what_moved","D3","Daily active players fell 7.99% in 2026-W48.",[mv("change_pct"),"line 3"])
probe("w-header-line-in-premise","ok","The brief's window is 2026-11-23..2026-11-29, and the computed change is -7.99%.",["line 3",mv("change_pct")],section="premise")
# premise state
for st in ["none","no brief"]:
    g=gates_of(premise=st)
    probe("ps-"+st,"D18","The brief's 8% agrees with the computed -7.99% at its rounding.",[pr("size_agrees"),mv("change_pct")],section="premise",gates=g)
# unrelated premise cite in non-premise
probe("ps-premise-cite-in-where","D18","iOS ranks 1 among the platforms.",[sp("platform",IOS,"rank"),pr("size_agrees")],section="where",segment=IOS)
# metric mixing with a hand-made second metric
register("two_metrics",puts=[P(make("movement",metric="D1 retention of installs",win="W1",seg="all",stat="change_pp"),"-2.08",-2.08,"pp")])
probe("m-mix","D5","Daily active players fell 7.99% while D1 retention of installs changed by -2.08 pp.",[mv("change_pct"),mv("change_pp",metric="D1 retention of installs")],fixture="two_metrics")
probe("m-other-only","D5","D1 retention of installs changed by -2.08 pp.",[mv("change_pp",metric="D1 retention of installs")],fixture="two_metrics")
probe("m-other-declared","ok","D1 retention of installs changed by -2.08 pp.",[mv("change_pp",metric="D1 retention of installs")],fixture="two_metrics",metric="D1 retention of installs")
