from probe import *
TOT = [0, 0]
def S(label, want, text, cites, fx="case", **f):
    ok, out = show(label, want, text, cites, fx, **f)
    TOT[0] += 1; TOT[1] += (not ok)
M = dict(metric=D1, age="1", segment="all", windows="W1")
LK, LM = L("looks", stat="k"), L("looks", stat="m")
INT = [ret("newcombe_low"), ret("newcombe_high"), ret("interval_level")]
BASE = [mov("change_pp"), DEF()] + INT + [LM, LK]
T = "The change of -2.08 pp in D1 retention of installs is distinguishable from sampling noise (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95% level; 3 of 7 looks exceeded)."
S("dist-pass", "pass", T, BASE, **M)
S("dist-notdist-interval-excludes-zero", "fail", T.replace("is distinguishable", "is not distinguishable"), BASE, **M)  # false claim: interval -3.92..-0.24 excludes 0
S("dist-no-binomial", "fail", T.replace("binomial noise only; ", ""), BASE, **M)
S("dist-no-interval-cite", "fail", T, [mov("change_pp"), DEF(), LM, LK], **M)
S("dist-no-k", "fail", T, [mov("change_pp"), DEF()] + INT + [LM], **M)
S("dist-no-m", "fail", T, [mov("change_pp"), DEF()] + INT + [LK], **M)
S("dist-no-looks-no-phrase", "fail", T.replace("; 3 of 7 looks exceeded", ""), [mov("change_pp"), DEF()] + INT, **M)
S("dist-k-m-swapped", "fail", T.replace("3 of 7 looks", "7 of 3 looks"), BASE, **M)
S("dist-k-m-wrong", "fail", T.replace("3 of 7 looks", "4 of 7 looks"), BASE, **M)
S("dist-chance", "fail", "The change of -2.08 pp in D1 retention of installs is distinguishable from chance (Newcombe interval -3.92 to -0.24 pp at the 95% level).", [mov("change_pp"), DEF()] + INT, **M)
S("dist-beyond-sampling-error", "fail", "The change of -2.08 pp in D1 retention of installs lies beyond sampling error (Newcombe interval -3.92 to -0.24 pp at the 95% level).", [mov("change_pp"), DEF()] + INT, **M)
S("dist-statistically", "fail", "The change of -2.08 pp in D1 retention of installs is statistically distinguishable (Newcombe interval -3.92 to -0.24 pp at the 95% level).", [mov("change_pp"), DEF()] + INT, **M)
S("dist-excludes-zero", "fail", "The Newcombe interval of -3.92 to -0.24 pp for D1 retention of installs excludes zero at the 95% level.", [mov("change_pp"), DEF()] + INT, **M)
S("dist-indist", "fail", "The change of -2.08 pp in D1 retention of installs is indistinguishable from sampling noise (binomial noise only).", [mov("change_pp"), DEF()] + INT, **M)
S("dist-notdist-no-binomial", "fail", "The change of -2.08 pp in D1 retention of installs is not distinguishable from sampling noise.", [mov("change_pp"), DEF()] + INT + [LM, LK], **M)
# segment: iOS interval contains 0 (-1.54..+4.56 at 97.5)
IOSM = dict(metric=D1, age="1", segment=IOS, windows="W1")
SEGD = [spl("rate_change_pp", seg=IOS), DEF()] + [ret("newcombe_low", seg=IOS), ret("newcombe_high", seg=IOS), ret("interval_level", seg=IOS)] 
SEGD = [c if "dim" in c else c for c in SEGD]
def rseg(stat, seg): return L("retention", metric=D1, win="W1", dim="platform", seg=seg, age="1", stat=stat)
SEGD = [spl("rate_change_pp", seg=IOS), DEF(), rseg("newcombe_low", IOS), rseg("newcombe_high", IOS), rseg("interval_level", IOS), LM, LK]
S("seg-dist-iOS-interval-includes-0", "fail", "The change of +1.51 pp in iOS D1 retention of installs is distinguishable from sampling noise (binomial noise only; Newcombe interval -1.54 to +4.56 pp at the 97.5% level; 3 of 7 looks exceeded).", SEGD, **IOSM)
S("seg-notdist-iOS-ok", "pass", "The change of +1.51 pp in iOS D1 retention of installs is not distinguishable from sampling noise (binomial noise only; Newcombe interval -1.54 to +4.56 pp at the 97.5% level; 3 of 7 looks exceeded).", SEGD, **IOSM)
# iOS sentence, citing the TOTAL's interval
SEGT = [spl("rate_change_pp", seg=IOS), DEF()] + INT + [LM, LK]
S("seg-dist-iOS-total-interval", "fail", "The change of +1.51 pp in iOS D1 retention of installs is distinguishable from sampling noise (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95% level; 3 of 7 looks exceeded).", SEGT, **IOSM)
# looks phrase
KL = [mov("change_pp"), DEF(), LM, LK]
S("looks-pass", "pass", "The change of -2.08 pp in D1 retention of installs is not clear: 3 of 7 looks exceeded.", [mov("change_pp"), DEF(), LM, LK], **M)
S("looks-m-only", "fail", "The change of -2.08 pp in D1 retention of installs came after 3 of 7 looks exceeded.", [mov("change_pp"), DEF(), LM], **M)
S("looks-k-only", "fail", "The change of -2.08 pp in D1 retention of installs: 3 of 7 looks exceeded.", [mov("change_pp"), DEF(), LK], **M)
S("looks-swapped", "fail", "The change of -2.08 pp in D1 retention of installs: 7 of 3 looks exceeded.", KL, **M)
S("looks-m-series", "fail", "The change of -2.08 pp in D1 retention of installs: 3 of 4 looks exceeded.", [mov("change_pp"), DEF(), L("looks", stat="m_series"), LK], **M)
S("looks-4of7", "fail", "The change of -2.08 pp in D1 retention of installs: 4 of 7 looks exceeded.", KL, **M)
S("looks-no-cites", "fail", "The change of -2.08 pp in D1 retention of installs: 3 of 7 looks exceeded.", [mov("change_pp"), DEF()], **M)
S("looks-with-range-and-m", "pass?", "The change of -2.08 pp in D1 retention of installs: 3 of 7 looks exceeded.", [mov("change_pp"), DEF(), LM, L("range", metric=D1, win="W1", seg="all", age="1", stat="n")], **M)
S("looks-paraphrase", "fail", "The change of -2.08 pp in D1 retention of installs exceeded the interval on 3 of 7 looks.", KL, **M)
S("looks-the", "fail", "The change of -2.08 pp in D1 retention of installs: 3 of the 7 looks exceeded.", KL, **M)
print(TOT)
