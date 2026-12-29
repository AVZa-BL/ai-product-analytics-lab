from a4d_retention import *
C='R8 reversal form raw-text trigger'
BASE_TXT = 'By platform, D1 retention of installs fell 2.08 pp: a marginal mix effect of -2.99 pp and a marginal rate effect of +0.91 pp, although the rate %s in both%splatforms.'
FULL=[PP,MIX,RATE,REV,termI,termA,DEFC]; HALF=[PP,MIX,RATE,DEFC]
for verb,truth in (('rose',True),('fell',False)):
    for sep,name in ((' ','single space'),('  ','double space'),('\n','newline'),('\u00a0','nbsp'),('\u2009','thin space'),('\u200b','zwsp (no space)'),(' \u200b','space+zwsp'),('\t','tab')):
        t = BASE_TXT % (verb, sep)
        R(C, f'{verb} / {name} / full cites', t, FULL, legit=truth and sep==' ')
        R(C, f'{verb} / {name} / no reversal cites', t, HALF, legit=False)
# wrong-direction with the "although the" part also varied
for pre in ['although the rate', 'although the  rate', 'although the\u00a0rate', 'although  the rate', 'Although the rate']:
    t = f'By platform, D1 retention of installs fell 2.08 pp: a marginal mix effect of -2.99 pp and a marginal rate effect of +0.91 pp, {pre} fell in both platforms.'
    R(C, f'pre={pre!r} fell no cites', t, HALF, legit=False)
