from lib import *
from analyst_iv_diagnose import tables
R = rows("reasons")
RB_base = next(r for r in R if r["id"]=="D16-order" and r["ok"])
fx = fixture(RB_base["fixture"])
print("closed.metrics", fx.closed.metrics, "segments", fx.closed.segments[:8])
RB = dict(RB_base, check="rollback", text=RB_base["text"].replace("Run a holdout of iOS 3.4 for 10% of new iOS players for 2 weeks","Run a rollback of iOS 3.4 and read the move within 14 days"),
          cites=[c for c in RB_base["cites"] if "share_percent" not in c and "duration_weeks" not in c]+['parameters|name="within_days"|stat="list"'],
          expect=dict(RB_base["expect"], share_percent="none", duration_weeks="none", within_days="14", relation="inside_range"))
for label, ex in [("honest", {}), ("segment all", {"segment": "all"}), ("segment Android", {"segment": "platform=Android"})]:
    row = dict(RB, expect=dict(RB["expect"], **ex))
    res = H.run(row)
    print(label, "->", "PASS" if not res else res[:1])
    s = H.typed(row).sentences[-1]
    print("   support line:", tables.support_line(s, fall=True))
for m in fx.closed.metrics:
    row = dict(RB, expect=dict(RB["expect"], metric=m))
    res = H.run(row)
    print("metric", m, "->", "PASS" if not res else [str(p)[:100] for p in res][:1])
