import numpy as np
rng=np.random.default_rng(7)
N=20000; days=42   # 42 days ending Sunday; day index 0 = Monday 6 weeks before... windows: base = days 28..34? current = days 35..41
DOW=np.array([0.97,0.97,0.98,0.99,1.02,1.04,1.03])
# stationary AR(1): ua_t = 0.85 ua_{t-1} + N(0,0.028)
sd=0.028/np.sqrt(1-0.85**2)
ua=np.empty((N,days)); ua[:,0]=sd*rng.standard_normal(N)
for t in range(1,days): ua[:,t]=0.85*ua[:,t-1]+0.028*rng.standard_normal(N)
wk=np.arange(days)/7.0
lam=520*np.exp(0.0025*wk[None,:]+ua)*DOW[np.arange(days)%7][None,:]
n=np.maximum(0,np.round(lam+np.sqrt(lam)*rng.standard_normal((N,days))))
cur=n[:,35:42]; base=n[:,28:35]
below=cur<base
cnt=below.sum(axis=1)
print("first day below exists",(cnt>=1).mean(),"first day of window is below",below[:,0].mean(),"first below is day 0 (given exists)", (below[:,0]).mean())
print("all 7",(cnt==7).mean(),"6 or more",(cnt>=6).mean())
# onset on daily sizes (fall): first day d in the pair (days 28..41) such that every day e from d to the end is below min of same weekday over k=4 weeks before d
def onset_exists(row):
    for d in range(28,42):
        ok=True
        for e in range(d,42):
            back=(e-d)//7+1
            base_=[row[e-7*(back+k)] for k in range(4)]
            if not row[e]<min(base_): ok=False;break
        if ok: return d
    return None
ex=0; notloc=0
for i in range(N):
    d=onset_exists(n[i])
    if d is not None: ex+=1
print("onset exists",ex/N)
