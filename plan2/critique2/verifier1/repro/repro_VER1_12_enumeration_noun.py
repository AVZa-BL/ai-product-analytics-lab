"""D5 enumeration `S is the only <noun> that fell` (verify_binding._ENUMERATION): the noun is any words; it is never compared
with the dimension of the cited split. iOS is a platform; both countries (US, ROW) fell too."""
from rlib import *
iosO = spl('own_change_pct','platform=iOS'); andO = spl('own_change_pct','platform=Android')
for noun in ['platform', 'country', 'device', 'metric', 'player', 'region', 'store', 'cohort', 'day', 'customer segment']:
    go(f'enumeration noun {noun!r}', f'iOS is the only {noun} that fell.', [iosO, andO], section='where', kind='describes', metric=DAU, windows='W1', segment='platform=iOS')
