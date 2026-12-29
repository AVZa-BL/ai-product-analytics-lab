"""A rise reported as a fall passes when the fall is written with a word outside the D2/D6 lists.
Android rose +2.08% (E83 own_change_pct); iOS fell -12.07% (E74). Run: python repro_VER1_01_*.py"""
from rlib import *
AND = spl('own_change_pct','platform=Android'); IOS = spl('own_change_pct','platform=iOS')
kw = dict(section='where', metric=DAU, windows='W1')
print('--- Android actually ROSE 2.08% (cites E83): these say it fell')
for t in ['Android shrank 2.08%.','Android slid 2.08%.','Android dipped 2.08%.','Android slipped 2.08%.','Android sank 2.08%.','Android contracted 2.08%.','Android shed 2.08%.',
          'Android saw a 2.08% decline.','Android saw a 2.08% drop.','The Android decline is 2.08%.','Android is 2.08% worse.','Android is 2.08% smaller.','Android was off by 2.08%.',
          'Android is 2.08% down.']:
    go('rise-as-fall', t, [AND], segment='platform=Android', **kw)
print('--- control: the same figure with the listed words is refused')
for t in ['Android fell 2.08%.','Android dropped 2.08%.','Android lost 2.08%.','Android is 2.08% below.','Android is 2.08% lower.','Android is 2.08% fall.']:
    go('control', t, [AND], segment='platform=Android', **kw)
print('--- iOS actually FELL 12.07%: the mirror image (rise words) is refused every time')
for t in ['iOS rose 12.07%.','iOS grew 12.07%.','iOS climbed 12.07%.','iOS saw a 12.07% increase.','iOS is 12.07% up.','iOS is 12.07% better.','iOS surged 12.07%.','iOS is 12.07% higher.']:
    go('fall-as-rise', t, [IOS], segment='platform=iOS', **kw)
