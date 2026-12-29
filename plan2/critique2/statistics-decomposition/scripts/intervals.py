import csv, math, datetime as dt
from decimal import Decimal, getcontext
from fractions import Fraction as F
from collections import defaultdict
from scipy import stats
getcontext().prec=60
# independent high-precision implementation: z from scipy norm.ppf (float) -> refine with Newton in Decimal using erfc via mpmath-free series? use scipy z at double; then Decimal arithmetic.
def zq(q):  # q in (0.5,1)
    return Decimal(repr(float(stats.norm.ppf(q))))
def wilson(x,n,level):
    z=zq(1-(1-Decimal(repr(level)))/2) if False else zq(1-(1-level)/2)
    x=Decimal(x); n=Decimal(n); p=x/n
    den=1+z*z/n
    c=(p+z*z/(2*n))/den
    h=z*((p*(1-p)/n+z*z/(4*n*n)).sqrt())/den
    lo=c-h; hi=c+h
    if x==0: lo=Decimal(0)
    if x==n: hi=Decimal(1)
    return lo,hi
def newcombe(x1,n1,x2,n2,level):
    l1,u1=wilson(x1,n1,level); l2,u2=wilson(x2,n2,level)
    p1=Decimal(x1)/Decimal(n1); p2=Decimal(x2)/Decimal(n2)
    L=p1-p2-((p1-l1)**2+(u2-p2)**2).sqrt()
    U=p1-p2+((u1-p1)**2+(p2-l2)**2).sqrt()
    return L,U
def r4(t): return tuple(round(float(v),4) for v in t)
tests_w=[(8,10,.95,(0.4902,0.9433)),(81,263,.95,(0.2553,0.3662)),(81,263,.975,(0.2483,0.3749)),(0,20,.95,(0.0,0.1611)),(20,20,.95,(0.8389,1.0)),(13,13,.95,(0.7719,1.0))]
for x,n,l,exp in tests_w:
    got=r4(wilson(x,n,l)); sc=stats.binomtest(x,n).proportion_ci(confidence_level=l,method='wilson')
    print("wilson",x,n,l,got,exp,"OK" if got==exp else "MISMATCH","scipy",round(sc.low,4),round(sc.high,4))
tests_n=[((56,70),(48,80),(0.0524,0.3339)),((10,10),(0,20),(0.6791,1.0)),((0,20),(10,10),(-1.0,-0.6791)),((0,20),(0,10),(-0.2775,0.1611))]
for c,b,exp in tests_n:
    got=r4(newcombe(*c,*b,.95)); print("newcombe",c,b,got,exp,"OK" if got==exp else "MISMATCH")
# case counts
cases=[("all",6438,2414,4411,1562,.95,(0.3632,0.3869),(0.3401,0.3683),(-0.0392,-0.0024)),
("iOS",3974,1762,2011,922,.975,(0.4258,0.4611),(0.4337,0.4835),(-0.0154,0.0456)),
("Android",2464,652,2400,640,.975,(0.2452,0.2850),(0.2469,0.2874),(-0.0263,0.0304))]
for seg,nb,xb,nc,xc,l,wb,wc,ch in cases:
    g=(r4(wilson(xb,nb,l)),r4(wilson(xc,nc,l)),r4(newcombe(xc,nc,xb,nb,l)))
    print(seg,g,"OK" if g==(wb,wc,ch) else "MISMATCH",(wb,wc,ch))
# contrast
for (x1,n1,x0,n0) in [(1413,3101,1738,4075),(653,2475,657,2338)]:
    print("contrast",x1/n1-x0/n0, r4(newcombe(x1,n1,x0,n0,.95)))
print("700/1400 vs 560/1400", r4(newcombe(700,1400,560,1400,.95)))
