import json, os, shutil, sys, unicodedata
sys.path.insert(0, '.')
from mutate import *
RANGES = [(0x00AD,0x00AD),(0x034F,0x034F),(0x061C,0x061C),(0x115F,0x1160),(0x17B4,0x17B5),(0x180B,0x180F),(0x200B,0x200F),(0x202A,0x202E),(0x2060,0x206F),(0x3164,0x3164),(0xFE00,0xFE0F),(0xFEFF,0xFEFF),(0xFFA0,0xFFA0),(0xFFF0,0xFFF8),(0x1BCA0,0x1BCA3),(0x1D173,0x1D17A),(0xE0000,0xE0FFF)]
rel = "src/analyst_iv_diagnose/figures.py"
out = []
for (lo, hi) in RANGES:
    for kind, (nlo, nhi) in (("low", (lo-1, hi)), ("high", (lo, hi+1))):
        edge = (lo-1) if kind == "low" else (hi+1)
        cat = unicodedata.category(chr(edge))
        old = f"(0x{lo:04X}, 0x{hi:04X}),"
        new = f"(0x{nlo:04X}, 0x{nhi:04X}),"
        if cat in ("Cn", "Cf"):
            out.append({"range": old, "kind": kind, "edge": f"U+{edge:04X}", "category": cat, "recorded": False})
            continue
        fresh()
        f = M / rel
        t = f.read_text(encoding="utf-8")
        assert t.count(old) == 1, old
        f.write_text(t.replace(old, new), encoding="utf-8")
        _, nf = run(["tests/test_figures.py", "-k", "a_character_is_blank"])
        ids = [l.split(" ")[1].split("::", 1)[1] for l in nf]
        out.append({"range": old, "kind": kind, "edge": f"U+{edge:04X}", "category": cat, "recorded": True, "failed": ids, "ranges": f"{old} -> {new}"})
        print(out[-1], flush=True)
json.dump(out, open("sweep2.json", "w"), indent=1)
