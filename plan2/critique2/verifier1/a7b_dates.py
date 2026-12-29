from lib import *
CH=mov('change_pct'); W1D=win('dates','W1')
C='W2 non-ISO date forms'
for t in ['Daily active players fell 7.99% in the week that began on 01.01.2025.','Daily active players fell 7.99% in the week that began on 15.03.2024.','Daily active players fell 7.99% between 01.01.2025 and 07.01.2025.',
          'Daily active players fell 7.99% in the week that began on 1.1.2025.','Daily active players fell 7.99% in the week 12.2025.','Daily active players fell 7.99% on 1/1/2025.','Daily active players fell 7.99% on 2025-01-01.',
          'Daily active players fell 7.99% on 01-01-2025.','Daily active players fell 7.99% on 01.01.25.','Daily active players fell 7.99% on 23.11.2026.','Daily active players fell 7.99% on 2026.11.23.','Daily active players fell 7.99% on 2026.01.01.']:
    attempt(C,t[-40:],t,[CH,W1D],section='what_moved',metric=DAU,segment='all',windows='W1')
