import os, pathlib, shutil, subprocess, sys, re
sys.path.insert(0, '.')
from mutate import *
RANGES = [(0x00AD,0x00AD),(0x034F,0x034F),(0x061C,0x061C),(0x115F,0x1160),(0x17B4,0x17B5),(0x180B,0x180F),(0x200B,0x200F),(0x202A,0x202E),(0x2060,0x206F),(0x3164,0x3164),(0xFE00,0xFE0F),(0xFEFF,0xFEFF),(0xFFA0,0xFFA0),(0xFFF0,0xFFF8),(0x1BCA0,0x1BCA3),(0x1D173,0x1D17A),(0xE0000,0xE0FFF)]
rel = "src/analyst_iv_diagnose/figures.py"
orig = os.environ["ORIG"].split(":")[0]
import unicodedata
rows = []
for (lo, hi) in RANGES:
    for kind, (nlo, nhi) in (("low-1", (lo-1, hi)), ("high+1", (lo, hi+1))):
        edge = (lo-1) if kind == "low-1" else (hi+1)
        # a widened range changes is_blank only where the character is no format character already
        effective = unicodedata.category(chr(edge)) != "Cf"
        old = f"(0x{lo:04X}, 0x{hi:04X}),"
        new = f"(0x{nlo:04X}, 0x{nhi:04X}),"
        fresh()
        f = M / rel
        t = f.read_text(encoding="utf-8")
        assert t.count(old) == 1, old
        f.write_text(t.replace(old, new), encoding="utf-8")
        _, nf = run(["tests/test_figures.py", "-k", "a_character_is_blank"])
        shutil.copy(orig, M / "tests/test_figures.py")
        _, of = run(["tests/test_figures.py", "-k", "a_character_is_blank"])
        rows.append((old, kind, f"U+{edge:04X} {unicodedata.category(chr(edge))}", effective, len(nf), len(of)))
        print(rows[-1], flush=True)
