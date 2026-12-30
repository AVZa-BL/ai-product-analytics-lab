from analyst_iv_diagnose.readers.table import read_table
from analyst_iv_diagnose.readers.players import read_players
from analyst_iv_diagnose.readers import retention
def pl(label, text, name="players.csv"):
    try:
        read_players(read_table(name, text.encode()))
        print(label, "-> read")
    except Exception as e:
        print(label, "->", type(e).__name__, e)
H = "player_id,date,first_seen\n"
pl("second first_seen", H+"a,2026-11-02,2026-11-01\na,2026-11-03,2026-11-01\nb,2026-11-03,2026-11-01\n")
pl("second first_seen (differs)", H+"a,2026-11-02,2026-11-01\na,2026-11-03,2026-11-02\n")
pl("empty id", H+"a,2026-11-02,2026-11-01\n,2026-11-02,2026-11-01\n")
pl("white-space id", H+"a,2026-11-02,2026-11-01\n  ,2026-11-02,2026-11-01\n")
pl("ok", H+"a,2026-11-02,2026-11-01\nb,2026-11-02,2026-11-01\n")
RH = "cohort_start,cohort_end,age,age_unit,cohort_size,retained,"
def rows(col, total, extra=""):
    out = RH + col + "\n"
    for d in range(16, 30):
        s = f"2026-11-{d}"
        out += f"{s},{s},1,day,100,40,{total}\n"
    return out
def ret(label, text, name="retention.csv"):
    try:
        retention.read_retention(read_table(name, text.encode()), None)
        print(label, "-> read")
    except Exception as e:
        print(label, "->", type(e).__name__, e)
case = open("RETCASE").read() if False else None
def seg(col, tot, vals=("iOS","Android")):
    out = RH + col + "\n"
    for d in range(16, 30):
        s = f"2026-11-{d}"
        for v in vals:
            out += f"{s},{s},1,day,50,20,{v}\n"
        out += f"{s},{s},1,day,100,40,{tot}\n"
    return out
ret("platform with all", seg("platform","all"))
ret("platform no all (iOS/Android only)", seg("platform","iOS"))
ret("total written All", seg("platform","All"))
ret("total written ALL", seg("platform","ALL"))
ret("total written Total", seg("platform","Total"))
ret("total blank", seg("platform",""))
ret("retention_pct column holding 0.4", seg("retention_pct","0.4", vals=("0.4","0.5")))
# 61 values with an all row: cap message; and 61 values without all: which comes first
def many(n, with_all):
    out = RH + "platform\n"
    for d in range(16, 18):
        s = f"2026-11-{d}"
        for i in range(n):
            out += f"{s},{s},1,day,5,2,v{i}\n"
        if with_all:
            out += f"{s},{s},1,day,{5*n},{2*n},all\n"
    return out
ret("61 values with all", many(61, True))
ret("61 values no all", many(61, False))
ret("60 values with all", many(60, True))
