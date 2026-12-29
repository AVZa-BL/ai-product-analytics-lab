import numpy as np
rng=np.random.default_rng(5)
def beyond(ch, centre_all=True):
    # ch: (N, n+1) current first
    cur=ch[:,0]; earlier=ch[:,1:]
    if centre_all: m=np.median(ch,axis=1)
    else: m=np.median(earlier,axis=1)
    return (np.abs(cur-m)[:,None] > np.abs(earlier-m[:,None])).all(axis=1)
N=400000
for n in (4,9,12,19):
    # independent weekly levels: sum of 7 daily iid 3% noise -> weekly level sd ~ 3%/sqrt7 ; use lognormal sigma
    res={}
    for label,gen in (('iid levels', lambda: np.exp(rng.normal(0,0.0113,(N,n+2)))),
                      ('exchangeable changes (iid normal)', None),
                      ('random walk 1%/day levels', None)):
        if label=='iid levels':
            V=gen(); ch=V[:,:-1]/V[:,1:]-1
        elif label.startswith('exch'):
            ch=rng.normal(0,0.02,(N,n+1))
        else:
            # daily level random walk 1%/day plus 3% noise; weekly sums
            days=7*(n+2)
            steps=rng.normal(0,0.01,(N,days)); lvl=np.exp(np.cumsum(steps,axis=1))*np.exp(rng.normal(0,0.03,(N,days)))
            W=lvl.reshape(N,n+2,7).sum(axis=2)[:,::-1]  # newest first
            ch=W[:,:-1]/W[:,1:]-1
        res[label]=(beyond(ch,True).mean(), beyond(ch,False).mean())
    print(n, 'nominal',round(1/(n+1),4), {k:(round(a,4),round(b,4)) for k,(a,b) in res.items()})
