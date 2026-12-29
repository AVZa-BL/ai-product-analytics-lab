exec(open("t1/players_attack.py").read().split("# 0 baseline")[0])
lines_of = lambda t: t.splitlines(keepends=True)
def show(label, r, keys):
    if r is None: return
    d, md = r
    print("=== ", label)
    for line in md.splitlines():
        if any(k in line.lower() for k in keys): print("   ", line[:300])
def one_empty(t):
    out=[]; n=0
    for l in lines_of(t):
        p=l.rstrip("\n").split(",")
        if len(p)==3 and p[1]=="2026-11-29" and n<1:
            l=f",{p[1]},{p[1]}\n"; n+=1   # one anonymous player-day, first seen the same day
        out.append(l)
    return "".join(out)
r = run(one_empty, "one empty id")
show("one empty id on 11-29 (replaces a row)", r, ("tie-out","identit","new_players","lifecycle","| new","| resurrected"))
def extra_empty(t):
    return t + ",2026-11-29,2026-11-29\n"
r = run(extra_empty, "extra empty id")
show("one extra empty-id row (anonymous) on 11-29", r, ("tie-out","identit","lifecycle"))
