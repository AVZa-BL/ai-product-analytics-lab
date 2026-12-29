import numpy as np
rng=np.random.default_rng(11)
N=60000; T=98
def run(walk):
    z=0.03*rng.standard_normal((N,T))
    lvl=np.cumsum(0.01*rng.standard_normal((N,T)),axis=1) if walk else 0
    x=np.exp(lvl+z)            # level 1, multiplicative noise
    # windows: current = last 7 days, base = the 7 before; pair = last 14 days (indices T-14..T-1)
    d0=T-14
    ok=np.zeros((N,),bool)
    # onset exists (fall) iff some d in d0..T-1 with all e in d..T-1 below min of weekday over 4 weeks before d
    found=np.zeros(N,bool); first=np.zeros(N,bool)
    # strictly-below flags per (d,e)
    below_from=np.ones((N,T-d0),bool)   # index by d-d0, valid for the current suffix
    res=[]
    for d in range(d0,T):
        good=np.ones(N,bool)
        for e in range(d,T):
            j0=(e-d)//7+1
            ref=np.min(np.stack([x[:,e-7*(j0+k)] for k in range(4)],axis=1),axis=1)
            good&=x[:,e]<ref
        res.append(good)
    res=np.array(res)  # (14,N)
    exists=res.any(axis=0)
    return exists.mean(), (res[0]).mean()
print("iid fall exists / not_located(first day)",run(False))
print("walk fall exists",run(True))
