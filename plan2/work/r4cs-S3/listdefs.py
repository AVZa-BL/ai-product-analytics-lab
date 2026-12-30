import sys, re
sys.path.insert(0, sys.argv[1])
import importlib.util
spec = importlib.util.spec_from_file_location("ch", sys.argv[1] + "/check_headers.py")
ch = importlib.util.module_from_spec(spec); spec.loader.exec_module(ch)
from pathlib import Path
heavy = ch.definitions(Path(sys.argv[2]).read_text())
mine = ch.definitions(Path(sys.argv[3]).read_text())
tables = ch.definitions(Path(sys.argv[4]).read_text())
head = ch.header(Path(sys.argv[3]).read_text())
print("heavy defs", len(heavy), "report.py defs", len(mine), "tables.py defs", len(tables))
adapted = ch.names(head, "Adapted here"); kept = ch.names(head, "Kept as written there")
thead = ch.header(Path(sys.argv[4]).read_text())
print("report header kept:", kept)
print("tables header:", thead)
originals = {was for _, was in adapted}
gone = [n for n in heavy if n not in mine and n not in originals]
print("gone", len(gone))
tgone = [n for n in gone if n in tables]
print("in tables.py by name", len(tgone), tgone)
rest = [n for n in gone if n not in tables]
print("rest", len(rest))
for n in rest:
    print(n, len(heavy[n].splitlines()))
