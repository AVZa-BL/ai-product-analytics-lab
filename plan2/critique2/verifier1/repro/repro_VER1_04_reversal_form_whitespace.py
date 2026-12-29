"""D10's reversal form (`although the rate rose|fell in both <noun>`) is found on the binding side by a regex with one
ASCII space, in the raw text. A double space, a line break, a no-break space, a thin space or a tab evades it: no
reversal entry, no rate terms and no direction check are asked, while the claims side still lets `both` stand.
Truth in the case: the reversal entry reads yes and the rate term is positive in iOS and in Android (the rate ROSE)."""
from rlib import *
RK = dict(section='where', kind='describes', metric=RET, windows='W1', segment='all', age='1')
g = lambda s, **k: find('case','movement',s,metric=RET,win='W1',seg='all',age='1')
pp, df = g('change_pp'), find('case','retention','definition',metric=RET,win='W1',seg='all',age='1')
MIX = find('case','split','mix_effect_pp',metric=RET,win='W1',dim='platform',seg='all',age='1'); RATE = find('case','split','rate_effect_pp',metric=RET,win='W1',dim='platform',seg='all',age='1')
THEN = [pp, MIX, RATE, df]      # the cites of a plain mix and rate sentence; no reversal entry, no rate terms
T = 'By platform, D1 retention of installs fell 2.08 pp: a marginal mix effect of -2.99 pp and a marginal rate effect of +0.91 pp, although the rate %s in both%splatforms.'
for verb in ('fell', 'rose'):
    for sep, name in ((' ', 'single space'), ('  ', 'double space'), ('\n', 'line break'), ('\u00a0', 'no-break space'), ('\u2009', 'thin space'), ('\t', 'tab')):
        go(f'rate {verb} / {name} / no reversal cites', T % (verb, sep), THEN, **RK)
print('(`fell` is FALSE here: the rate rose in both platforms; with a single space it is refused by D10, with any other blank it is accepted)')
