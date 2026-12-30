"""True sentences that the figures check refuses. D2's direction list (fell, dropped, lost, down, below / rose, gained, up,
above) is narrower than D6's, and Markdown around a figure is read as part of it. The repair loop shows the message."""
from rlib import *
CH = mov('change_pct'); kw = dict(section='what_moved', metric=DAU, windows='W1', segment='all')
for t in ['Daily active players declined 7.99%.', 'Daily active players decreased 7.99%.', 'Daily active players fell by 7.99%.', 'Daily active players saw a 7.99% decline.', 'Daily active players had a drop of 7.99%.',
          'Daily active players are 7.99% lower.', 'Daily active players shrank 7.99%.',
          'Daily active players fell **7.99%**.', 'Daily active players fell `7.99%`.', 'Daily active players fell <b>7.99%</b>.', 'Daily active players fell 7.99%[1].', 'Daily active players fell $7.99\\%$.',
          '1. Daily active players fell 7.99%.', 'Daily active players changed by (7.99%).', 'Daily active players \u2193 7.99%.', 'Daily active players fell 7.99% (e.g. week over week).']:
    go('true sentence', t, [CH], legit=True, **kw)
