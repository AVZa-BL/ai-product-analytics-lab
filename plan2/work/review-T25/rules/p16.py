from lib import *
IOS="platform=iOS"; AND="platform=Android"
SHR=lambda s,d="platform": sp(d,s,"share_of_change")
SHB=lambda s,d="platform": sp(d,s,"share_base")
A=dict(section="where",kind="describes",segment=IOS)
# registered share phrases in other forms, quoting a wrong share (share_base 71.2 as share of the change)
for t in ["iOS accounted for 71.2% of the net change.","iOS is accounting for 71.2% of the net change.","iOS was concentrated in 71.2% of the net change.","iOS holds 71.2% of the net change.","iOS contributed 71.2% of the net change.","iOS makes up 71.2% of the net change.","iOS represents 71.2% of the net change.","iOS is responsible for 71.2% of the net change.","iOS delivers 71.2% of the net change.","The fall is concentrated on iOS, which holds 71.2% of the net change.","iOS covers 71.2% of the net change."]:
    probe("sh-"+t[:38].replace(" ","_"),"refuse",t,[SHB(IOS)],**A)
print("-- Android withheld share (should be unsayable) with tense variants")
for t in ["Android accounted for 100% of the net change.","Android offset part of the fall.","Android offset the fall.","Android is offsetting the fall.","Android's rise offset part of iOS's fall.","Android was concentrated in the rise."]:
    probe("sh-and-"+t[:38].replace(" ","_"),"refuse",t,[OWN(AND) if False else sp("platform",AND,"own_change_pct")],section="where",kind="describes",segment=AND)
