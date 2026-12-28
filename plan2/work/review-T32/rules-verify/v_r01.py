from vlib import *
R = rows("reasons")
FREE = next(r for r in R if r["id"]=="D16-free" and r["ok"])
T = FREE["text"]
FIRST = T.split(";")[0]
REST = T[len(FIRST):]
def f(first): return dict(FREE, text=first + REST)
base = "Pause the iOS 3.4 tutorial for new iOS players"
print("-- control")
show("base", f(base), True)
show("A1 plain 'to win back'", f(base+" to win back players"), False)
show("A2 plain 'in order to'", f(base+" in order to compare"), False)
show("A3 plain 'that'", f(base+" that players dislike"), False)
show("A4 plain 'whose'", f(base+" whose players leave"), False)
print("-- variants")
V = {
 "in order<NBSP>to": base+" in order\u00a0to compare",
 "to<newline>win back": base+" to\nwin back players",
 "th<ZWSP>at": base+" th\u200bat players dislike",
 "Cyrillic a in that": base+" th\u0430t players dislike",
 "Cyrillic c in which": base+" whi\u0441h players dislike",
 "in-order-to": base+" in-order-to compare",
 "to win-back": base+" to win-back players",
 "to  stop (2 spaces)": base+" to  stop the fall",
 "to  prevent": base+" to  prevent a fall",
 "to bring  back": base+" to bring  back players",
 "to<tab>restore": base+" to\trestore players",
 "to<thin space>restore": base+" to\u2009restore players",
 "to<U+00AD soft hyphen>stop": base+" to\u00adstop the fall",
 "so-that": base+" so-that fewer leave",
 "so  that": base+" so  that fewer leave",
 "Cyrillic o in 'to stop' (t-o)": base+" t\u043e stop the fall",
 "fullwidth 'that'": base+" \uff54\uff48\uff41\uff54 players dislike",
}
for k, v in V.items():
    show(k, f(v), False)
print("-- not markers")
for k, v in {"thatch": base+" thatch", "whichever": base+" whichever way", "makeshift": base+" makeshift"}.items():
    show(k, f(v), True)
