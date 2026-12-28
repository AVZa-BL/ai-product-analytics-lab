from vlib import *
IOS="platform=iOS"; CROSS="platform=iOS;country=US"
OWN=lambda s,d="platform": sp(d,s,"own_change_pct")
print("== R1-08 singling out (no event declared) ")
for t in ["Only iOS fell 12.07%.","iOS alone fell 12.07%.","iOS is the sole platform that fell 12.07%.",
          "iOS is the only platform where players fell 12.07%.","The only platform that fell 12.07% is iOS."]:
    show("single", t, [OWN(IOS)], section="where", segment=IOS)
print("== R1-09 connectives/evaluation")
for t in ["iOS fell 12.07%, which is concerning.","iOS fell 12.07%, hence the fall.","iOS fell 12.07%, therefore players are leaving."]:
    show("conn", t, [OWN(IOS)], section="where", segment=IOS)
print("== R1-10 crossed cell naming one value; p_min as p=")
show("cross-1val","iOS fell 11.54%.",[sp("(crossed)",CROSS,"own_change_pct")],section="where",segment=CROSS)
show("cross-2val","iOS fell 11.54% in the US.",[sp("(crossed)",CROSS,"own_change_pct")],section="where",segment=CROSS)
show("cross-wrongval","Android fell 11.54% in the US.",[sp("(crossed)",CROSS,"own_change_pct")],section="where",segment=CROSS)
show("p=","The change of -7.99% has p = 0.0769.",[rg("current"),rg("p_min")],section="range")
show("p-phrase","The change of -7.99% is the smallest p this check can give: 0.0769.",[rg("current"),rg("p_min")],section="range")
show("year","Daily active players fell 7.99% in 2026.",[mv("change_pct")],section="what_moved")
