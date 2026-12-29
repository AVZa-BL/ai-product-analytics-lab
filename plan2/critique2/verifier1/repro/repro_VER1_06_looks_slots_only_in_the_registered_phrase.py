"""D8/D19: K and M of `K of M looks exceeded` are read against looks.k (3) and looks.m (7) only inside that exact
phrase. The same two numbers in any other wording need only exist somewhere among the cited entries (D2)."""
from rlib import *
RK = dict(section='where', kind='describes', metric=RET, windows='W1', segment='all', age='1')
pp = find('case','movement','change_pp',metric=RET,win='W1',seg='all',age='1'); df = find('case','retention','definition',metric=RET,win='W1',seg='all',age='1')
K = find('case','looks','k'); M = find('case','looks','m')
B = 'The change of -2.08 pp in D1 retention of installs has %s.'
for ph, why in [('3 of 7 looks exceeded','true'),('7 of 3 looks exceeded','slots swapped, in the registered phrase'),('7 of 7 looks excluded zero','false: k is 3'),('7 of 3 looks excluded zero','false'),
                ('3 of 7 looks that did not exceed','opposite meaning'),('3 of 7 looks that stayed inside','opposite meaning'),('all 7 looks exceeded','false: k is 3'),('3 of 7 looks exceed','')]:
    go(f'{ph}  [{why}]', B % ph, [pp, df, K, M], **RK)
