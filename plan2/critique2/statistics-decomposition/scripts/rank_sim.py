import numpy as np
rng=np.random.default_rng(12345)
def sim(n,draws=200000,sigma=0.03,mode="levels",include_current=True):
    # levels V0..V_{n+1} iid lognormal-ish (additive: V = 5000*(1+sigma*z))
    L=5000*(1+sigma*rng.standard_normal((draws,n+2)))
    ch=L[:,:-1]/L[:,1:]-1   # c=V0/V1-1, h_j=V_j/V_{j+1}-1, j=1..n  -> n+1 columns
    c=ch[:,0]; h=ch[:,1:]
    if include_current: m=np.median(ch,axis=1)
    else: m=np.median(h,axis=1)
    beyond=np.all(np.abs(c-m)[:,None]>np.abs(h-m[:,None]),axis=1)
    return beyond.mean()
for n in (4,9,12,19):
    print(n, "p_min",round(1/(n+1),4),"levels iid, centre incl current", round(sim(n),4),"centre excl current",round(sim(n,include_current=False),4))
# exchangeable changes directly
def sim_exch(n,draws=200000):
    ch=rng.standard_normal((draws,n+1)); m=np.median(ch,axis=1); c=ch[:,0]; h=ch[:,1:]
    return np.all(np.abs(c-m)[:,None]>np.abs(h-m[:,None]),axis=1).mean()
print("exchangeable", [round(sim_exch(n),4) for n in (4,9,12,19)])
# random walk levels (level walks 1%/day not weekly) : weekly level random walk
def sim_walk(n,draws=200000,sigma=0.02):
    steps=sigma*rng.standard_normal((draws,n+2)); L=5000*np.exp(np.cumsum(steps,axis=1))
    ch=L[:,:-1]/L[:,1:]-1
    # order: column 0 is V0 current; walk direction doesn't matter for iid steps
    c=ch[:,0]; h=ch[:,1:]; m=np.median(ch,axis=1)
    return np.all(np.abs(c-m)[:,None]>np.abs(h-m[:,None]),axis=1).mean()
print("random walk levels", [round(sim_walk(n),4) for n in (4,9,12,19)])
