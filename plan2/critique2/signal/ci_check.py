import numpy as np, csv, datetime as dt
from scipy.stats import norm, binomtest
def wilson(x,n,level=0.95):
    z=norm.ppf(1-(1-level)/2); p=x/n
    c=(p+z*z/(2*n))/(1+z*z/n); h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
    return max(0,c-h),min(1,c+h)
def newcombe(x1,n1,x0,n0,level=0.95):
    l1,u1=wilson(x1,n1,level); l0,u0=wilson(x0,n0,level); p1=x1/n1;p0=x0/n0
    return p1-p0-np.sqrt((p1-l1)**2+(u0-p0)**2), p1-p0+np.sqrt((u1-p1)**2+(p0-l0)**2)
print([round(v,4) for v in wilson(8,10)],[round(v,4) for v in wilson(81,263)],[round(v,4) for v in wilson(81,263,.975)], [round(v,4) for v in wilson(13,13)])
print([round(v,4) for v in newcombe(56,70,48,80)],[round(v,4) for v in newcombe(0,20,0,10)])
# Clopper-Pearson sanity
print(binomtest(8,10).proportion_ci(method='wilson'))
# contrast on retention6w, iOS, event 2026-11-19 age 1
rows=[r for r in csv.DictReader(open('data/retention6w.csv'))]
def agg(platform, a,b):
    n=x=0
    for r in rows:
        if r['platform']==platform and a<=dt.date.fromisoformat(r['cohort_start'])<=b:
            n+=int(r['cohort_size']); x+=int(r['retained'])
    return x,n
D=dt.date
xb,nb=agg('iOS',D(2026,11,12),D(2026,11,18)); xa,na=agg('iOS',D(2026,11,19),D(2026,11,25))
print('iOS before',xb,nb,xb/nb,'from',xa,na,xa/na,'diff pp',100*(xa/na-xb/nb), [round(100*v,2) for v in newcombe(xa,na,xb,nb)])
# ev4 Android 11-17: weeks: most = min((11-17 - 10-19).days//7, ((11-29-11-17).days+1)//7) = min(4,1)=1
xb,nb=agg('Android',D(2026,11,10),D(2026,11,16)); xa,na=agg('Android',D(2026,11,17),D(2026,11,23))
print('Android ev4',xb/nb,xa/na,100*(xa/na-xb/nb),[round(100*v,2) for v in newcombe(xa,na,xb,nb)])
# Did the 'after' window include the weeks near as_of? last cohort 11-29 D1 observable
# overall all-installs windows for event ev5 with w=1 through w=?
for w in (1,):
    pass
