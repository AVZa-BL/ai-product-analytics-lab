"""Period tokens are ISO dates; a dotted chain d.m.yyyy / dd.mm.yy is skipped by the figure scan as 'a version: 0.1.0'
(figures.py line 182), so a date outside the window written that way is neither a period token nor a figure."""
from rlib import *
CH = mov('change_pct'); W1D = win('dates','W1')
kw = dict(section='what_moved', metric=DAU, windows='W1', segment='all')
for t in ['Daily active players fell 7.99% in the week that began on 23.11.2026.', 'Daily active players fell 7.99% in the week that began on 30.11.2026.',
          'Daily active players fell 7.99% in the week that began on 01.01.2025.', 'Daily active players fell 7.99% between 01.01.2025 and 07.01.2025.',
          'Daily active players fell 7.99% on 1.1.2025.', 'Daily active players fell 7.99% on 01.01.25.',
          'Daily active players fell 7.99% in the week that began on 2025-01-01.', 'Daily active players fell 7.99% in the week that began on 2025/01/01.']:
    go('date form', t, [CH, W1D], **kw)
