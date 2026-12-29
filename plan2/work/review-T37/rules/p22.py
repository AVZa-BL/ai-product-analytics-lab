from probe import *
TOT = [0, 0]
def S(label, want, text, cites, fx="case", **f):
    ok, out = show(label, want, text, cites, fx, **f)
    TOT[0] += 1; TOT[1] += (not ok)
M = dict(metric=D1, age="1", segment="all", windows="W1")
EFF = [mov("change_pp"), spl("mix_effect_pp"), spl("rate_effect_pp"), DEF()]
B = "By platform, the marginal change of -2.08 pp in D1 retention of installs is {} a mix effect of -2.99 pp, with a rate effect of +0.91 pp."
S("ws-purely", "fail", B.format("purely"), EFF, **M)
S("ws-purely-nbsp", "fail", B.format("purely").replace("is purely", "is\u00a0purely"), EFF, **M)
S("ws-pure-mix-nbsp", "fail", B.format("pure").replace("pure a mix", "pure\u00a0mix").replace("is pure", "is a pure"), EFF, **M)
S("ws-no-mix-effect-doublespace", "fail", "By platform, the marginal change of -2.08 pp in D1 retention of installs has no  mix effect of -2.99 pp, with a rate effect of +0.91 pp.", EFF, **M)
S("ws-no-mix-effect-nbsp", "fail", "By platform, the marginal change of -2.08 pp in D1 retention of installs has no\u00a0mix effect of -2.99 pp, with a rate effect of +0.91 pp.", EFF, **M)
S("ws-no-mix-effect-newline", "fail", "By platform, the marginal change of -2.08 pp in D1 retention of installs has no\nmix effect of -2.99 pp, with a rate effect of +0.91 pp.", EFF, **M)
S("ws-zerowidth", "fail", "By platform, the marginal change of -2.08 pp in D1 retention of installs is pure\u200bly a mix effect of -2.99 pp, with a rate effect of +0.91 pp.", EFF, **M)
S("ws-D1-fullwidth-age", "fail", "\uff24\uff17 retention of installs fell 2.08 pp between the two windows.", [mov("change_pp"), DEF()], **M)
S("ws-two-ages-nbsp", "fail", "D1 retention fell more than D7\u00a0retention.", [mov("change_pp"), DEF()], **M)
S("ws-distinguishable-nbsp", "fail", "The change of -2.08 pp in D1 retention of installs is distinguishable\u00a0from sampling noise.", [mov("change_pp"), DEF()], **M)
S("ws-distinguishable-double", "fail", "The change of -2.08 pp in D1 retention of installs is distinguishable  from sampling noise.", [mov("change_pp"), DEF()], **M)
S("ws-binomial-case", "fail", "The change of -2.08 pp in D1 retention of installs has Binomial Noise Only.", [mov("change_pp"), DEF()], **M)
print(TOT)
