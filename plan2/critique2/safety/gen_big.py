import csv, sys, random
from datetime import date, timedelta
from pathlib import Path
random.seed(1)
out = Path(sys.argv[1]); n_countries = int(sys.argv[2]); days = int(sys.argv[3])
start = date(2026,11,29) - timedelta(days=days-1)
with open(out, "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["period","platform","country","value"])
    for d in range(days):
        day = (start+timedelta(days=d)).isoformat()
        for p in ("iOS","Android"):
            for c in range(n_countries):
                w.writerow([day,p,f"c{c}",random.randint(100,9999)])
