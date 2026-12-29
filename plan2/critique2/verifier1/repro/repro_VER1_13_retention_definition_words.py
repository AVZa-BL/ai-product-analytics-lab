"""Q4 (open in the plan): the D19 words `install` and `cohort` are read by no check. Consequence tried here: the retention
sentence may name another population or another measure than the definition entry (return_event any session; anchor install;
denominator all_installs) holds."""
from rlib import *
RK = dict(section='where', kind='describes', metric=RET, windows='W1', segment='all', age='1')
pp = find('case','movement','change_pp',metric=RET,win='W1',seg='all',age='1'); df = find('case','retention','definition',metric=RET,win='W1',seg='all',age='1')
for t in ['D1 retention of installs fell 2.08 pp between the two windows.', 'D1 retention fell 2.08 pp between the two windows.', 'D1 retention of active players fell 2.08 pp between the two windows.',
          'D1 retention of paying players fell 2.08 pp between the two windows.', 'D1 stickiness fell 2.08 pp between the two windows.', 'D1 engagement fell 2.08 pp between the two windows.',
          'D1 return rate of daily active players fell 2.08 pp between the two windows.', 'The share of players who came back on D1 fell 2.08 pp between the two windows.',
          'D1 retention of installs fell 2.08 pp between the two windows, measured on purchases.', 'D1 retention of installs fell 2.08 pp between the two windows, counting a second session.']:
    go('definition words', t, [pp, df], **RK)
