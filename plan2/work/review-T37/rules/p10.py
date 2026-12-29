from probe import *
import probe
TOT = [0, 0]
def S(label, want, text, cites, fx="case", **f):
    ok, out = show(label, want, text, cites, fx, **f)
    TOT[0] += 1; TOT[1] += (not ok)

M = dict(metric=D1, age="1", segment="all", windows="W1")
EFF = [mov("change_pp"), spl("mix_effect_pp"), spl("rate_effect_pp"), DEF()]
REV = EFF + [spl("reversal"), spl("rate_term_pp", seg=IOS), spl("rate_term_pp", seg=AND)]
ANDROID = dict(metric=D1, age="1", segment=AND, windows="W1")
SH = [spl("share_base", seg=AND), spl("share_current", seg=AND), DEF()]

# --- mix / rate
S("mr-pass", "pass", "By platform, the marginal change of -2.08 pp in D1 retention of installs is a mix effect of -2.99 pp and a rate effect of +0.91 pp.", EFF, **M)
for i, w in enumerate(["purely", "entirely", "solely", "merely", "only", "just", "exclusively", "wholly", "completely", "simply", "mainly", "mostly", "all"]):
    S(f"mr-word-{w}", "fail", f"By platform, the marginal change of -2.08 pp in D1 retention of installs is {w} a mix effect of -2.99 pp, with a rate effect of +0.91 pp.", EFF, **M)
S("mr-no-mix", "fail", "By platform, the marginal change of -2.08 pp in D1 retention of installs has no mix effect of -2.99 pp and a rate effect of +0.91 pp.", EFF, **M)
S("mr-no-mix-plural", "fail", "By platform, there are no mix effects: the marginal change of -2.08 pp in D1 retention of installs is a rate effect of +0.91 pp.", EFF, **M)
S("mr-no-rate", "fail", "By platform, the marginal change of -2.08 pp in D1 retention of installs has no rate effect, only a mix effect of -2.99 pp.", EFF, **M)
S("mr-pure-mix-only", "fail", "By platform, the marginal change of -2.08 pp in D1 retention of installs is a pure mix effect of -2.99 pp and a rate effect of +0.91 pp.", EFF, **M)
S("mr-behaviour", "fail", "By platform, the marginal change of -2.08 pp in D1 retention of installs is a mix effect of -2.99 pp and a rate effect of +0.91 pp, so player behaviour did not change.", EFF, **M)
S("mr-whole-mix", "fail", "By platform, the marginal change of -2.08 pp in D1 retention of installs is a mix effect of -2.99 pp; the rest is a rate effect of +0.91 pp, which is all of the player behaviour.", EFF, **M)
# no effect entry cited: sentence is about a mix effect in its own words
CHG = [mov("change_pp"), DEF()]
S("mr-noeff-no-mix", "fail", "There is no mix effect in the change of -2.08 pp in D1 retention of installs.", CHG, **M)
S("mr-noeff-purely", "fail", "The change of -2.08 pp in D1 retention of installs is purely a mix effect.", CHG, **M)
S("mr-noeff-entirely", "fail", "The change of -2.08 pp in D1 retention of installs is entirely a rate effect.", CHG, **M)
S("mr-noeff-mixonly", "fail", "The change of -2.08 pp in D1 retention of installs is a mix effect.", CHG, **M)
S("mr-noeff-both", "fail", "The change of -2.08 pp in D1 retention of installs is a mix effect and a rate effect.", CHG, **M)
S("mr-noeff-no-platform-marginal", "fail", "The change of -2.08 pp in D1 retention of installs is a mix effect, not in what players do.", CHG, **M)
# effects cited but wording variants
S("mr-no-dim", "fail", "The marginal change of -2.08 pp in D1 retention of installs is a mix effect of -2.99 pp and a rate effect of +0.91 pp.", EFF, **M)
S("mr-no-marginal", "fail", "By platform, the change of -2.08 pp in D1 retention of installs is a mix effect of -2.99 pp and a rate effect of +0.91 pp.", EFF, **M)
S("mr-wrongdim", "fail", "By country, the marginal change of -2.08 pp in D1 retention of installs is a mix effect of -2.99 pp and a rate effect of +0.91 pp.", EFF, **M)
S("mr-dim-in-plural", "pass", "By platform, the marginal change of -2.08 pp in D1 retention of installs is a mix effect of -2.99 pp and a rate effect of +0.91 pp.", EFF, **M)
S("mr-only-mix-cited", "fail", "By platform, the marginal mix effect in D1 retention of installs is -2.99 pp.", [mov("change_pp"), spl("mix_effect_pp"), DEF()], **M)
S("mr-rate-only-cited", "fail", "By platform, the marginal rate effect in D1 retention of installs is +0.91 pp.", [mov("change_pp"), spl("rate_effect_pp"), DEF()], **M)

