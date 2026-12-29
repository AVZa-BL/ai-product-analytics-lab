from probe import *
TOT = [0, 0]
def S(label, want, text, cites, fx="case", **f):
    ok, out = show(label, want, text, cites, fx, **f)
    TOT[0] += 1; TOT[1] += (not ok)
IOSF = dict(metric=D1, age="1", segment=IOS, windows="W1")
SHI = [spl("share_base", seg=IOS), spl("share_current", seg=IOS), DEF()]
for v in ["shifted toward", "shifted towards", "Shifted toward"]:
    S(f"aud-{v}", "fail", f"The audience {v} iOS: its share of installs fell from 61.7% to 45.6%.", SHI, **IOSF)
S("aud-towards-noaudience", "fail", "Installs shifted towards iOS: its share of installs fell from 61.7% to 45.6%.", SHI, **IOSF)
S("aud-toward-noaudience", "fail", "Installs shifted toward iOS: its share of installs fell from 61.7% to 45.6%.", SHI, **IOSF)
S("aud-ok", "pass", "The audience shifted toward Android: its share of installs rose from 38.3% to 54.4%.", [spl("share_base", seg=AND), spl("share_current", seg=AND), DEF()], metric=D1, age="1", segment=AND, windows="W1")
S("aud-towards-ok", "pass", "The audience shifted towards Android: its share of installs rose from 38.3% to 54.4%.", [spl("share_base", seg=AND), spl("share_current", seg=AND), DEF()], metric=D1, age="1", segment=AND, windows="W1")
# shifted toward with equal share? (can't: ledger fixed). With 'audience' wording only and falling share
S("aud-shrank", "pass", "The audience of iOS shrank: its share of installs fell from 61.7% to 45.6%.", SHI, **IOSF)
# mix shift with dimension missing and share rose; marginal missing
S("mixshift-ok", "pass", "The mix shift reached Android: its share of installs rose from 38.3% to 54.4%.", [spl("share_base", seg=AND), spl("share_current", seg=AND), DEF()], metric=D1, age="1", segment=AND, windows="W1")
print(TOT)
