import re, sys
from analyst_iv_diagnose.quality import SHORT_NAMES
from analyst_iv_diagnose.hypotheses import UNREAD_PHRASES
names = list(SHORT_NAMES.values()) + list(UNREAD_PHRASES)
for a in names:
    for b in names:
        if a == b: continue
        if re.search(rf"(?<!\w){re.escape(b)}(?!\w)", a):
            print("SUBSTRING", repr(b), "in", repr(a))
        # suffix/prefix overlap at any char position
        for k in range(1, min(len(a), len(b))):
            if a.endswith(b[:k]) and not (k == len(b)):
                print("OVERLAP suffix(a)=prefix(b)", repr(a), repr(b), repr(b[:k]))
print(len(names), len(set(names)))
