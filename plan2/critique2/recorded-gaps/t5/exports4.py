src = open("t5/exports.py").read().split("ident = lambda t: t")[0]
src = src.replace('print(f"[{label}] ran; {len(md.splitlines())} lines; matching:")', 'open(f"t5/o4_{label.split()[0]}.md","w").write(md); print(f"[{label}] ran; {len(md.splitlines())} lines; matching:")')
exec(src)
h17 = lambda t: t.replace("retention.ages: 1\n","retention.ages: 1, 7\n")
def zeros(t):
    rs = rows(t)
    for r in rs[1:]:
        if r[5]=="": r[5]="0"
    return out(rs)
run("blank D7 declared 1,7 (as case)", {"header": h17}, grep=("zzz",))
run("zero D7 declared 1,7 (immature cells as 0)", {"header": h17, "retention": zeros}, grep=("zzz",))
