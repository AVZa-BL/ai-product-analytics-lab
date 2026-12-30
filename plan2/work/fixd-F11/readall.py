import sys
sys.path.insert(0, ".")
from tests.case_data import file_set
from analyst_iv_diagnose.header import read_header
from analyst_iv_diagnose.readers.players import read_players
from analyst_iv_diagnose.readers.retention import read_retention
from analyst_iv_diagnose.readers.table import read_table
for seed in (44, 1, 7, 99):
    for name in ("B", "C", "day_pair"):
        files = file_set(name, seed)
        hp = files["header"]
        h = read_header(hp.read_text(), source=hp.name, flags={}).header
        for role, fn in (("retention", lambda t: read_retention(t, h)), ("players", read_players)):
            if role in files:
                try:
                    r = fn(read_table(files[role].name, files[role].read_bytes()))
                    print(seed, name, role, "ok")
                except Exception as e:
                    print(seed, name, role, "REFUSED", str(e)[:200])
