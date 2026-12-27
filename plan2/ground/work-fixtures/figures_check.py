"""Check every figure the contract (and the design) states about the case.

Two sources, never mixed in one row:
  * `ledger`   : the T17 ledger written by build_case.py (the real built code);
  * `files`    : an independent standard-library computation from the case files (for the families
                 the built code does not compute yet: retention, installs, lifecycle, looks), using
                 only the definitions of the contract (4.1, 4.5, 4.6, 4.8, 4.11);
  * `stand-in` : the output of the committed stand-in tests/case/case_numbers.py (work-fixtures/case_numbers.out).

Writes work-fixtures/figures_check.json.  Run with the ref venv python.
"""

import csv
import datetime as dt
import json
import math
import sys
from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from statistics import NormalDist

G = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground")
FILES = G / "work-fixtures" / "casefiles"
LEDGER = json.load(open(G / "oracle-reuse" / "data" / "case_ledger.json"))["entries"]
sys.path.insert(0, str(G / "ref" / "analyst-iv-diagnose" / "src"))
from analyst_iv_diagnose.locations import make  # noqa: E402

METRIC = "Daily active players"


def led(kind, **keys):
    loc = make(kind, **keys)
    found = [e for e in LEDGER if e["location"] == loc]
    return found[0] if len(found) == 1 else None


def r(x, places):
    q = Decimal(1).scaleb(-places)
    return str(Decimal(repr(x)).quantize(q, rounding=ROUND_HALF_UP)) if not isinstance(x, Decimal) else str(x.quantize(q, rounding=ROUND_HALF_UP))


rows = []


def add(figure, line, stated, source, computed, note=""):
    ok = None if computed is None else (str(stated) == str(computed))
    rows.append(
        {"figure": figure, "contract_line": line, "stated": str(stated), "source": source,
         "computed": None if computed is None else str(computed), "agrees": ok, "note": note}
    )


# ------------------------------------------------------------------ ledger (T17) figures
def L(text_of, kind, **keys):
    e = led(kind, **keys)
    if e is None:
        return None
    return e["text"] if not e["withheld"] else "WITHHELD"


mv = dict(metric=METRIC, win="W1", seg="all")
add("headline mean, base", 10, "5688.7", "ledger", L(0, "movement", stat="base", **mv))
add("headline mean, current", 10, "5234.4", "ledger", L(0, "movement", stat="current", **mv))
add("headline change", 10, "-7.99", "ledger", L(0, "movement", stat="change_pct", **mv))
add("headline change (value; the contract writes 454.3 only in the rise recipe, which is the case with the sign turned)", 27, "454.3", "ledger", L(0, "movement", stat="change", **mv).lstrip("-"))
sp = lambda seg, stat, dim="platform": L(0, "split", metric=METRIC, win="W1", dim=dim, seg=seg, stat=stat)  # noqa: E731
add("iOS own change", 10, "-12.07", "ledger", sp("platform=iOS", "own_change_pct"))
add("iOS share of net change", 10, "107.5", "ledger", sp("platform=iOS", "share_of_change"))
add("Android own change", 10, "2.08", "ledger", sp("platform=Android", "own_change_pct"))
add("iOS contribution pp (D5 example; the entry holds the fraction, 3.2)", 406, "-8.59", "ledger",
    r(Decimal(sp("platform=iOS", "contribution_pp")) * 100, 2), "entry text " + sp("platform=iOS", "contribution_pp"))
add("Android share_base (D6 direction example)", 438, "28.8", "ledger", sp("platform=Android", "share_base"))
add("iOS share_base (gate line 3: 71.2% of the base)", 566, "71.2", "ledger", sp("platform=iOS", "share_base"))
add("US share of net change", 194, "62.5", "ledger", sp("country=US", "share_of_change", dim="country"))
add("US share_base", 194, "51.0", "ledger", sp("country=US", "share_base", dim="country"))
add("US own change (D8 example)", 453, "-9.79", "ledger", sp("country=US", "own_change_pct", dim="country"))
add("iOS in the US own change (D5 crossed example)", 407, "-11.54", "ledger",
    L(0, "split", metric=METRIC, win="W1", dim="(crossed)", seg="platform=iOS;country=US", stat="own_change_pct"))
