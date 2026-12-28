from lib import *
R = rows("reasons")
BASE = next(r for r in R if r["id"]=="D15" and r["ok"] and r["cause_kind"]=="release_content")
fx = fixture("ratio")
print("relation entries in ratio:", sum(e.location.startswith("relation") for e in fx.ledger), "event entries:", sum(e.location.startswith("event") for e in fx.ledger))
nrel = [c for c in BASE["cites"] if not c.startswith("relation")]
show("RA1 hypothesis ev5, ratio fixture, no relation exists", dict(BASE, fixture="ratio", cites=nrel), True)
show("RA2 same, with relation cite (does not exist)", dict(BASE, fixture="ratio"), None)
show("RA3 coincides frame F1 in ratio (no relation entries)", mk("iOS 3.4 is dated 2026-11-19.", [ev()], fixture="ratio"), None)
show("RA4 coincides F3 lowercase in ratio", mk("iOS 3.4 precedes the onset of iOS by 4 days.", [ev()], fixture="ratio"), False)
show("RA5 coincides F3 UPPER in ratio", mk("iOS 3.4 PRECEDES THE ONSET OF iOS by 4 days.", [ev()], fixture="ratio"), False)
show("RA6 coincides F3 with the double space in ratio", mk("iOS 3.4 precedes  the onset of iOS by 4 days.", [ev()], fixture="ratio"), False)
