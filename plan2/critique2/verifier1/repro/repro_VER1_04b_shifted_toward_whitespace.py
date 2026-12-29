"""Same raw-text trigger family (verify_binding._SHIFTED, line 129): `shifted toward` is searched with one ASCII space.
iOS's share of installs FELL (61.7% -> 45.6%), so `shifted toward iOS` is false: the rule `shifted toward a falling share` refuses it."""
from rlib import *
RK = dict(section='where', kind='describes', metric=RET, windows='W1', segment='platform=iOS', age='1')
sb = find('case','split','share_base',metric=RET,win='W1',dim='platform',seg='platform=iOS',age='1'); sc = find('case','split','share_current',metric=RET,win='W1',dim='platform',seg='platform=iOS',age='1')
df = find('case','retention','definition',metric=RET,win='W1',seg='all',age='1')
for sep, name in ((' ', 'single space'), ('  ', 'double space'), ('\n', 'line break'), ('\u00a0', 'no-break space'), ('\t', 'tab')):
    go(f'shifted{name}toward iOS (share fell)', f'The audience shifted{sep}toward iOS: its share of installs fell from 61.7% to 45.6% at D1.', [sb, sc, df], **RK)
go('control: shifted toward iOS with a rising wording (D6 order)', 'The audience shifted toward iOS: its share of installs rose from 45.6% to 61.7% at D1.', [sb, sc, df], **RK)
