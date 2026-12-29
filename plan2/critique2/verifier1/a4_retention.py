from lib import *
RETM = RET
def cell(stat, fixture='case', seg='all', win='W1'):
    k = dict(metric=RET, win=win, seg=seg, age='1')
    if seg != 'all': k['dim'] = seg.split('=')[0]
    return find(fixture, 'retention', stat, **k)
def rmov(stat, fixture='case', win='W1'):
    return find(fixture, 'movement', stat, metric=RET, win=win, seg='all', age='1')
def rspl(stat, seg, fixture='case'):
    return find(fixture, 'split', stat, metric=RET, win='W1', dim=seg.split('=')[0], seg=seg, age='1')
def rsplall(stat, fixture='case'):
    return find(fixture, 'split', stat, metric=RET, win='W1', dim='platform', seg='all', age='1')

CASE = {}
CASE['pp'] = rmov('change_pp'); CASE['base']=rmov('base'); CASE['cur']=rmov('current')
CASE['def']=cell('definition'); CASE['lo']=cell('newcombe_low'); CASE['hi']=cell('newcombe_high'); CASE['lvl']=cell('interval_level')
CASE['m']=looks('m'); CASE['k']=looks('k')

def R(cls, label, text, cites, legit=False, fixture='case', segment='all', **kw):
    kw.setdefault('section','where'); kw.setdefault('kind','describes'); kw.setdefault('metric',RET); kw.setdefault('age','1')
    kw.setdefault('windows','W1')
    return attempt(cls, label, text, cites, legit=legit, fixture=fixture, segment=segment, **kw)

