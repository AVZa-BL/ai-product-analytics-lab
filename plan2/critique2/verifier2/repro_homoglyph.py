"""VERB2-05: look-alike letters that no table holds (x, j, g, q, small capitals) hide listed words; the module comment says no listed word has a j or an x."""
from repro_common import *
cases = [("control Latin", "fewer new players explain it"), ("Cyrillic е (in table)", "fewer new players \u0435xplain it"),
         ("Cyrillic х U+0445 in explain", "fewer new players e\u0445plain it"), ("Greek chi in explain", "fewer new players e\u03c7plain it"),
         ("Cyrillic х in expected", "it is e\u0445pected"), ("Cyrillic ј U+0458 in major", "a ma\u0458or share"), ("Cyrillic ј in majority", "the ma\u0458ority of it"),
         ("g U+0261 in good", "a \u0261ood sign"), ("q U+051B in quit", "players \u051buit"), ("small capital L U+029F in clearly", "c\u029fearly fewer new players")]
rows = [(l, ctx_where(f"iOS fell 12.07%; {t}.")) for l, t in cases]
report([l for l, _ in rows if "Cyrillic е" not in l and "control" not in l], rows)
