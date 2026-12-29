import numpy as np, sys
rng=np.random.default_rng(11)
T=98; PAIR0=84   # pair of windows = days 84..97 ; 42 days needed from day 56
def gen(N, walk):
    noise=rng.normal(0,0.03,(N,T))
    if walk:
        lvl=np.cumsum(rng.normal(0,0.01,(N,T)),axis=1)
    else: lvl=0
    return 100*np.exp(lvl+noise)
def onset(x, fall=True, k=4):
    """x: (N,T). returns onset index array (-1 none, -2 not_located)"""
    N=x.shape[0]
    res=np.full(N,-1)
    found=np.zeros(N,bool)
    for d in range(PAIR0,T):
        ok=np.ones(N,bool)
        for e in range(d,T):
            back=(e-d)//7+1
            base=np.stack([x[:,e-7*(back+n)] for n in range(k)],axis=1)
            if fall: ok &= x[:,e]<base.min(axis=1)
            else: ok &= x[:,e]>base.max(axis=1)
        new=ok & ~found
        res[new]= d if d!=PAIR0 else -2
        found|=ok
    return res
def weekly_changes(x):
    W=x.reshape(x.shape[0],14,7).sum(axis=2)[:,::-1]
    return W[:,:-1]/W[:,1:]-1
for walk in (False,True):
    tot_exist=0;tot=0; nl=0; od7=0
    beyond_n=0; beyond_exist=0; beyond_nl=0; beyond_od7=0
    for chunk in range(3):
        N=100000
        x=gen(N,walk)
        r=onset(x,True)
        tot+=N; tot_exist+=(r>=0).sum()+(r==-2).sum()
        # fall fixed in advance: onset exists means date or not_located? count date only and not_located separately
        nl+=(r==-2).sum()
        # headline: beyond all 12 earlier changes
        ch=weekly_changes(x)
        cur=ch[:,0]; earlier=ch[:,1:]
        m=np.median(ch,axis=1)
        b=(np.abs(cur-m)[:,None]>np.abs(earlier-m[:,None])).all(axis=1)
        sel=np.where(b)[0]
        for fall in (True,False):
            idx=sel[(cur[sel]<0)==fall]
            rr=onset(x[idx],fall)
            beyond_n+=len(idx); beyond_exist+=(rr>=0).sum(); beyond_nl+=(rr==-2).sum()
            beyond_od7+=((rr>=0)&((T-rr)>7)).sum()
    print('walk' if walk else 'iid', 'fall fixed: date',(tot_exist-nl)/tot,'not_loc',nl/tot,' ; beyond-all',beyond_n/tot,'onset date given beyond',beyond_exist/beyond_n,'not_loc',beyond_nl/beyond_n,'onset_days>7',beyond_od7/beyond_n)
