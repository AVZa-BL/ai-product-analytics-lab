from probe import *
TOT = [0, 0]
def S(label, want, text, cites, fx="case", **f):
    ok, out = show(label, want, text, cites, fx, **f)
    TOT[0] += 1; TOT[1] += (not ok)
M = dict(metric=D1, age="1", segment="all", windows="W1")
EFF = [mov("change_pp"), spl("mix_effect_pp"), spl("rate_effect_pp"), DEF()]
B = "By platform, D1 retention of installs fell 2.08 pp: a marginal mix effect of -2.99 pp and a marginal rate effect of +0.91 pp"
# reversal in a wording the form does not catch, no reversal entry cited
for lab, tail in [("even-though", ", even though the rate rose in both platforms."),
                  ("while", ", while the rate rose in both platforms."),
                  ("despite", ", despite a rising rate in both platforms."),
                  ("though", ", though the rate rose in each platform."),
                  ("although-in-all", ", although the rate rose in all platforms."),
                  ("although-in-both-the-platforms", ", although the rate rose in both the platforms."),
                  ("although-the-rates-rose", ", although the rates rose in both platforms."),
                  ("although-rate-increased", ", although the rate increased in both platforms."),
                  ("although-rate-improved", ", although the rate improved in both platforms."),
                  ("capital", ", Although the Rate Rose in Both platforms.")]:
    S("rev2-"+lab, "fail", B + tail, EFF, **M)
S("rev2-pass-no-entry-needed-when-not-reversal", "pass", B + ".", EFF, **M)
# D10 words in segment sentences: with the single-effect cited
S("one-effect-mix-only-pass?", "fail", "By platform, the marginal mix effect is -2.99 pp.", [mov("change_pp"), spl("mix_effect_pp"), DEF()], **M)
S("no-marginal-single", "fail", "By platform, the mix effect is -2.99 pp.", [spl("mix_effect_pp"), DEF()], **M)
S("no-dimension-just-marginal", "fail", "The marginal mix effect is -2.99 pp and the marginal rate effect is +0.91 pp.", EFF, **M)
S("dim-wrong-word", "fail", "By region, the marginal mix effect is -2.99 pp and the marginal rate effect is +0.91 pp.", EFF, **M)
S("dim-in-plural", "pass", "By platforms, the marginal mix effect is -2.99 pp and the marginal rate effect is +0.91 pp.", EFF, **M)
S("dim-by-platform-caps", "pass", "By Platform, the marginal mix effect is -2.99 pp and the marginal rate effect is +0.91 pp.", EFF, **M)
S("marginal-caps", "pass", "By platform, the Marginal mix effect is -2.99 pp and the Marginal rate effect is +0.91 pp.", EFF, **M)
# false-fail probes: plain sentences with the words in unrelated senses, effects cited
S("ff-purely-unrelated", "pass?", "By platform, the marginal mix effect is -2.99 pp and the marginal rate effect is +0.91 pp, as only 2 platforms exist.", EFF, **M)
S("ff-only-platform", "pass?", "By platform, the marginal mix effect is -2.99 pp (the only platform with a share loss is iOS) and the marginal rate effect is +0.91 pp.", EFF, **M)
print(TOT)
