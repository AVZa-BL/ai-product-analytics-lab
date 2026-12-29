src = open("t5/exports.py").read().split("ident = lambda t: t")[0]
exec(src)
# E2b: only total rows + a percent column, 14 cohorts (no segment columns in the case's table sense)
def only_all_pct(t):
    rs = rows(t); head = rs[0]; keep = [head] + [r for r in rs[1:] if r[6]=="all" and r[2]=="1"]
    keep[0] = head[:6] + ["retention_pct"]
    new = [keep[0]]
    for r in keep[1:]:
        new.append(r[:6] + [f"{100*int(r[5])/int(r[4]):.1f}%"])
    return out(new)
run("E2b only total rows, D1, plus retention_pct (no segment column)", {"retention": only_all_pct, "header": lambda t: t}, grep=("retention was","segment","blocker","missing","D1 retention","retention_pct"))
# E2c: segment table + percent column with fewer than 60 distinct pct values (round to whole percent)
def pct_round(t):
    rs = rows(t); rs[0].append("retention_pct")
    for r in rs[1:]:
        r.append("" if r[5]=="" else f"{round(100*int(r[5])/int(r[4]))}%")
    return out(rs)
run("E2c percent column rounded to whole % (<60 distinct)", {"retention": pct_round}, grep=("retention","segment"))
# E12 detail
run("E12 'ios'/'android' lower-case segments", {"retention": lambda t: t.replace(",iOS",",ios").replace(",Android",",android")}, grep=("ios","android","platform=","retention was"))
