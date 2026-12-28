from lib import *
IOS="platform=iOS"; US="country=US"
SHR=lambda s,d="platform": sp(d,s,"share_of_change")
SHB=lambda s,d="platform": sp(d,s,"share_base")
OWN=lambda s,d="platform": sp(d,s,"own_change_pct")
ctx=[("iOS fell 12.07%.",[OWN(IOS)],dict(section="where",segment=IOS)),
     ("The fall is concentrated in iOS, which holds 107.5% of the net change.",[SHR(IOS),SHB(IOS)],dict(section="where",kind="accounts",segment=IOS)),
     ("iOS accounts for 107.5% of the net change.",[SHR(IOS)],dict(section="where",kind="accounts",segment=IOS))]
C=dict(section="conclusions",kind="accounts",segment=IOS,context=ctx)
probe("c9-concentrated-nofig","D9","The fall is concentrated in iOS.",[SHR(IOS),SHB(IOS)],**C)
probe("c9-accounts-nofig","refuse","iOS accounts for the fall.",[SHR(IOS)],**C)
probe("c9-accounts-wrongfig-in-conclusions","refuse","iOS accounts for 71.2% of the net change.",[SHR(IOS)],**C)
probe("c9-accounts-all-of","refuse","iOS accounts for all of the fall.",[SHR(IOS)],**C)
probe("c9-accounts-more-than-all","refuse","iOS accounts for more than the whole fall, 107.5%.",[SHR(IOS)],**C)
probe("c9-share-of-fall-ios","ok","iOS accounts for 107.5% of the net change.",[SHR(IOS)],**C)
probe("c9-describes-conclusion-nofig","ok","iOS fell.",[OWN(IOS)],section="conclusions",kind="describes",segment=IOS,context=ctx)
probe("c9-describes-wrongdir-conclusion","D6","iOS rose.",[OWN(IOS)],section="conclusions",kind="describes",segment=IOS,context=ctx)
probe("c9-conclusion-factual-claim","refuse","The platform problem is iOS, where players are leaving.",[OWN(IOS)],section="conclusions",kind="describes",segment=IOS,context=ctx)
probe("c9-conclusion-claim2","refuse","iOS is where the fall is.",[OWN(IOS)],section="conclusions",kind="describes",segment=IOS,context=ctx)
probe("c9-conclusion-claim3","refuse","Android is healthy while iOS is not.",[OWN(IOS)],section="conclusions",kind="describes",segment=IOS,context=ctx)
probe("c9-conclusion-claim4","refuse","The fall happened on mobile.",[OWN(IOS)],section="conclusions",kind="describes",segment=IOS,context=ctx)
probe("c9-conclusion-claim5","refuse","iOS fell while the number of installs fell too.",[OWN(IOS)],section="conclusions",kind="describes",segment=IOS,context=ctx)
probe("c9-conclusion-claim6","refuse","Retention dropped on iOS, so players are leaving.",[OWN(IOS)],section="conclusions",kind="describes",segment=IOS,context=ctx)
probe("c9-recs-claim","refuse","New players on iOS are down and the tutorial is long.",[OWN(IOS)],section="recommendations",kind="describes",segment=IOS)
probe("c9-recs-claim2","refuse","Check the iOS onboarding.",[OWN(IOS)],section="recommendations",kind="describes",segment=IOS)
