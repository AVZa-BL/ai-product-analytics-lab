from vfx import *
LM = "Active players in the window"
def lc(stat): return f'lifecycle|metric="{LM}"|win="W1"|seg="all"|stat="{stat}"'
WD = 'window|win="W1"|stat="dates"'
base = [lc("churned"), lc("active_before"), WD]
def row(text): return mk(text, base, "daypair", section="where", kind="describes", metric=LM, segment="all", event="none")
for lbl, w in {"plain": "lost for good", "hyphens": "lost-for-good", "NBSP": "lost\u00a0for\u00a0good", "double": "lost  for  good", "ZWSP": "lo\u200bst for good", "Cyrillic o": "l\u043est for good", "newline": "lost\nfor good"}.items():
    show(f"D19 {lbl}", row(f"5,589 of the 5,997 players active on 2026-11-22 were {w} by 2026-11-29."), False)
