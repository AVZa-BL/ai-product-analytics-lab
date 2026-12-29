import numpy as np, datetime as dt
rng=np.random.default_rng(7)
WS=dt.date(2026,4,26); days=(dt.date(2026,11,30)-WS).days+1
dow=np.array([0.97,0.97,0.98,0.99,1.02,1.04,1.03])
wd=np.array([(WS+dt.timedelta(days=d)).weekday() for d in range(days)])
N=20000
ua=np.zeros(N); lamlog=np.zeros((N,days))
for d in range(days):
    ua=0.85*ua+rng.normal(0,0.028,N)
    lamlog[:,d]=np.log(520.0)+0.0025*(d/7.0)+ua
lam=np.exp(lamlog)*dow[wd]
n=np.maximum(0,np.round(rng.normal(lam,np.sqrt(lam))))
off=(dt.date(2026,11,16)-WS).days   # base first (Mon)
cur=np.arange(off+7,off+14); base=cur-7
below=n[:,cur]<n[:,base]
exist=below.any(axis=1)
first_is_window_first=below[:,0]
print('first day below exists',exist.mean(),'is window first day',first_is_window_first.mean())
print('7 of 7',(below.sum(axis=1)==7).mean(),'6 or more',(below.sum(axis=1)>=6).mean())
# installs onset: pair days off..off+13, needs 28 days before
def onset(x, fall=True, k=4):
    N=x.shape[0]; res=np.full(N,-1); found=np.zeros(N,bool)
    T=x.shape[1]
    for d in range(off,off+14):
        ok=np.ones(N,bool)
        for e in range(d,off+14):
            back=(e-d)//7+1
            b=np.stack([x[:,e-7*(back+j)] for j in range(k)],axis=1)
            ok&= x[:,e]<b.min(axis=1) if fall else x[:,e]>b.max(axis=1)
        new=ok&~found; res[new]=d if d!=off else -2; found|=ok
    return res
r=onset(n,True)
print('installs_onset date',(r>=0).mean(),'not_located',(r==-2).mean())
