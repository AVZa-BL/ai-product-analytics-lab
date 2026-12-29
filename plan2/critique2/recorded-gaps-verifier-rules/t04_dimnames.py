import sys, json, copy
sys.path.insert(0, '.')
from lib import *
from t04_variants import variant
from t04_meta import tx, rows
row = rows[2]
tests = {
 "country": [("By country,", True), ("By countries,", False), ("Across countries,", False), ("By country and platform", True), ("For each country,", True), ("Split by country:", True)],
 "device_type": [("By device_type,", True), ("By device type,", False), ("By device,", False), ("By device types,", False)],
}
for col, v1, v2, name in [("country","US","ROW","country"), ("device_type","phone","tablet","device")]:
    fx = fx_from_files(variant(col, v1, v2, name))
    for lead, expect_ok in tests[col]:
        r = tx(row, col, v1, v2)
        r["text"] = r["text"].replace(f"By {col},", lead if lead.endswith(",") else lead + ",") 
        ps = run_row(fx, r)
        print(f"{col:12} {r['text'][:60]!r:64} -> {'accept' if not ps else 'REFUSE: '+ps[0].message[:90]}")
