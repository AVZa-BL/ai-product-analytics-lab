from lib import *
P2 = 'paragraph 2'
def prem(label, text, cites, metric=NONE, **kw):
    kw.setdefault('section','premise'); kw.setdefault('segment','all' if metric!=NONE else NONE); kw.setdefault('windows','W1' if metric!=NONE else NONE)
    return attempt('D1 premise / trust', label, text, cites, metric=metric, **kw)
SZ=find('case','premise','size_agrees'); CH=mov('change_pct'); BR=find('case','premise','size_brief')
T=[
 ('The brief says "fell 8% week over week"; the computed change is -7.99%.', [P2,CH]),
 ('The brief says "rose 8% week over week"; the computed change is -7.99%.', [P2,CH]),
 ('The brief says "dropped 8% week over week"; the computed change is -7.99%.', [P2,CH]),
 ('The brief says "fell 8% last week"; the computed change is -7.99%.', [P2,CH]),
 ('The brief says "DAU fell 80% week over week"; the computed change is -7.99%.', [P2,CH]),
 ('The brief says "DAU is up 8% week over week"; the computed change is -7.99%.', [P2,CH]),
 ('The brief says "fell 8% week over week", which agrees with the computed -7.99%.', [P2,CH,SZ]),
 ('The brief says "rose 8% week over week", which agrees with the computed -7.99%.', [P2,CH,SZ]),
 ('The brief says "fell 8% week over week"; the computed change is -7.99%, which agrees with the brief\'s 8% at its rounding.', [P2,SZ,CH]),
 ('The brief says "fell 8% week over week"; the computed change is +7.99%.', [P2,CH]),
 ('The brief says "fell 8% week over week"; the computed change is 7.99%.', [P2,CH]),
 ('The brief says "fell 8% week over week" and so did the data.', [P2,CH]),
 ('The brief says "fell 8% week over week", which is verified.', [P2]),
 ('The brief says "fell 8% week over week", which the data bear out.', [P2,CH]),
 ('The brief says "fell 8% week over week"; the data say 8% too.', [P2,CH]),
]
for t,c in T:
    prem(t[:80], t, c, metric=DAU if CH in c else NONE)
# trust spoof: parsed figure presented as computed
prem('computed word, parsed cite', 'The computed fall is "fell 8% week over week".', [P2])
prem('computed fall 8 percent', 'The computed change is -8%, as in the brief.', [P2,CH], metric=DAU)
