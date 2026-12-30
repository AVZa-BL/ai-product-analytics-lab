from analyst_iv_diagnose.readers.table import read_table
from analyst_iv_diagnose.readers.players import read_players
from analyst_iv_diagnose.readers.retention import read_retention
from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.header import Header
def try_(label, fn):
    try:
        r = fn(); print(label, "-> READ OK")
    except InputError as e:
        print(label, "->", str(e)[:300])
P = lambda text: (lambda: read_players(read_table("players.csv", text.encode())))
try_("players empty id", P("player_id,date,first_seen\n,2026-11-23,2026-11-01\n"))
try_("players empty id x2 one date", P("player_id,date,first_seen\n,2026-11-23,2026-11-01\n,2026-11-23,2026-11-01\n"))
try_("players twice a date", P("player_id,date,first_seen\na,2026-11-23,2026-11-01\na,2026-11-23,2026-11-01\n"))
try_("players two first_seen", P("player_id,date,first_seen\na,2026-11-23,2026-11-01\na,2026-11-24,2026-11-02\n"))
try_("players upper-case header", P("Player_ID,date,first_seen\na,2026-11-23,2026-11-01\n"))
try_("players whitespace id", P("player_id,date,first_seen\n ,2026-11-23,2026-11-01\n"))
try_("players id a vs A", P("player_id,date,first_seen\na,2026-11-23,2026-11-01\nA,2026-11-23,2026-11-01\n"))
base = "cohort_start,cohort_end,age,age_unit,cohort_size,retained,platform\n"
R = lambda body: (lambda: read_retention(read_table("retention.csv", (base+body).encode()), None))
row = lambda p, a="1": f"2026-11-16,2026-11-16,{a},day,100,40,{p}\n"
try_("retention ok", R(row("all")+row("iOS")))
try_("retention platform column no all", R(row("iOS")+row("Android")))
try_("retention total as All", R(row("All")+row("iOS")))
try_("retention total as Total", R(row("Total")+row("iOS")))
try_("retention total blank", R(row("")+row("iOS")))
try_("retention segment only 'all' ALL", R(row("ALL")+row("iOS")))
print("---- cap vs no-all")
body = row("all") + "".join(row(f"v{i}") for i in range(61))
try_("61 segment values with an all row", R(body))
body2 = "".join(row(f"{i}.5") for i in range(61))
try_("61 distinct percents, no all row", R(body2))
body3 = row("all") + row("iOS")
try_("total-only table (no segment column)", lambda: read_retention(read_table("retention.csv", ("cohort_start,cohort_end,age,age_unit,cohort_size,retained\n2026-11-16,2026-11-16,1,day,100,40\n").encode()), None))
