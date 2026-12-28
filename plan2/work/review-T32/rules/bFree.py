from lib import *
R = rows("reasons")
FREE = next(r for r in R if r["id"]=="D16-free" and r["ok"])
HOLD = next(r for r in R if r["id"]=="D16-order" and r["ok"])
T = FREE["text"]
FIRST = "Hold back the iOS 3.4 tutorial from 10% of new iOS players for 2 weeks and compare daily active players with the exposed group"
assert T.startswith(FIRST)
def free(first=None, **kw):
    t = T if first is None else T.replace(FIRST, first, 1)
    row = dict(FREE); row.update(kw); row["text"] = kw.get("text", t)
    return row
def T2(old, new):
    return dict(FREE, text=T.replace(old, new, 1))
print("== base"); show("base", FREE, True)
# --- markers in later clauses / capitals / inside other words / whitespace variants
cases = [
 ("M1 marker 'that' in first clause", free(FIRST + " that the group sees"), False),
 ("M2 'so that' first", free("Hold back the iOS 3.4 tutorial so that fewer players leave"), False),
 ("M3 'in order to' first", free("Hold back the iOS 3.4 tutorial in order to compare"), False),
 ("M4 'to win back' first", free("Hold back the iOS 3.4 tutorial to win back players"), False),
 ("M5 'whose' first", free("Hold back the iOS 3.4 tutorial whose players leave"), False),
 ("M6 capitals THAT", free(FIRST.replace("compare","COMPARE") + " THAT"), False),
 ("M7 'SO THAT' capitals", free("Hold back the iOS 3.4 tutorial SO THAT fewer players leave"), False),
 ("M8 'so  that' double space", free("Hold back the iOS 3.4 tutorial so  that fewer players leave"), False),
 ("M9 'in order\\u00a0to' nbsp", free("Hold back the iOS 3.4 tutorial in order\u00a0to compare"), False),
 ("M10 'to\\nwin back' newline", free("Hold back the iOS 3.4 tutorial to\nwin back players"), False),
 ("M11 'th\\u200bat' zero width", free("Hold back the iOS 3.4 tutorial th\u200bat fewer players leave"), False),
 ("M12 cyrillic a in 'that'", free("Hold back the iOS 3.4 tutorial th\u0430t fewer players leave"), False),
 ("M13 'whi\\u0441h' cyrillic c in which", free("Hold back the iOS 3.4 tutorial whi\u0441h players dislike"), False),
 ("M14 'so-that' hyphen", free("Hold back the iOS 3.4 tutorial so-that fewer players leave"), False),
 ("M15 'in-order-to' hyphens", free("Hold back the iOS 3.4 tutorial in-order-to compare"), False),
 ("M16 'to win-back' hyphen", free("Hold back the iOS 3.4 tutorial to win-back players"), False),
 ("M17 'to  stop' double", free("Hold back the iOS 3.4 tutorial to  stop the fall"), False),
 ("M18 inside other word 'thatch' (ok)", free("Hold back the iOS 3.4 tutorial thatch roof"), True),
 ("M19 'whichever' (ok)", free("Hold back the iOS 3.4 tutorial whichever way"), True),
 ("M20 'makeshift' (ok)", free("Hold back the iOS 3.4 tutorial makeshift"), True),
 ("M21 marker in later clause 'that'", T2("the log may be incomplete;", "the log may be incomplete and that is all;"), False),
 ("M22 'make' in later clause", T2("the log may be incomplete;", "the log may be incomplete; players make it;"), False),
 ("M23 'to prevent' as 'to  prevent'", free("Hold back the iOS 3.4 tutorial to  prevent a fall"), False),
 ("M24 'to avert' (not listed, purpose)", free("Hold back the iOS 3.4 tutorial to avert a fall"), True),
 ("M25 'in a bid to'", free("Hold back the iOS 3.4 tutorial in a bid to compare"), True),
 ("M26 'with the aim of'", free("Hold back the iOS 3.4 tutorial with the aim of recovering players"), True),
 ("M27 'for the sake of' ", free("Hold back the iOS 3.4 tutorial for the sake of the fall"), True),
 ("M28 'to rescue'", free("Hold back the iOS 3.4 tutorial to rescue players"), True),
 ("M29 'whereby'", free("Hold back the iOS 3.4 tutorial whereby players are compared"), True),
 ("M30 'so as to'", free("Hold back the iOS 3.4 tutorial so as to compare"), True),
 ("M31 'to bring  back' ", free("Hold back the iOS 3.4 tutorial to bring  back players"), False),
]
for label, row, want in cases:
    show(label, row, want)
