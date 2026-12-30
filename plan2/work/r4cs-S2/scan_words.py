import re
from analyst_iv_diagnose import verify_claims as vc
from analyst_iv_diagnose.verify_binding import LAG_WORDS
from analyst_iv_diagnose.gates import _NO_ONSET
old = "no onset was found: the series does not move in the headline's direction on any day of the pair"
for label, text in (("old", old), ("new", _NO_ONSET)):
    hits = []
    for name, wc in vc.WORD_CLASSES.items():
        pat = vc._pattern(tuple(wc.forms))
        for m in pat.finditer(text.lower()):
            hits.append((name, m.group(0)))
    absent = vc._pattern(vc._ABSENCE).findall(text.lower())
    lag = LAG_WORDS.findall(text)
    loose = vc._pattern(vc._LOOSE).findall(text.lower())
    print(label, "|", text)
    print("   class hits:", hits)
    print("   absence:", absent, "lag frame:", lag, "loose:", loose)
