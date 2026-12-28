import csv, io
from common import *
from analyst_iv_diagnose.diagnose import prepare

def go(label, mutate):
    d = workdir("v6b")
    lines = (d/"players.csv").read_text().splitlines()
    lines = mutate(lines)
    (d/"players.csv").write_text("\n".join(lines)+"\n")
    p = prepare(request(d, roles=("header","brief","breakdown","changelog","players")))
    if p.gates is None:
        print(f"[{label}] questions:", [str(q)[:300] for q in p.questions][:2]); return
    ck = [c for c in p.checks if "tie" in str(c).lower()] if hasattr(p.checks, "__iter__") else None
    print(f"[{label}] tie-out:", [ (getattr(c,'name',None), getattr(c,'status',None), str(getattr(c,'reason',''))[:160]) for c in (ck or [])] if ck else type(p.checks))
    for t in (p.computed.lifecycle or ()):
        print("   ", t.win, "new", t.new, "retained", t.retained, "resurrected", t.resurrected, "churned", t.churned, "identities", t.identities)
    print("    blockers:", [(b.code, b.text[:140]) for b in p.gates.blockers if b.code in ("identities_failed","lifecycle_basis")] if hasattr(p.gates, 'blockers') else 'n/a')


def moved(newdate, k=40):
    def f(L):
        ids=[]
        for l in L[1:]:
            pid,dt,fs=l.split(",")
            if dt=="2026-11-23" and pid not in ids and len(ids)<k: ids.append(pid)
        S=set(ids)
        out=[L[0]]
        for l in L[1:]:
            pid,dt,fs=l.split(",")
            out.append(f"{pid},{dt},{newdate if pid in S else fs}")
        return out
    return f
go("40 players, every row first_seen 2026-11-28 (after their 11-23 row, inside W1)", moved("2026-11-28"))
go("40 players, every row first_seen 2027-03-01 (after as_of)", moved("2027-03-01"))