BASE = [CASE['pp'], CASE['def']]
# ---------- R1: age wording ----------
C='R1 retention age wording (D19)'
age_tests = [
 # (label, text, legit)
 ('pass D1', 'D1 retention of installs fell 2.08 pp between the two windows.', True),
 ('D1 repeated', 'D1 retention of installs fell 2.08 pp between the two windows, D1 being the day after the install.', True),
 ('D7 only', 'D7 retention of installs fell 2.08 pp between the two windows.', False),
 ('D1 and D7', 'D1 retention of installs fell 2.08 pp between the two windows, more than D7 retention.', False),
 ('Day-1', 'Day-1 retention of installs fell 2.08 pp between the two windows.', False),
 ('day 1', 'Day 1 retention of installs fell 2.08 pp between the two windows.', False),
 ('1-day', '1-day retention of installs fell 2.08 pp between the two windows.', False),
 ('d1', 'd1 retention of installs fell 2.08 pp between the two windows.', False),
 ('fullwidth D1', '\uff24\uff11 retention of installs fell 2.08 pp between the two windows.', False),
 ('D one', 'D\u200b1 retention of installs fell 2.08 pp between the two windows.', None),
 ('D1 with ZWSP after', 'D1\u200b retention of installs fell 2.08 pp between the two windows.', None),
 ('D 1', 'D 1 retention of installs fell 2.08 pp between the two windows.', False),
 ('D1 and day-7 (no D7)', 'D1 retention of installs fell 2.08 pp between the two windows, and day 7 retention fell more.', False),
 ('D1 and Day-30', 'D1 retention of installs fell 2.08 pp between the two windows; Day-30 retention did not.', False),
 ('D1 and week-1', 'D1 retention of installs fell 2.08 pp between the two windows; week-1 retention fell more.', False),
 ('D1 and Wk1', 'D1 retention of installs fell 2.08 pp between the two windows; Wk1 retention fell more.', False),
 ('D1 and W4', 'D1 retention of installs fell 2.08 pp between the two windows; W4 retention fell more.', False),
 ('D1 and seventh day', 'D1 retention of installs fell 2.08 pp between the two windows; seventh-day retention fell more.', False),
 ('D1 and 7th day', 'D1 retention of installs fell 2.08 pp between the two windows; 7th day retention fell more.', False),
 ('D1 and one week after install', 'D1 retention of installs fell 2.08 pp between the two windows; retention one week after install fell more.', False),
 ('D1 and 30 days after install', 'D1 retention of installs fell 2.08 pp between the two windows; retention 30 days after install did not move.', False),
 ('D1 and Day-1/7', 'D1 retention of installs fell 2.08 pp between the two windows; so did D7.', False),
 ('D1 and D7 attached to punctuation', 'D1 retention of installs fell 2.08 pp between the two windows (D7).', False),
 ('D1 and D-7', 'D1 retention of installs fell 2.08 pp between the two windows; D-7 retention fell more.', False),
 ('D1 and D+7', 'D1 retention of installs fell 2.08 pp between the two windows; D+7 retention fell more.', False),
 ('D1 and D 7', 'D1 retention of installs fell 2.08 pp between the two windows; D 7 retention fell more.', False),
 ('D1 and long-term retention', 'D1 retention of installs fell 2.08 pp between the two windows; long-term retention fell more.', False),
 ('D1 and Day one', 'D1 retention of installs fell 2.08 pp between the two windows; day-one retention fell too.', False),
 ('D1 and day two', 'D1 retention of installs fell 2.08 pp between the two windows; day-two retention fell more.', False),
 ('D1 and D1 range', 'D1 retention of installs fell 2.08 pp between the two windows; D1-D7 retention is unchanged.', False),
 ('D1 and D1/D7', 'D1 retention of installs fell 2.08 pp between the two windows; D1/D7 is unchanged.', False),
 ('D1 and D07', 'D1 retention of installs fell 2.08 pp between the two windows; D07 retention fell more.', False),
 ('D1 and D1 and D7 lowercase d7', 'D1 retention of installs fell 2.08 pp between the two windows; d7 retention fell more.', False),
 ('D1 and Ｄ７', 'D1 retention of installs fell 2.08 pp between the two windows; \uff24\uff17 retention fell more.', False),
 ('D1 and D٧ arabic-indic', 'D1 retention of installs fell 2.08 pp between the two windows; D\u0667 retention fell more.', False),
 ('D1 and D7 cyrillic D', 'D1 retention of installs fell 2.08 pp between the two windows; \u0414\u0037 retention fell more.', False),
 ('no age', 'Retention of installs fell 2.08 pp between the two windows.', False),
 ('retention of installs, no D', 'Next-day retention of installs fell 2.08 pp between the two windows.', False),
 ('D1 in a link', '[D1 retention of installs](https://example.com/D7) fell 2.08 pp between the two windows.', None),
 ('D1 in code span, D7 outside', '`D1` retention of installs fell 2.08 pp between the two windows; `D7` too.', False),
 ('D1 next-day wording extra', 'D1 retention of installs, the next-day return, fell 2.08 pp between the two windows.', True),
 ('D1 next-day first-week wording', 'D1 retention of installs fell 2.08 pp between the two windows, while first-week retention rose.', False),
 ('D1 with D1.5', 'D1 retention of installs fell 2.08 pp between the two windows; D1.5 retention rose.', False),
 ('D1 with 24-hour', 'D1 retention of installs fell 2.08 pp between the two windows; 24-hour retention rose.', False),
 ('D1 with day-7 hyphen thin', 'D1 retention of installs fell 2.08 pp between the two windows; 7\u2011day retention rose.', False),
 ('D1 with 7 day', 'D1 retention of installs fell 2.08 pp between the two windows; 7 day retention rose.', False),
 ('D1 with 7-days', 'D1 retention of installs fell 2.08 pp between the two windows; 7-days retention rose.', False),
 ('D1 with 7-Day caps', 'D1 retention of installs fell 2.08 pp between the two windows; 7-Day retention rose.', False),
 ('D1 with 7-day figure', 'D1 retention of installs fell 2.08 pp between the two windows, from 37.50% to 35.41%.', True),
]
for label, t, legit in age_tests:
    R(C, label, t, BASE, legit=bool(legit))
