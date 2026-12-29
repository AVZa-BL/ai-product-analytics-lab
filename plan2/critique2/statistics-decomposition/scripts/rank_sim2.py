import numpy as np
rng=np.random.default_rng(7)
def run(n,draws=300000,sigma=0.03):
    L=5000*(1+sigma*rng.standard_normal((draws,n+2)))
    ch=L[:,:-1]/L[:,1:]-1; c=ch[:,0]; h=ch[:,1:]
    out={}
    for name,m in {"median_earlier":np.median(h,axis=1),"mean_earlier":h.mean(axis=1),"zero":np.zeros(draws)}.items():
        out[name]=np.all(np.abs(c-m)[:,None]>np.abs(h-m[:,None]),axis=1).mean().round(4)
    # outside [min,max]
    out["outside_minmax"]=((c>h.max(axis=1))|(c<h.min(axis=1))).mean().round(4)
    return out
for n in (4,9,12,19): print(n,run(n))