add("iOS in the ROW own change (design step 1)", "design 175", "-12.91", "ledger",
    L(0, "split", metric=METRIC, win="W1", dim="(crossed)", seg="platform=iOS;country=ROW", stat="own_change_pct"))
rg = lambda win, stat, seg="all": L(0, "range", metric=METRIC, win=win, seg=seg, stat=stat)  # noqa: E731
add("W1 range n", 433, "12", "ledger", rg("W1", "n"))
add("W1 range p_min", 433, "0.0769", "ledger", rg("W1", "p_min"))
add("W1 range median", 433, "0.49", "ledger", rg("W1", "median"))
add("W1 range position", 9.4, "beyond_all", "ledger", rg("W1", "position"))
add("W1 onset of the total", "design 177", "2026-11-25", "ledger", rg("W1", "onset"))
add("W0 range current (base window change)", 170, "0.14", "ledger", rg("W0", "current"))
add("W0 range n", 170, "11", "ledger", rg("W0", "n"))
add("W0 range p_min", 170, "0.0833", "ledger", rg("W0", "p_min"))
add("W0 range position", 170, "within", "ledger", rg("W0", "position"))
add("five_percent_n", 169, "19", "ledger", rg("W1", "five_percent_n"))
add("premise size_brief", 455, "8%", "ledger", L(0, "premise", stat="size_brief"))
add("premise cause_event (contract: ev5 once the log is read)", 264, "ev5", "ledger", L(0, "premise", stat="cause_event"),
    "T17 has no change log: the entry reads none; this is a build-stage difference, not a contract error")
add("premise other_metric_agrees starts with yes", 264, "yes", "ledger",
    (L(0, "premise", stat="other_metric_agrees") or "").split(":")[0],
    "T17 has no retention table: not_computable")
add("check (all) n_not_checkable", 386, "3", "ledger", L(0, "check", name="(all)", stat="n_not_checkable"),
    "contract D2 counts row: three checks could not be run with the case's log, retention table and players file; T17 passes no players file and runs no log")
add("check (all) n_passed (case with players file: 4 of 7)", "inferred 386, 564", "4", "ledger", L(0, "check", name="(all)", stat="n_passed"),
    "inferred: window_shape, rows_complete, parts_sum_to_total and players_tie_out pass when the players file is given")
add("looks m (contract, case: 7)", 268, "7", "ledger", L(0, "looks", stat="m"), "needs the log (iOS and Android series) and the retention table")
add("looks k (contract, case: 3)", 268, "3", "ledger", L(0, "looks", stat="k"), "needs the log and the retention table")
add("looks m with log, no retention (noretention)", "section 1 table 19", "4", "ledger", L(0, "looks", stat="m"), "needs the log")
add("looks k with log, no retention (noretention)", "section 1 table 19", "2", "ledger", L(0, "looks", stat="k"), "needs the log")

# ------------------------------------------------------------------ files: retention
ret = list(csv.DictReader(open(FILES / "retention.csv", newline="")))
d1 = [x for x in ret if x["age"] == "1"]
W1 = [dt.date(2026, 11, 23) + dt.timedelta(n) for n in range(7)]
W0 = [dt.date(2026, 11, 16) + dt.timedelta(n) for n in range(7)]


def sums(rows_, seg, days):
    n = k = 0
    for x in rows_:
        if x["platform"] == seg and dt.date.fromisoformat(x["cohort_start"]) in days:
            n += int(x["cohort_size"])
            k += int(x["retained"])
    return n, k


