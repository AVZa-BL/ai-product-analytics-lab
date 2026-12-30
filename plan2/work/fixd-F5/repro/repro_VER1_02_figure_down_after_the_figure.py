"""`<figure> down` after the figure is read by neither check 2 (it reads down/up only BEFORE a figure) nor check 4
(verify_claims defers up/down/above/below to check 2). Android rose +2.08% (E83)."""
from rlib import *
AND = spl('own_change_pct','platform=Android')
kw = dict(section='where', metric=DAU, windows='W1', segment='platform=Android')
for t in ['Android is down 2.08%.', 'Android is 2.08% down.', 'Android came out 2.08% down.', 'Android: 2.08% down.', 'Android, 2.08% down on the week.',
          'Android is 2.08% below.', 'Android is 2.08% lower.']:
    go('rise cited, down/below/lower', t, [AND], **kw)
