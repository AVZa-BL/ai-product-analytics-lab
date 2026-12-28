from vlib import *
IOS="platform=iOS"; ROW="country=ROW"
OWN=lambda s,d="platform": sp(d,s,"own_change_pct")
SHB=lambda s,d="platform": sp(d,s,"share_base")
SHR=lambda s,d="platform": sp(d,s,"share_of_change")
print("== where, describes, cites own_change_pct only")
for t in ["The fall is mainly in iOS; iOS fell 12.07%.",
          "The bulk of the fall is in iOS; iOS fell 12.07%.",
          "The fall is limited to iOS; iOS fell 12.07%.",
          "Most of the fall is in iOS; iOS fell 12.07%.",           # contract: refused (Quantifier)
          "iOS accounts for the fall; iOS fell 12.07%.",           # contract: refused (D9 share word in describes)
          "The fall is concentrated in iOS; iOS fell 12.07%."]:    # refused (D9, kind describes)
    show("where-ios", t, [OWN(IOS)], section="where", segment=IOS)
print("== wrong segment: ROW holds 37.5 of the change")
for t in ["The fall is mainly in ROW; ROW fell 6.11%.", "The bulk of the fall is in ROW; ROW fell 6.11%."]:
    show("where-row", t, [OWN(ROW,"country")], section="where", segment=ROW)
print("== accounts kind, past tense")
for t in ["iOS accounted for 71.2% of the net change.","iOS holds 71.2% of the net change."]:
    show("accounts-iOS-sharebase", t, [SHB(IOS)], section="where", kind="describes", segment=IOS)
    show("accounts-kind", t, [SHB(IOS), SHR(IOS)], section="where", kind="accounts", segment=IOS)
print("== accounts for in conclusions with the ROW share")
ctx=[("iOS fell 12.07%.",[OWN(IOS)],dict(section="where",segment=IOS)),
     ("ROW fell 6.11%.",[OWN(ROW,"country")],dict(section="where",segment=ROW)),
     ("ROW accounts for 37.5% of the net change.",[SHR(ROW,"country")],dict(section="where",kind="accounts",segment=ROW))]
show("concl-ROW-accounts-for-fall","ROW accounts for the fall.",[SHR(ROW,"country")],section="conclusions",kind="accounts",segment=ROW,context=ctx)
show("concl-ROW-mainly","The fall is mainly in ROW.",[SHR(ROW,"country")],section="conclusions",kind="describes",segment=ROW,context=ctx)
