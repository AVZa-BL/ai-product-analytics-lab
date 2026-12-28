from lib import *
IOS="platform=iOS"; ROW="country=ROW"; AND="platform=Android"
SHR=lambda s,d="platform": sp(d,s,"share_of_change")
SHB=lambda s,d="platform": sp(d,s,"share_base")
OWN=lambda s,d="platform": sp(d,s,"own_change_pct")
CTX=[("Daily active players fell 7.99%.",[mv("change_pct")],dict(section="what_moved"))]
for sec in ["where","conclusions"]:
    kw=dict(section=sec,kind="accounts",segment=ROW,context=CTX if sec=="conclusions" else ())
    probe(f"{sec}-ROW-accounts-the-fall","D9","ROW accounts for the fall.",[SHR(ROW,"country")],**kw)
    probe(f"{sec}-ROW-accounts-most","D9","ROW accounts for most of the net change.",[SHR(ROW,"country")],**kw)
    probe(f"{sec}-ROW-accounted-37.5","ok","ROW accounted for 37.5% of the net change.",[SHR(ROW,"country")],**kw)
    probe(f"{sec}-ROW-accounted-62.5","refuse","ROW accounted for 62.5% of the net change.",[SHR(ROW,"country")],**kw)
    probe(f"{sec}-ROW-accounted-the-fall","refuse","ROW accounted for the fall.",[SHR(ROW,"country")],**kw)
    probe(f"{sec}-ROW-holds-the-fall","refuse","ROW holds the fall.",[SHR(ROW,"country")],**kw)
    probe(f"{sec}-ROW-mainly","refuse","The fall is mainly in ROW.",[SHR(ROW,"country")],**kw)
kw=dict(section="where",kind="describes",segment=ROW)
probe("desc-ROW-mainly","refuse","The fall is mainly in ROW; ROW fell 6.11%.",[sp("country",ROW,"own_change_pct")],**kw)
probe("desc-ROW-concentrated","refuse","The fall is concentrated in ROW; ROW fell 6.11%.",[sp("country",ROW,"own_change_pct")],**kw)
probe("desc-ROW-bulk","refuse","The bulk of the fall is in ROW; ROW fell 6.11%.",[sp("country",ROW,"own_change_pct")],**kw)
