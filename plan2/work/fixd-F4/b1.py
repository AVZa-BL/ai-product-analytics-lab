from probe import *
# 1. reversal: use the pass row 7 and fail row 33 (fell)
rev_pass = base("retention_words:7:")
print(rev_pass["text"]); print(rev_pass["cites"])
rev_fail = base("retention_words:8:")
for verb in ("rose", "fell"):
    for sep, name in ((" ", "single space"), ("  ", "double"), ("\n", "newline"), ("\u00a0", "nbsp"), ("\u2009", "thin"), ("\t", "tab")):
        t = rev_pass["text"].replace("rose in both platforms", f"{verb} in both{sep}platforms")
        go(f"{verb}/{name}", t, rev_pass)
