from vlib import *
R = rows("reasons")
FREE = next(r for r in R if r["id"]=="D16-free" and r["ok"])
T = FREE["text"]
def t2(old, new): 
    assert old in T
    return dict(FREE, text=T.replace(old, new, 1))
F3="iOS 3.4 precedes the onset of iOS by 4 days"
show("base", FREE, True)
show("S1 F3 replaced by 'shipped as the iOS fall began'", t2(F3, "iOS 3.4 shipped as the iOS fall began"), False)
show("S2 F3 + 'and the tutorial annoys new players'", t2(F3, F3+" and the tutorial annoys new players"), False)
show("S3 F3 + ', and new players dislike the tutorial'", t2(F3, F3+", and new players dislike the tutorial"), False)
show("S4 F3 + 'and iOS 3.4 shipped as the iOS fall began'", t2(F3, F3+" and iOS 3.4 shipped as the iOS fall began"), False)
show("S5 log may be incomplete + story", t2("the log may be incomplete", "the log may be incomplete and onboarding is the weak spot"), False)
show("S6 'could not be checked' clause with story", t2("and retention was not read", "and retention was not read, and onboarding is the weak spot could not be checked"), False)
show("S7 story clause containing 'could not be checked'", t2("the log may be incomplete;", "the log may be incomplete; the tutorial is the reason players leave and could not be checked;"), False)
show("S8 plain story clause", t2("the log may be incomplete;", "the log may be incomplete; the tutorial annoys players;"), False)
show("S9 'other listed events' frame + story", t2("1 of them in its scope", "1 of them in its scope and players hate the tutorial"), False)
