from lib import *
ROW="country=ROW"
SHR=sp("country",ROW,"share_of_change"); OWN=sp("country",ROW,"own_change_pct")
ctx=[("ROW accounted for 37.5% of the net change.",[SHR],dict(section="where",kind="accounts",segment=ROW)),
     ("ROW fell 6.11%.",[OWN],dict(section="where",segment=ROW))]
C=dict(section="conclusions",kind="accounts",segment=ROW,context=ctx)
probe("c-ROW-accounts-the-fall","D9","ROW accounts for the fall.",[SHR],**C)
probe("c-ROW-accounted-the-fall","D9","ROW accounted for the fall.",[SHR],**C)
probe("c-ROW-mainly","D9","The fall is mainly in ROW.",[SHR],**C)
probe("c-ROW-37.5","ok","ROW accounts for 37.5% of the net change.",[SHR],**C)
probe("c-ROW-describes-mainly","refuse","The fall is mainly in ROW.",[OWN],section="conclusions",kind="describes",segment=ROW,context=ctx)
