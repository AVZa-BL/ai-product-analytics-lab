"""D5 `text names a segment that is not the declared one` is a case-sensitive, literal, whole-word search of the raw text
for the values of the closed segments. Lower case, upper case, a hidden character or a look-alike letter evades it.
Declared segment `all`; the cite is the headline change."""
from rlib import *
CH = mov('change_pct'); kw = dict(section='what_moved', metric=DAU, windows='W1', segment='all')
for name in ['Android', 'android', 'ANDROID', 'An\u200bdroid', 'An\u00addroid', '\u0391ndroid', 'Andr\u043eid', 'iOS', 'ios', 'IOS', 'i\u200bOS', '\u0456OS', 'US', 'U\u200bS', 'the United States']:
    go(f'segment written as {name!r}', f'Daily active players on {name} fell 7.99%.', [CH], **kw)
