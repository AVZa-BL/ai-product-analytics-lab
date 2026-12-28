from vlib import *
IOS="platform=iOS"; AND="platform=Android"
OWN=lambda s,d="platform": sp(d,s,"own_change_pct")
print("== R1-06 role swaps (cites hold every figure)")
c=[sp("platform",IOS,"base"),sp("platform",IOS,"current")]
show("swap","iOS had 4,048.1 players this week, against 3,559.7 in the base week.",c,section="where",segment=IOS)
show("ok  ","iOS had 3,559.7 players this week, against 4,048.1 in the base week.",c,section="where",segment=IOS)
c=[mv("base"),mv("current"),mv("change_pct")]
show("rose-swapped","Daily active players rose from 5,234.4 to 5,688.7.",c)
show("fell-swapped","Daily active players fell 7.99% from 5,234.4 to 5,688.7.",c)
show("ok","Daily active players fell 7.99% from 5,688.7 to 5,234.4.",c)
c=[sp("platform",IOS,"share_base")]
show("share-role","iOS holds 71.2% of the net change.",c,section="where",segment=IOS)
c=[sp("platform",IOS,"share_of_change")]
show("share-role2","iOS had a base share of 107.5%.",c,section="where",segment=IOS)
print("== R1-07 fall verbs vs a rise (Android +2.08)")
for v in ["shrank","slid","slipped","dipped","eased","sank","contracted","weakened","diminished"]:
    show("verb", f"Android {v} 2.08%.", [OWN(AND)], section="where", segment=AND)
for v in ["fell","dropped","lost","decreased","declined"]:
    show("listed", f"Android {v} 2.08%.", [OWN(AND)], section="where", segment=AND)
print("== R1-07 against a fall (iOS -12.07): unlisted verb with an unsigned figure")
for v in ["shrank","slid","rose","fell"]:
    show("verb-vs-fall", f"iOS {v} 12.07%.", [OWN(IOS)], section="where", segment=IOS)
