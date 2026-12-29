exec(open("t5_common.py").read())
import re, csv, io
def run(label, edits, setname="B", grep=("retention","D1","blocker")):
    files = file_set(setname)
    for role, fn in edits.items():
        files = edited(files, role, fn, tmp)
    req = DiagnoseRequest(paths=files, current=None, base=None, no_model=True, max_repairs=DEFAULT_MAX_REPAIRS)
    try:
        d = run_diagnosis(req).diagnosis
    except InputError as e:
        print(f"[{label}] InputError: {str(e)[:420]}"); return
    except Exception as e:
        print(f"[{label}] CRASH {type(e).__name__}: {str(e)[:300]}"); return
    md = render_markdown(d)
    lines = [l for l in md.splitlines() if any(g.lower() in l.lower() for g in grep)]
    print(f"[{label}] ran; {len(md.splitlines())} lines; matching:")
    for l in lines[:14]: print("     ", l[:230])
def rows(t): return list(csv.reader(io.StringIO(t)))
def out(rs, **kw):
    b = io.StringIO(); w = csv.writer(b, lineterminator="\n", **kw); w.writerows(rs); return b.getvalue()
ident = lambda t: t
run("baseline", {})
# E1: header without retention.ages (defaults 1,7,30)
run("E1 header has no retention.ages (case table has ages 1 and 7)", {"header": lambda t: t.replace("retention.ages: 1\n","")})
run("E1b header ages: 1,7 with the case table", {"header": lambda t: t.replace("retention.ages: 1\n","retention.ages: 1, 7\n")})
# E2: spreadsheet adds a percent column
def pct(t):
    rs = rows(t); rs[0].append("retention_pct")
    for r in rs[1:]:
        r.append("" if r[5]=="" else f"{100*int(r[5])/int(r[4]):.1f}%")
    return out(rs)
run("E2 extra percent column retention_pct", {"retention": pct})
# E3: total row at the bottom
def total(t):
    rs = rows(t); rs.append(["Total","","","","","",""]); return out(rs)
run("E3 total row 'Total,,,,,,'", {"retention": total})
def total2(t):
    rs = rows(t); n = sum(int(r[4]) for r in rs[1:] if r[6]=="all" and r[2]=="1")
    rs.append(["Total","Total","1","day",str(n),"","all"]); return out(rs)
run("E3b total row with Total/Total/1/day", {"retention": total2})
# E4: dates as text in US format
def usdates(t):
    rs = rows(t)
    for r in rs[1:]:
        for i in (0,1):
            y,m,d = r[i].split("-"); r[i] = f"{int(m)}/{int(d)}/{y}"
    return out(rs)
run("E4 dates 11/16/2026", {"retention": usdates})
def dt(t):
    rs = rows(t)
    for r in rs[1:]:
        for i in (0,1): r[i] = r[i] + " 00:00:00"
    return out(rs)
run("E4b dates with 00:00:00", {"retention": dt})
# E5: blank cohort_size on one row
def blanksize(t):
    rs = rows(t); rs[5][4] = ""; return out(rs)
run("E5 one blank cohort_size", {"retention": blanksize})
# E6: counts as floats
def floats(t):
    rs = rows(t)
    for r in rs[1:]:
        r[4] = r[4] + ".0"
        if r[5]: r[5] = r[5] + ".0"
    return out(rs)
run("E6 counts '584.0'", {"retention": floats})
# E7: thousands separators
def thou(t):
    rs = rows(t)
    for r in rs[1:]:
        r[4] = f"{int(r[4])*10:,}"; r[5] = f"{int(r[5])*10:,}" if r[5] else ""
    return out(rs)
run("E7 counts '5,840'", {"retention": thou})
# E9/E10/E11 delimiters, BOM, CRLF
run("E9 tab-separated", {"retention": lambda t: t.replace(",", "\t")})
run("E10 BOM + CRLF", {"retention": lambda t: "\ufeff" + t.replace("\n", "\r\n")})
run("E11 semicolons", {"retention": lambda t: t.replace(",", ";")})
# E12 segment value in other case
run("E12 'ios' lower-case in retention", {"retention": lambda t: t.replace(",iOS", ",ios")})
# E13 blank segment instead of all
run("E13 blank segment cell instead of 'all'", {"retention": lambda t: t.replace(",all\n", ",\n")})
# E14 'All' / 'Total' / '(total)' in segment column
run("E14 'All' capital", {"retention": lambda t: t.replace(",all\n", ",All\n")})
run("E14b '(total)'", {"retention": lambda t: t.replace(",all\n", ",(total)\n")})
