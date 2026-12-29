"""Retention table with another segment column: build fixtures and report what the ledger holds."""
import sys, csv, io, re, json, shutil
from pathlib import Path
sys.path.insert(0, '.')
from lib import *
from tests.case_data import file_set

OUT = Path(__file__).parent / "variants"; OUT.mkdir(exist_ok=True)

def variant(col, v1, v2, name):
    fs = dict(file_set("B"))
    text = Path(fs["retention"]).read_text()
    lines = text.splitlines()
    head = lines[0].split(",")
    i = head.index("platform"); head[i] = col
    out = [",".join(head)]
    for l in lines[1:]:
        c = l.split(",")
        c[i] = {"iOS": v1, "Android": v2}.get(c[i], c[i])
        out.append(",".join(f'"{x}"' if ("," in x) else x for x in c))
    d = OUT / name; d.mkdir(exist_ok=True)
    (d / "retention.csv").write_text("\n".join(out) + "\n")
    fs["retention"] = d / "retention.csv"
    return fs

if __name__ == "__main__":
    for col, v1, v2, name in [("country","US","ROW","country"), ("device_type","phone","tablet","device"), ("region","North America","Rest of world","region")]:
        try:
            fs = variant(col, v1, v2, name)
            fx = fx_from_files(fs)
            fams = [e.location for e in fx.ledger if e.location.startswith("split") and f'dim="{col}"' in e.location and "D1" not in e.location]
            n = sum(1 for e in fx.ledger if f'dim="{col}"' in e.location)
            print(name, "ok; entries with dim:", n, "| installs:", sum(1 for e in fx.ledger if e.location.startswith("installs") and f'dim="{col}"' in e.location))
        except Exception as ex:
            print(name, "ERR", type(ex).__name__, str(ex)[:300])