cells = {seg: {"b": sums(d1, seg, W0), "c": sums(d1, seg, W1)} for seg in ("all", "iOS", "Android")}
rate = {seg: {t: Decimal(v[t][1]) / Decimal(v[t][0]) for t in ("b", "c")} for seg, v in cells.items()}
pct = lambda x: r(x * 100, 2)  # noqa: E731
add("D1 retention base (all)", 10, "37.50", "files", pct(rate["all"]["b"]))
add("D1 retention current (all)", 10, "35.41", "files", pct(rate["all"]["c"]))
add("D1 retention iOS base", 10, "44.34", "files", pct(rate["iOS"]["b"]))
add("D1 retention iOS current", 10, "45.85", "files", pct(rate["iOS"]["c"]))
add("D1 retention Android base", 10, "26.46", "files", pct(rate["Android"]["b"]))
add("D1 retention Android current", 10, "26.67", "files", pct(rate["Android"]["c"]))
add("D1 change (all), pp", 386, "-2.08", "files", r((rate["all"]["c"] - rate["all"]["b"]) * 100, 2))
w = {seg: {t: Decimal(cells[seg][t][0]) / Decimal(cells["all"][t][0]) for t in ("b", "c")} for seg in ("iOS", "Android")}
rate_eff = sum((w[s]["b"] + w[s]["c"]) / 2 * (rate[s]["c"] - rate[s]["b"]) for s in w)
mix_eff = sum((rate[s]["b"] + rate[s]["c"]) / 2 * (w[s]["c"] - w[s]["b"]) for s in w)
add("rate effect (pp)", 10, "+0.91", "files", ("+" if rate_eff > 0 else "") + r(rate_eff * 100, 2))
add("mix effect (pp)", 10, "-2.99", "files", r(mix_eff * 100, 2))
from fractions import Fraction  # noqa: E402
fr = {s_: {t: Fraction(cells[s_][t][1], cells[s_][t][0]) for t in ("b", "c")} for s_ in cells}
fw = {s_: {t: Fraction(cells[s_][t][0], cells["all"][t][0]) for t in ("b", "c")} for s_ in ("iOS", "Android")}
exact = sum((fw[s_]["b"] + fw[s_]["c"]) / 2 * (fr[s_]["c"] - fr[s_]["b"]) for s_ in fw) + sum(
    (fr[s_]["b"] + fr[s_]["c"]) / 2 * (fw[s_]["c"] - fw[s_]["b"]) for s_ in fw)
add("rate + mix equals the change (exact fractions)", 200, "True", "files", exact == fr["all"]["c"] - fr["all"]["b"])
add("iOS share of installs base (D10 example: 61.7%)", 411, "61.7", "files", r(w["iOS"]["b"] * 100, 1))
add("iOS share of installs current (45.6%)", 411, "45.6", "files", r(w["iOS"]["c"] * 100, 1))
add("Android share of installs base (38.3%)", 411, "38.3", "files", r(w["Android"]["b"] * 100, 1))
add("Android share of installs current (54.4%)", 411, "54.4", "files", r(w["Android"]["c"] * 100, 1))
add("reversal: rate rose in both platforms, overall fell", 412, "True", "files",
    rate["iOS"]["c"] > rate["iOS"]["b"] and rate["Android"]["c"] > rate["Android"]["b"] and rate["all"]["c"] < rate["all"]["b"])


def wilson(k, n, z):
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return centre - half, centre + half


def newcombe(k1, n1, k0, n0, z):  # change = current(1) - base(0)
    p1, p0 = k1 / n1, k0 / n0
    l1, u1 = wilson(k1, n1, z)
    l0, u0 = wilson(k0, n0, z)
    dlt = p1 - p0
    return dlt - math.sqrt((p1 - l1) ** 2 + (u0 - p0) ** 2), dlt + math.sqrt((u1 - p1) ** 2 + (p0 - l0) ** 2)


z95 = NormalDist().inv_cdf(1 - 0.025)
lo, hi = newcombe(cells["all"]["c"][1], cells["all"]["c"][0], cells["all"]["b"][1], cells["all"]["b"][0], z95)
add("Newcombe low, total D1 (pp)", 384, "-3.92", "files", r(lo * 100, 2))
add("Newcombe high, total D1 (pp)", 384, "-0.24", "files", r(hi * 100, 2))
zseg = NormalDist().inv_cdf(1 - 0.025 / 2)  # m_seg = 1 age x 2 segment values
seg_excl = {}
for s in ("iOS", "Android"):
    lo_s, hi_s = newcombe(cells[s]["c"][1], cells[s]["c"][0], cells[s]["b"][1], cells[s]["b"][0], zseg)
    seg_excl[s] = (r(lo_s * 100, 2), r(hi_s * 100, 2), lo_s > 0 or hi_s < 0)