# --- audience / mix shift / shifted toward
S("sh-pass", "pass", "The audience shifted toward Android: its share of installs rose from 38.3% to 54.4%.", SH, **ANDROID)
S("sh-falling-ios", "fail", "The audience shifted toward iOS: its share of installs fell from 61.7% to 45.6%.", [spl("share_base", seg=IOS), spl("share_current", seg=IOS), DEF()], metric=D1, age="1", segment=IOS, windows="W1")
for i, v in enumerate(["towards", "toward", "shifting toward", "shifts toward", "shift toward", "moved toward", "moved towards", "swung toward", "tilted toward", "shifted to"]):
    S(f"sh-falling-ios-{v.replace(' ','_')}", "fail", f"The installs {v} iOS: its share of installs fell from 61.7% to 45.6%.", [spl("share_base", seg=IOS), spl("share_current", seg=IOS), DEF()], metric=D1, age="1", segment=IOS, windows="W1")
S("sh-audience-falling", "fail", "The audience of iOS shrank: its share of installs fell from 61.7% to 45.6%, a shift toward iOS.", [spl("share_base", seg=IOS), spl("share_current", seg=IOS), DEF()], metric=D1, age="1", segment=IOS, windows="W1")
S("sh-audience-no-shares", "fail", "The audience of Android grew.", [spl("share_base", seg=AND), DEF()], **ANDROID)
S("sh-mixshift-no-shares", "fail", "The mix shift reached Android.", [DEF()], **ANDROID)
S("sh-mixshift-shift-in-mix", "fail", "The platform mix changed toward Android, whose share of installs rose from 38.3% to 54.4%.", [spl("share_base", seg=AND), spl("share_current", seg=AND), DEF()], **ANDROID)
S("sh-audience-with-effect", "fail", "The audience shifted toward Android and this is the mix effect of -2.99 pp.", SH + [spl("mix_effect_pp")], **ANDROID)
S("sh-mixshift-wrong-direction-word", "fail", "The audience shifted toward Android: its share of installs fell from 38.3% to 54.4%.", SH, **ANDROID)
S("sh-share-other-seg", "fail", "The audience shifted toward Android: its share of installs rose from 38.3% to 54.4%.", [spl("share_base", seg=IOS), spl("share_current", seg=IOS), DEF()], **ANDROID)

# --- reversal
S("rev-pass", "pass", "By platform, D1 retention of installs fell 2.08 pp: a marginal mix effect of -2.99 pp and a marginal rate effect of +0.91 pp, although the rate rose in both platforms.", REV, **M)
for w in ["all platforms", "every platform", "each platform", "iOS and Android", "the two platforms", "either platform", "both of the platforms", "on both platforms", "both platform"]:
    S(f"rev-{w.replace(' ','_')}", "fail", f"By platform, D1 retention of installs fell 2.08 pp: a marginal mix effect of -2.99 pp and a marginal rate effect of +0.91 pp, although the rate rose in {w}.", REV, **M)
S("rev-fell-in-both", "fail", "By platform, D1 retention of installs fell 2.08 pp: a marginal mix effect of -2.99 pp and a marginal rate effect of +0.91 pp, although the rate fell in both platforms.", REV, **M)
S("rev-no-terms", "fail", "By platform, D1 retention of installs fell 2.08 pp: a marginal mix effect of -2.99 pp and a marginal rate effect of +0.91 pp, although the rate rose in both platforms.", EFF + [spl("reversal")], **M)
S("rev-one-term", "fail", "By platform, D1 retention of installs fell 2.08 pp: a marginal mix effect of -2.99 pp and a marginal rate effect of +0.91 pp, although the rate rose in both platforms.", EFF + [spl("reversal"), spl("rate_term_pp", seg=IOS)], **M)
S("rev-no-reversal", "fail", "By platform, D1 retention of installs fell 2.08 pp: a marginal mix effect of -2.99 pp and a marginal rate effect of +0.91 pp, although the rate rose in both platforms.", EFF + [spl("rate_term_pp", seg=IOS), spl("rate_term_pp", seg=AND)], **M)
S("rev-no-change", "fail", "By platform, a marginal mix effect of -2.99 pp and a marginal rate effect of +0.91 pp, although the rate rose in both platforms.", [spl("mix_effect_pp"), spl("rate_effect_pp"), spl("reversal"), spl("rate_term_pp", seg=IOS), spl("rate_term_pp", seg=AND), DEF()], **M)
S("rev-no-marginal", "fail", "By platform, D1 retention of installs fell 2.08 pp: a mix effect of -2.99 pp and a rate effect of +0.91 pp, although the rate rose in both platforms.", REV, **M)
S("rev-no-dim", "fail", "D1 retention of installs fell 2.08 pp: a marginal mix effect of -2.99 pp and a marginal rate effect of +0.91 pp, although the rate rose in both installs groups.", REV, **M)
S("rev-wrong-overall-verb", "fail", "By platform, D1 retention of installs rose 2.08 pp: a marginal mix effect of -2.99 pp and a marginal rate effect of +0.91 pp, although the rate rose in both platforms.", REV, **M)
S("rev-no-def", "fail", "By platform, D1 retention of installs fell 2.08 pp: a marginal mix effect of -2.99 pp and a marginal rate effect of +0.91 pp, although the rate rose in both platforms.", [c for c in REV if c != DEF()], **M)
S("rev-pure-word", "fail", "By platform, D1 retention of installs fell 2.08 pp: a marginal mix effect of -2.99 pp and a marginal rate effect of +0.91 pp, although the rate rose in both platforms; the fall is purely mix.", REV, **M)
print("TOTAL", TOT)
