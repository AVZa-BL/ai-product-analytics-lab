from a4_retention import *
C='R9 retention units (pp, percent, fraction, rounding)'
forms = [
 ('fell 2.08 pp',True),('fell 2.08 points',None),('fell 2.08 percentage points',True),('fell 2.08 percent',False),('fell 2.08%',False),('fell by 2.08 pp',True),('fell 2.1 pp',True),('fell 2 pp',True),('fell 2.0 pp',False),
 ('fell 2.09 pp',False),('fell 2.07 pp',False),('fell 2.085 pp',False),('fell 0.0208',None),('fell 0.02',None),('fell 208 basis points',None),('fell 208 bps',None),('fell 2.08pp',True),('fell 2.08 p.p.',None),('fell 2.08 ppt',None),('fell 2.08 pts',None),
 ('fell 2.08 percentage-points',True),('fell by about 2 points',None),('fell roughly 2 pp',None),('fell nearly 2.1 pp',None),('fell 5.56%',False),('fell 5.6%',False),('fell 5.6 percent relative',False),('fell by a fraction of 0.0208',None),
 ('dropped 2.08 pp',True),('declined 2.08 pp',None),('was down 2.08 pp',True),('lost 2.08 pp',True),('was 2.08 pp lower',None),('was lower by 2.08 pp',None),('rose 2.08 pp',False),('improved 2.08 pp',False),('gained 2.08 pp',False),('was up 2.08 pp',False),('changed by -2.08 pp',True),('changed by 2.08 pp',False),('changed by +2.08 pp',False),('changed by -2.1 pp',True),
 ('fell from 37.50% to 35.41%',None),('fell to 35.41%',None),('was 35.41%',None),('was 35.4%',None),('was 35%',None),('was 35.410%',None),('was 0.3541',None),('was 35.41 pp',None),('was 35.41 percent',None),('was 37.5%',None),
]
for f,legit in forms:
    t=f'D1 retention of installs {f} between the two windows.'
    cites=[CASE['pp'],CASE['def'],CASE['base'],CASE['cur']]
    R(C,f,t,cites,legit=bool(legit))
