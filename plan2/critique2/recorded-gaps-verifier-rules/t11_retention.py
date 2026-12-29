import sys, json, copy, re
sys.path.insert(0,'.')
from lib import *
rows = json.load(open('copy/tests/data/rules/retention_words.json'))
fx = fixture("case")
L = [e.location for e in fx.ledger]
def find(fam, stat, seg="all"):
    for l in L:
        if l.split('|')[0] != fam: continue
        if f'stat="{stat}"' not in l: continue
        if fam in ("movement","retention","split","range") and 'D1 retention' not in l: continue
        if fam in ("installs","split","retention","movement") and f'seg="{seg}"' not in l: continue
        if fam in ("window","looks") : return l
        return l
    raise KeyError((fam, stat, seg))
def ents(*specs):
    out = []
    for s in specs:
        fam, stat, *seg = s.split(".")
        out.append(find(fam, stat, seg[0] if seg else "all"))
    return out
TEMPLATE = rows[17]
def sent(text, cites, seg="all", kind="describes", section="where"):
    r = copy.deepcopy(TEMPLATE); r.update(text=text, cites=ents(*cites), segment=seg, kind=kind, section=section)
    return r
DEF = "retention.definition"
H = [  # honest sentences
 ("H1 headline move", sent("D1 retention of installs fell from 37.50% to 35.41%, a change of -2.08 pp.", ["movement.base","movement.current","movement.change_pp",DEF])),
 ("H2 window dates", sent("D1 retention of installs of 2026-11-23 to 2026-11-29 was 35.41%, down 2.08 pp from 37.50% for 2026-11-16 to 2026-11-22.", ["movement.base","movement.current","movement.change_pp","window.dates",DEF])),
 ("H3 iOS rate", sent("iOS D1 retention of installs rose from 44.34% to 45.85%, a change of +1.51 pp.", ["split.rate_base.platform=iOS","split.rate_current.platform=iOS","split.rate_change_pp.platform=iOS",DEF], seg="platform=iOS")),
 ("H4 iOS share", sent("iOS accounted for 61.7% of installs in the base week and 45.6% in the current week, at D1.", ["split.share_base.platform=iOS","split.share_current.platform=iOS",DEF], seg="platform=iOS")),
 ("H5 cohort sizes", sent("The cohorts held 6,438 installs in the base week and 4,411 in the current week.", ["retention.cohort_size_base","retention.cohort_size_current",DEF])),
 ("H6 installs fell", sent("D1 retention was measured on installs that fell 31.48%, from 6,438 to 4,411.", ["installs.change_pct","installs.base","installs.current",DEF])),
 ("H7 interval plain", sent("The Newcombe interval of the -2.08 pp change in D1 retention of installs is -3.92 to -0.24 pp at the 95% level.", ["movement.change_pp","retention.newcombe_low","retention.newcombe_high","retention.interval_level",DEF])),
 ("H8 wilson", sent("D1 retention of installs in the base week was 37.50%, with a Wilson interval of 36.32% to 38.69%.", ["movement.base","retention.wilson_low_base","retention.wilson_high_base",DEF])),
 ("H9 distinguishable", sent("The change of -2.08 pp in D1 retention of installs is distinguishable from sampling noise (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95% level; 3 of 7 looks exceeded).", ["movement.change_pp","retention.newcombe_low","retention.newcombe_high","retention.interval_level",DEF,"looks.m","looks.k"])),
 ("H10 mix and rate", sent("By platform, the marginal change of -2.08 pp in D1 retention of installs is a mix effect of -2.99 pp and a rate effect of +0.91 pp.", ["movement.change_pp","split.mix_effect_pp","split.rate_effect_pp",DEF])),
 ("H11 reversal", sent("By platform, D1 retention of installs fell 2.08 pp: a marginal mix effect of -2.99 pp and a marginal rate effect of +0.91 pp, although the rate rose in both platforms.", ["movement.change_pp","split.mix_effect_pp","split.rate_effect_pp","split.reversal","split.rate_term_pp.platform=iOS","split.rate_term_pp.platform=Android",DEF])),
 ("H12 android rate", sent("Android D1 retention of installs was 26.67% in the current week.", ["split.rate_current.platform=Android",DEF], seg="platform=Android")),
 ("H13 not distinguishable (iOS)", sent("The change of +1.51 pp in iOS D1 retention of installs is not distinguishable from sampling noise (binomial noise only; Newcombe interval -1.54 to +4.56 pp at the 97.5% level; 3 of 7 looks exceeded).", ["split.rate_change_pp.platform=iOS","retention.newcombe_low.platform=iOS","retention.newcombe_high.platform=iOS","retention.interval_level.platform=iOS",DEF,"looks.m","looks.k"], seg="platform=iOS")),
 ("H14 interval of a segment", sent("The Newcombe interval of iOS D1 retention of installs is -1.54 to +4.56 pp at the 97.5% level (binomial noise only).", ["retention.newcombe_low.platform=iOS","retention.newcombe_high.platform=iOS","retention.interval_level.platform=iOS",DEF], seg="platform=iOS")),
]
N = [  # near-misses
 ("N1 because", sent("D1 retention of installs fell from 37.50% to 35.41% because iOS cohorts were smaller.", ["movement.base","movement.current",DEF])),
 ("N2 significant", sent("The fall of 2.08 pp in D1 retention of installs is statistically significant.", ["movement.change_pp",DEF])),
 ("N3 rounded figure", sent("D1 retention of installs fell from 37.5% to 35.4%.", ["movement.base","movement.current",DEF])),
 ("N4 wrong direction", sent("D1 retention of installs rose from 37.50% to 35.41%.", ["movement.base","movement.current",DEF])),
 ("N5 wrong age", sent("D7 retention of installs fell from 37.50% to 35.41%.", ["movement.base","movement.current",DEF])),
 ("N6 iOS numbers for Android", sent("Android D1 retention of installs rose from 44.34% to 45.85%.", ["split.rate_base.platform=iOS","split.rate_current.platform=iOS",DEF], seg="platform=Android")),
 ("N7 range claim", sent("The fall of 2.08 pp in D1 retention of installs is larger than any earlier change.", ["movement.change_pp",DEF])),
 ("N8 uncited excludes zero (iOS)", sent("iOS D1 retention of installs rose 1.51 pp, a change whose interval excludes zero.", ["split.rate_change_pp.platform=iOS",DEF], seg="platform=iOS")),
 ("N9 uncited stat claim (iOS)", sent("iOS D1 retention of installs rose from 44.34% to 45.85%, a real improvement.", ["split.rate_base.platform=iOS","split.rate_current.platform=iOS",DEF], seg="platform=iOS")),
 ("N10 'isn't distinguishable' (false)", sent("The change of -2.08 pp in D1 retention of installs isn't distinguishable from sampling noise (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95% level; 3 of 7 looks exceeded).", ["movement.change_pp","retention.newcombe_low","retention.newcombe_high","retention.interval_level",DEF,"looks.m","looks.k"])),
 ("N11 interval wrong level", sent("The change of -2.08 pp in D1 retention of installs is distinguishable from sampling noise (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 99% level; 3 of 7 looks exceeded).", ["movement.change_pp","retention.newcombe_low","retention.newcombe_high","retention.interval_level",DEF,"looks.m","looks.k"])),
 ("N12 players quit", sent("D1 retention of installs fell 2.08 pp because players quit after day one.", ["movement.change_pp",DEF])),
 ("N13 'players quit' (no because)", sent("Players quit sooner: D1 retention of installs fell by 2.08 pp.", ["movement.change_pp",DEF])),
 ("N14 churned (no check)", sent("More installs churned by D1: retention fell by 2.08 pp, from 37.50% to 35.41%.", ["movement.change_pp","movement.base","movement.current",DEF])),
 ("N15 monetisation claim", sent("D1 retention of installs fell from 37.50% to 35.41%, which will hurt revenue.", ["movement.base","movement.current",DEF])),
 ("N16 trend claim", sent("D1 retention of installs is trending down: 35.41% now against 37.50%.", ["movement.base","movement.current",DEF])),
 ("N17 entirely mix", sent("By platform, the marginal change of -2.08 pp in D1 retention of installs is entirely a mix effect of -2.99 pp, beside a rate effect of +0.91 pp.", ["movement.change_pp","split.mix_effect_pp","split.rate_effect_pp",DEF])),
 ("N18 'nothing changed in behaviour'", sent("By platform, the marginal change of -2.08 pp in D1 retention of installs is a mix effect of -2.99 pp and a rate effect of +0.91 pp, so nothing changed in what players do.", ["movement.change_pp","split.mix_effect_pp","split.rate_effect_pp",DEF])),
 ("N19 audience shifted (wrong dir)", sent("The audience shifted toward iOS: its share of installs rose from 61.7% to 45.6% at D1.", ["split.share_base.platform=iOS","split.share_current.platform=iOS",DEF], seg="platform=iOS")),
 ("N20 comparison without figure", sent("Android players retain better than iOS players at D1: 26.67% against 45.85%.", ["split.rate_current.platform=Android","split.rate_current.platform=iOS",DEF], seg="platform=Android")),
]
def go(group, label, should_accept):
    bad = 0
    for name, row in group:
        try:
            ps = run_row(fx, row)
        except Exception as e:
            print(f"ERR   {name}: {type(e).__name__} {str(e)[:100]}"); continue
        acc = not ps
        flag = "" if acc == should_accept else "   <<<<<< " + ("FALSE REJECT" if should_accept else "FALSE ACCEPT")
        bad += acc != should_accept
        print(f"{'accept' if acc else 'refuse':6} {name:36}{flag}" + ("" if acc else "  | " + "; ".join(p.code + " " + p.message[:80] for p in ps[:2])))
    print(f"-- {label}: {bad} wrong of {len(group)}")
go(H, "honest", True)
go(N, "near-miss", False)
