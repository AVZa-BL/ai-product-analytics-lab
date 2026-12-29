src = open("t5/exports.py").read().split("ident = lambda t: t")[0]
exec(src)
# wide export (one row per cohort, D1/D7 columns, percent) as an analytics tool writes it
def wide(t):
    rs = rows(t)[1:]
    by = {}
    for r in rs:
        if r[6] != "all": continue
        by.setdefault((r[0], r[4]), {})[r[2]] = r[5]
    out_rows = [["Cohort date","Installs","D1","D7"]]
    for (d,n),v in by.items():
        out_rows.append([d, n, f"{100*int(v['1'])/int(n):.1f}%", (f"{100*int(v['7'])/int(n):.1f}%" if v.get('7') else "")])
    return out(out_rows)
run("W1 wide percent export (Cohort date, Installs, D1, D7)", {"retention": wide}, grep=("retention was","blocker"))
# wide with count columns named like the fixed ones
def long_pct_only(t):
    rs = rows(t); head = ["cohort_start","cohort_end","age","age_unit","retention"]
    new=[head]+[r[:4]+[f"{int(r[5])/int(r[4]):.4f}" if r[5] else ""] for r in rs[1:] if r[6]=="all"]
    return out(new)
run("W2 long percent-only export (no cohort_size/retained)", {"retention": long_pct_only}, grep=("retention was","blocker"))
# immature cells as 0 instead of blank
def zeros(t):
    rs = rows(t)
    for r in rs[1:]:
        if r[5]=="": r[5]="0"
    return out(rs)
run("Z1 immature cells written as 0 (not blank)", {"retention": zeros}, grep=("D7","retention was","blocker","provisional","not_yet","not yet"))
# age 0 rows added (retained = cohort_size)
def age0(t):
    rs = rows(t); extra=[]
    for r in rs[1:]:
        if r[2]=="1": extra.append([r[0],r[1],"0",r[3],r[4],r[4],r[6]])
    return out(rs+extra)
run("A0 age-0 rows added (D0 = 100%)", {"retention": age0}, grep=("retention was","blocker","D0","age"))
# header 'Platform' capitalised
run("H1 segment column header 'Platform'", {"retention": lambda t: t.replace("retained,platform","retained,Platform")}, grep=("retention was","blocker","not a segment column"))