add("segment intervals (Bonferroni m_seg 2) exclude 0: iOS, Android", 219, "(False, False)", "files",
    (seg_excl["iOS"][2], seg_excl["Android"][2]), f"iOS {seg_excl['iOS'][:2]}, Android {seg_excl['Android'][:2]}")

# looks: series total W1, W0, iOS, Android (4: from the range file of the stand-in); exceeded = beyond_all
# the stand-in output says: total beyond_all, iOS beyond_all, Android within; W0 within.
k_series = 2
k_intervals = 1 if (lo > 0 or hi < 0) else 0
k_intervals += sum(1 for s in ("iOS", "Android") if seg_excl[s][2])
add("looks m = 4 series + 3 intervals + 0 contrasts", 268, "7", "files", 4 + 3 + 0, "m by construction (4.11); not a computation of the data")
add("looks k = 2 series beyond_all + intervals excluding 0", 268, "3", "files", k_series + k_intervals,
    "series flags from the stand-in output (total and iOS beyond_all)")

# ------------------------------------------------------------------ files: installs (2-week table)
def installs(seg, days):
    return sum(int(x["cohort_size"]) for x in d1 if x["platform"] == seg and dt.date.fromisoformat(x["cohort_start"]) in days)


ch = lambda seg: (Decimal(installs(seg, W1)) / Decimal(installs(seg, W0)) - 1) * 100  # noqa: E731
add("iOS installs change", 260, "-49.40", "files", r(ch("iOS"), 2))
add("all installs change", 260, "-31.48", "files", r(ch("all"), 2))
add("Android installs change", 260, "-2.60", "files", r(ch("Android"), 2))


def below(seg):
    first, n = None, 0
    for d in W1:
        a = installs(seg, [d])
        b = installs(seg, [d - dt.timedelta(7)])
        if a < b:
            n += 1
            first = first or d
    return str(first), n


add("iOS first day below / days below", 260, "('2026-11-23', 7)", "files", below("iOS"))
add("all first day below / days below", 260, "('2026-11-23', 7)", "files", below("all"))
add("Android first day below / days below", 260, "('2026-11-24', 3)", "files", below("Android"))

# ------------------------------------------------------------------ files: lifecycle (day pair)
active = defaultdict(set)
first_seen = {}
with open(FILES / "players.csv", newline="") as f:
    for row in csv.DictReader(f):
        active[row["date"]].add(row["player_id"])
        first_seen[row["player_id"]] = row["first_seen"]


def transition(early, late):
    A, B = active[early], active[late]
    new = {p for p in B if first_seen[p] >= late}
    retained = A & B
    resurrected = {p for p in B - A if first_seen[p] < late}
    churned = A - B
    assert len(B) == len(new) + len(retained) + len(resurrected) and len(A) == len(retained) + len(churned)
    return dict(active_before=len(A), active_after=len(B), new=len(new), retained=len(retained),
                resurrected=len(resurrected), churned=len(churned))


t1 = transition("2026-11-22", "2026-11-29")
t0 = transition("2026-11-15", "2026-11-22")
add("daypair new", "design 180", "601", "files", t1["new"])
add("daypair retained", "design 180", "408", "files", t1["retained"])
add("daypair resurrected", "design 180", "4192", "files", t1["resurrected"])
add("daypair churned", "design 180; 443", "5589", "files", t1["churned"])
add("active on 2026-11-22", 443, "5997", "files", t1["active_before"])
add("new in the previous transition", 443, "965", "files", t0["new"])
add("players.csv data rows", 11, "116229", "files", sum(len(v) for v in active.values()))
add("players.csv size in MB (3.5)", 11, "3.5", "files", r(Decimal((FILES / "players.csv").stat().st_size) / Decimal(1_000_000), 1))

# ------------------------------------------------------------------ files: retention6w
r6 = list(csv.DictReader(open(FILES / "retention6w.csv", newline="")))
alld = sorted({x["cohort_start"] for x in r6})
add("retention6w cohort days", 22, "42", "files", len(alld))
add("retention6w first and last day", 22, "2026-10-19..2026-11-29", "files", f"{alld[0]}..{alld[-1]}")
add("retention6w ages", 22, "{'1'}", "files", {x["age"] for x in r6})

