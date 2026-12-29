import csv, io, json, sys, re, traceback, time
from h import *
from p3 import analyse
rows = list(csv.reader(open(BASE / "retention.csv", encoding="utf-8")))
raw = (BASE / "retention.csv").read_bytes()
def run(label, data):
    t = time.time()
    try:
        o = analyse(label, retention=data)
    except Exception as e:
        print(label, "HARNESS", e)
    print("    %.1fs" % (time.time() - t))
run("bom", b"\xef\xbb\xbf" + raw)
run("bom_twice", b"\xef\xbb\xbf\xef\xbb\xbf" + raw)
run("nul", raw.replace(b"iOS", b"i\x00S", 1))
run("surrogate_cesu", raw.replace(b"iOS", b"i\xed\xa0\x80S", 1))
run("latin1", raw.replace(b"iOS", b"i\xe9S", 1))
run("crlf", raw.replace(b"\n", b"\r\n"))
run("cr_only", raw.replace(b"\n", b"\r"))
run("header_bom_in_col", raw.replace(b"cohort_start", b"\xef\xbb\xbfcohort_start", 1))
run("zero_width_in_value", raw.replace(b"iOS", "i\u200bOS".encode()))
run("nbsp", raw.replace(b"iOS", "i\u00a0OS".encode()))
run("trailing_space_all", raw.replace(b",all", b",all "))
run("ALL_upper", raw.replace(b",all", b",ALL"))
run("longcell_131k", raw.replace(b"iOS", b"x"*131000))
run("longcell_131073", raw.replace(b"iOS", b"x"*131073, 1))
# 100k rows: many cohort days
big = [rows[0]]
import datetime
d0 = datetime.date(2026, 11, 16)
for k in range(100_000 // 6):
    day = d0 + datetime.timedelta(days=k % 14)
    for age in ("1", "7"):
        for seg in ("iOS", "Android", "all"):
            big.append([day.isoformat(), day.isoformat(), age, "day", "500", "200", seg])
buf = io.StringIO(); csv.writer(buf, lineterminator="\n").writerows(big)
run("rows100k_dups", buf.getvalue())
# 100k distinct cohort days (years)
big = [rows[0]]
d0 = datetime.date(1800, 1, 1)
for k in range(33_000):
    day = d0 + datetime.timedelta(days=k)
    for seg in ("iOS", "Android", "all"):
        big.append([day.isoformat(), day.isoformat(), "1", "day", "500", "200", seg])
buf = io.StringIO(); csv.writer(buf, lineterminator="\n").writerows(big)
run("rows100k_distinct_days", buf.getvalue())
