from lib import *
R = rows("reasons")
HOLD = next(r for r in R if r["id"]=="D16-order" and r["ok"])
HT = HOLD["text"]
def h(**exp):
    e = dict(HOLD["expect"]); e.update(exp); return dict(HOLD, expect=e)
show("X1 base", HOLD, True)
show("X2 expect.segment Android (sentence is iOS)", h(segment="platform=Android"), False)
show("X3 expect.segment all", h(segment="all"), False)
show("X4 expect.metric other metric", h(metric="D1 retention of installs"), False)
show("X5 expect.relation inside_range for a holdout", h(relation="inside_range"), False)
show("X6 expect.relation outside_range for a holdout", h(relation="outside_range"), False)
show("X7 expect.within_days 14 on a holdout (no line reads it)", h(within_days="14"), False)
RB = dict(HOLD, check="rollback", text=HT.replace("Run a holdout of iOS 3.4 for 10% of new iOS players for 2 weeks","Run a rollback of iOS 3.4 and read the move within 14 days"),
          cites=[c for c in HOLD["cites"] if "share_percent" not in c and "duration_weeks" not in c]+['parameters|name="within_days"|stat="list"'],
          expect=dict(HOLD["expect"], share_percent="none", duration_weeks="none", within_days="14", relation="inside_range"))
show("X8 rollback base", RB, True)
show("X9 rollback relation none", dict(RB, expect=dict(RB["expect"], relation="none")), False)
show("X10 rollback relation outside_range", dict(RB, expect=dict(RB["expect"], relation="outside_range")), False)
show("X11 rollback with share_percent 10 (unread)", dict(RB, expect=dict(RB["expect"], share_percent="10")), False)
show("X12 rollback with duration 2 (unread)", dict(RB, expect=dict(RB["expect"], duration_weeks="2")), False)
show("X13 rollback within 7 but text 14", dict(RB, expect=dict(RB["expect"], within_days="7")), False)
# predicts typed on a run_check
show("X14 run_check predicts rate_moves (any)", dict(HOLD, predicts="rate_moves_with_movement"), None)
show("X15 run_check predicts none", dict(HOLD, predicts="none"), None)
show("X16 run_check without predicts but segment all", dict(HOLD, segment="all"), None)
show("X17 run_check metric none", dict(HOLD, metric="none"), None)
# window
show("X18 windows W0", dict(HOLD, windows="W0"), None)
show("X19 windows none", dict(HOLD, windows="none"), None)
# section
show("X20 run_check in reasons section", dict(HOLD, section="reasons"), None)
show("X21 run_check in conclusions section", dict(HOLD, section="conclusions"), None)
show("X22 product_action free text in reasons section", dict(next(r for r in R if r["id"]=="D16-free" and r["ok"]), section="reasons"), None)
show("X23 product_action free text in conclusions", dict(next(r for r in R if r["id"]=="D16-free" and r["ok"]), section="conclusions"), None)
show("X24 product_action free text in what_moved", dict(next(r for r in R if r["id"]=="D16-free" and r["ok"]), section="what_moved"), None)