# ------------------------------------------------------------------ the log
cl = list(csv.DictReader(open(FILES / "changelog.csv", newline="")))
add("logged events", 10, "6", "files", len(cl))
add("ev5 start/kind/scope/text", 10, "2026-11-19 release platform=iOS iOS 3.4: new tutorial and SDK update", "files",
    " ".join([cl[4]["start"], cl[4]["kind"], cl[4]["scope"], cl[4]["text"]]))

# ------------------------------------------------------------------ stand-in output (case_numbers.out)
out = (G / "work-fixtures" / "case_numbers.out").read_text()


def has(text):
    return text in out


add("stand-in: iOS onset 2026-11-23, total onset 2026-11-25", "design 177", "True", "stand-in",
    has("platform=iOS       W1 beyond_all n=12 c=-12.07") and "(datetime.date(2026, 11, 23), 7)" in out and "(datetime.date(2026, 11, 25), 5)" in out)
add("stand-in: iOS range n12 median 0.58 (D11 example)", 413, "True", "stand-in", has("c=-12.07 median=+0.58"))
add("stand-in: ev5 lag_start 4, in window", 414, "True", "stand-in", has("ev5 iOS 3.4: new tutorial and SDK upda") and "lag_start 4 lag_end 4 in_window True" in out)
add("stand-in: ev5 overlaps ev4, ev6; ev6 in scope", 256, "True", "stand-in", "overlaps ['ev4', 'ev6'] in scope ['ev6']" in out)
add("stand-in: n_in_L 2 (ev4, ev5); n_on_onset_day 0; at least 2 on 11 of 14", 256, "True", "stand-in",
    "n_in_L 2 ['ev4', 'ev5']; n_on_onset_day 0; at least 2 on 11 of 14 days; histogram {1: 3, 2: 7, 3: 4}" in out)
add("stand-in: contrast ev5 retention6w 42.65 -> 45.57, +2.92 pp [+0.60, +5.23]", 258, "True", "stand-in",
    "rate_before 42.65% rate_from 45.57% change +2.92 pp [+0.60, +5.23]" in out)
add("stand-in: iOS installs onset 2026-11-23 on the six-week table", 260, "True", "stand-in",
    "iOS first 2026-11-23 days_below 7 change -49.40% onset 2026-11-23" in out)
two = out.split("== contrast, 2-week table (case)")[1]
add("stand-in: two-week table has no contrast days for ev4, ev5, ev6", 258, "True", "stand-in",
    two.count("too few comparable cohort days") == 3)

# ------------------------------------------------------------------ added: generator line counts, Android scope share
CASE_DIR = G.parent / "base2" / "analyst-iv-diagnose" / "docs" / "design" / "case"
add("committed generator line counts sim/make_files/gen_retention/case_numbers", 11, "141/102/39/181", "files",
    "/".join(str(len((CASE_DIR / n).read_text().split("\n")) - 1) for n in ("sim.py", "make_files.py", "gen_retention.py", "case_numbers.py")),
    "counted as newline-terminated lines of the committed docs/design/case files")
d_all = Decimal(L(0, "movement", stat="change", **mv))
d_and = Decimal(sp("platform=Android", "change"))
share_and = d_and / d_all * 100
add("Android scope share of the net change (F1w Fail example, line 479; relation.scope_share of ev4)", 479, "-7.5", "ledger",
    r(share_and, 1), "Android split.change 34.1 over movement.change -454.3 from the ledger; the ledger holds split.share_of_change for Android as "
    + repr(L(0, "split", metric=METRIC, win="W1", dim="platform", seg="platform=Android", stat="share_of_change")) + " (withheld under share_floor 10.0)")
add("Android share is negative and under share_floor so scope_moved is no", 249, "True", "ledger", share_and < 0 and abs(share_and) < 10)

json.dump(rows, open(G / "work-fixtures" / "figures_check.json", "w"), indent=1, default=str)
bad = [x for x in rows if x["agrees"] is False]
print(len(rows), "figures;", sum(1 for x in rows if x["agrees"]), "agree;", len(bad), "differ;", sum(1 for x in rows if x["agrees"] is None), "not computed")
for x in bad:
    print("DIFF", x["figure"], "| stated", x["stated"], "| computed", x["computed"], "|", x["source"], "|", x["note"])
