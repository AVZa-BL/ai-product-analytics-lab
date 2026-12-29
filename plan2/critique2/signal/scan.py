import sys, json, datetime as dt
from fractions import Fraction as F
sys.path.insert(0,'case'); sys.dont_write_bytecode=True
import sim
D=dt.date; td=dt.timedelta
def rank(ch):
    cur=ch[0]; earlier=ch[1:]; s=sorted(ch); n=len(s)
    m=s[n//2] if n%2 else (s[n//2-1]+s[n//2])/2
    beyond=all(abs(cur-m)>abs(h-m) for h in earlier)
    return beyond
def changes(daily, last_idx, ndays=98):
    # daily: list indexed 0..97 (H0..H1); windows end at last_idx stepping back 7
    vals=[]; e=last_idx
    while e-6>=0:
        vals.append(sum(daily[e-6:e+1])); e-=7
    return [F(vals[i],vals[i+1])-1 for i in range(len(vals)-1)]
def onset(daily, fall, k=4, first=84, last=97):
    for d in range(first,last+1):
        ok=True
        for e in range(d,last+1):
            back=(e-d)//7+1
            base=[daily[e-7*(back+n)] for n in range(k)]
            if min(e-7*(back+n) for n in range(k))<0: return None
            good = daily[e]<min(base) if fall else daily[e]>max(base)
            if not good: ok=False;break
        if ok: return None if d==first else d
    return None
def run(seed, tut, pause, bug=1.0):
    sim.TUTORIAL_D1=tut; sim.BUG_FACTOR=bug
    s=sim.simulate(seed,pause)
    off=(sim.H0-sim.WARM_START).days
    out={}
    tot=[s['daily_active']['iOS'][off+i]+s['daily_active']['Android'][off+i] for i in range(98)]
    ios=[s['daily_active']['iOS'][off+i] for i in range(98)]
    iosinst=[s['installs_by_day']['iOS'][off+i] for i in range(98)]
    ch=changes(tot,97)
    beyond=rank(ch)
    fall=ch[0]<0
    out['seed']=seed; out['change']=float(ch[0]); out['beyond']=beyond
    out['tot_onset']=onset(tot,fall) if beyond else None
    # iOS onset in the headline direction
    out['ios_onset']=onset(ios,fall)
    out['ios_beyond']=rank(changes(ios,97))
    out['inst_onset']=onset(iosinst,fall)
    # ev5 in window: ev5 at index of 2026-11-19
    ev5=(dt.date(2026,11,19)-sim.H0).days; ev4=(dt.date(2026,11,17)-sim.H0).days
    io=out['ios_onset']
    out['ev5_in_window']= (io is not None) and (io-14<=ev5<=io)
    out['ev5_lag']= (io-ev5) if io is not None else None
    # base-window change for the total? W0
    ch0=changes(tot,90)
    out['W0_beyond']=rank(ch0)
    # headline iOS share moved: delta_ios/delta
    w=lambda x,e:sum(x[e-6:e+1])
    delta=w(tot,97)-w(tot,90); di=w(ios,97)-w(ios,90)
    out['ios_share']=float(F(di,delta)) if delta else None
    return out
if __name__=='__main__':
    world=sys.argv[1]; seeds=range(int(sys.argv[2]),int(sys.argv[3]))
    cfg={'case':(1.05,0.5,1.0),'null':(1.0,1.0,1.0),'harm':(0.90,0.5,1.0),'break':(1.0,1.0,0.88)}[world]
    for sd in seeds:
        print(json.dumps(run(sd,*cfg),default=str),flush=True)
