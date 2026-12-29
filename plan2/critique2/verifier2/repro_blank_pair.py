"""VERB2-02: two blank characters in one phrase (one inside a word, one as the gap) evade both readings of figures.readings."""
from repro_common import *
ZW = "\u200b"
cases = [("control due to", "it was due to"), ("one blank, gap", f"it was due{ZW}to"), ("one blank, inside", f"it was d{ZW}ue to"),
         ("pair due to", f"it was d{ZW}ue{ZW}to"), ("pair led to", f"fewer new players l{ZW}ed{ZW}to it"),
         ("pair is behind", f"fewer new players i{ZW}s{ZW}behind it"), ("pair responsible for", f"fewer new players are respon{ZW}sible{ZW}for it"),
         ("pair result in", f"it re{ZW}sulted{ZW}in")]
rows = [(l, ctx_where(f"iOS fell 12.07%; {t} fewer new players." if "players" not in t else f"iOS fell 12.07%; {t}.")) for l, t in cases]
report([l for l, _ in rows if l.startswith("pair")], rows)
