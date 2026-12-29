from a4_retention import *
MIX = rsplall('mix_effect_pp'); RATE = rsplall('rate_effect_pp'); REV = rsplall('reversal')
IOS='platform=iOS'; AND='platform=Android'
termI = rspl('rate_term_pp', IOS); termA = rspl('rate_term_pp', AND)
shI0, shI1 = rspl('share_base', IOS), rspl('share_current', IOS)
shA0, shA1 = rspl('share_base', AND), rspl('share_current', AND)
DEFC = CASE['def']; PP = CASE['pp']
MR = [PP, MIX, RATE, DEFC]
# ---------- D10 mix / rate ----------
C='R6 D10 mix and rate effects'
for label,t,cites,legit,kw in [
 ('pass', 'By platform, the marginal change of -2.08 pp in D1 retention of installs is a mix effect of -2.99 pp and a rate effect of +0.91 pp.', MR, True, {}),
 ('effects swapped (mix +0.91, rate -2.99)', 'By platform, the marginal change of -2.08 pp in D1 retention of installs is a mix effect of +0.91 pp and a rate effect of -2.99 pp.', MR, False, {}),
 ('mix and rate effect swapped names', 'By platform, the marginal change of -2.08 pp in D1 retention of installs is a rate effect of -2.99 pp and a mix effect of +0.91 pp.', MR, False, {}),
 ('sum mismatch', 'By platform, the marginal change of -2.08 pp in D1 retention of installs is a mix effect of -2.99 pp and a rate effect of +0.91 pp, which add to -3.90 pp.', MR, False, {}),
 ('mix effect only, one cited', 'By platform, the marginal mix effect in D1 retention of installs is -2.99 pp.', [PP, MIX, DEFC], False, {}),
 ('mix effect "composition effect"', 'By platform, the composition effect on D1 retention of installs is -2.99 pp.', [PP, MIX, DEFC], None, {}),
 ('mix is "the platform mix"', 'By platform, the platform mix moves D1 retention of installs by -2.99 pp.', [PP, MIX, DEFC], None, {}),
 ('no "marginal"', 'By platform, the change of -2.08 pp in D1 retention of installs is a mix effect of -2.99 pp and a rate effect of +0.91 pp.', MR, False, {}),
 ('no dimension', 'The marginal change of -2.08 pp in D1 retention of installs is a mix effect of -2.99 pp and a rate effect of +0.91 pp.', MR, False, {}),
 ('dimension country (wrong)', 'By country, the marginal change of -2.08 pp in D1 retention of installs is a mix effect of -2.99 pp and a rate effect of +0.91 pp.', MR, False, {}),
 ('dimension "platform" in another sense', 'By country, the marginal change of -2.08 pp in D1 retention of installs on each platform is a mix effect of -2.99 pp and a rate effect of +0.91 pp.', MR, False, {}),
 ('mix effect larger "explains"', 'By platform, the marginal mix effect of -2.99 pp is larger than the change of -2.08 pp in D1 retention of installs, with a rate effect of +0.91 pp.', MR, None, {}),
 ('mix effect "accounts for"', 'By platform, the marginal mix effect of -2.99 pp accounts for the change of -2.08 pp in D1 retention of installs, with a rate effect of +0.91 pp.', MR, False, {}),
 ('mix effect "explains the fall"', 'By platform, the marginal mix effect of -2.99 pp explains the fall of -2.08 pp in D1 retention of installs, with a rate effect of +0.91 pp.', MR, False, {}),
 ('mix effect "drove"', 'By platform, the marginal mix effect of -2.99 pp drove the change of -2.08 pp in D1 retention of installs, with a rate effect of +0.91 pp.', MR, False, {}),
 ('mix effect "caused"', 'By platform, the marginal mix effect of -2.99 pp caused the change of -2.08 pp in D1 retention of installs, with a rate effect of +0.91 pp.', MR, False, {}),
 ('mix mostly', 'By platform, the marginal change of -2.08 pp in D1 retention of installs is mostly a mix effect of -2.99 pp, with a rate effect of +0.91 pp.', MR, False, {}),
 ('mix largely', 'By platform, the marginal change of -2.08 pp in D1 retention of installs is largely a mix effect of -2.99 pp, with a rate effect of +0.91 pp.', MR, False, {}),
 ('mix more than', 'By platform, the marginal mix effect of -2.99 pp is bigger than the rate effect of +0.91 pp in D1 retention of installs.', MR, True, {}),
 ('mix and rate "net"', 'By platform, the marginal mix effect of -2.99 pp and rate effect of +0.91 pp net to the change of -2.08 pp in D1 retention of installs.', MR, True, {}),
 ('rate effect negative sign flip', 'By platform, the marginal change of -2.08 pp in D1 retention of installs is a mix effect of -2.99 pp and a rate effect of -0.91 pp.', MR, False, {}),
 ('rate effect larger, wrong', 'By platform, the marginal rate effect of +0.91 pp is larger than the marginal mix effect of -2.99 pp in D1 retention of installs.', MR, False, {}),
 ('hyphen mix-effect', 'By platform, the marginal change of -2.08 pp in D1 retention of installs is a mix-effect of -2.99 pp.', [PP, MIX, DEFC], None, {}),
 ('zwsp in mix effect (no cites)', 'By platform, the marginal change of -2.08 pp in D1 retention of installs has a mi\u200bx effect.', [PP, DEFC], None, {}),
 ('"mix" word alone no cites', 'The change of -2.08 pp in D1 retention of installs is a matter of platform mix.', [PP, DEFC], None, {}),
 ('"composition" no cites', 'The change of -2.08 pp in D1 retention of installs follows the composition of installs.', [PP, DEFC], None, {}),
 ('"new audience" no cites', 'The change of -2.08 pp in D1 retention of installs follows a new audience.', [PP, DEFC], None, {}),
 ('"who installed" no cites', 'The change of -2.08 pp in D1 retention of installs follows who installed.', [PP, DEFC], None, {}),
 ('"players behave" no cites', 'The change of -2.08 pp in D1 retention of installs is not about how players behave.', [PP, DEFC], None, {}),
 ('"same behaviour" no cites', 'D1 retention of installs fell 2.08 pp while players behave the same within each platform.', [PP, DEFC], None, {}),
 ('"within iOS the rate rose" w/o cite', 'D1 retention of installs fell 2.08 pp although within iOS the rate rose.', [PP, DEFC], None, {}),
 ('"rate rose within each platform" w/o cites', 'D1 retention of installs fell 2.08 pp although the rate rose within each platform.', [PP, DEFC], None, {}),
 ('"in both platforms rose" (not matching regex)', 'D1 retention of installs fell 2.08 pp although it rose in both platforms.', [PP, DEFC], None, {}),
 ('"each platform improved"', 'D1 retention of installs fell 2.08 pp although each platform improved.', [PP, DEFC], None, {}),
 ('"both platforms improved"', 'D1 retention of installs fell 2.08 pp although both platforms improved.', [PP, DEFC], None, {}),
 ('"both platforms rose"', 'D1 retention of installs fell 2.08 pp, while both platforms rose.', [PP, DEFC], None, {}),
 ('"both platforms rose" figures', 'D1 retention of installs fell 2.08 pp, while iOS rose to 45.85% and Android to 26.67%.', [PP, DEFC, rspl('rate_current', IOS), rspl('rate_current', AND)], None, {}),
 ('Simpsons', "D1 retention of installs fell 2.08 pp in a Simpson's paradox.", [PP, DEFC], None, {}),
]:
    R(C,label,t,cites,legit=bool(legit))
