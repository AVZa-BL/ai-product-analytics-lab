"""D19: the sentence 'writes the age it declares as D<n> and no other'. Only `D<digits>` (ASCII) and `<digits>-day` are
read; another age written any other way stands next to D1. Declared age 1; one D1 is written."""
from rlib import *
RK = dict(section='where', kind='describes', metric=RET, windows='W1', segment='all', age='1')
pp = find('case','movement','change_pp',metric=RET,win='W1',seg='all',age='1'); df = find('case','retention','definition',metric=RET,win='W1',seg='all',age='1')
B = 'D1 retention of installs fell 2.08 pp between the two windows; %s retention fell more.'
for w in ['D7', 'D07', 'd7', 'Day-7 ', 'D-7', 'Wk1', 'W4', 'seventh-day', 'day-two', 'day-one', 'long-term', '\uff24\uff17', 'D\u0667', '\u04147', 'week-1', 'first-week', '7-day', '30-day']:
    go(f'other age: {w!r}', B % w, [pp, df], **RK)
