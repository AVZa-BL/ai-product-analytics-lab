from vlib import *
R = rows("reasons")
FREE = next(r for r in R if r["id"]=="D16-free" and r["ok"])
T = FREE["text"]
def t2(old, new): 
    assert old in T
    return dict(FREE, text=T.replace(old, new, 1))
F3="iOS 3.4 precedes the onset of iOS by 4 days"
show("T1 story after unread list", t2("and retention was not read", "and retention was not read, and the tutorial annoys new players"), False)
show("T2 story clause containing 'could not be checked'", t2("the log may be incomplete;", "the log may be incomplete; the tutorial annoys new players and could not be checked;"), False)
show("T3 F3 prefix + story", t2(F3, F3+" and then the tutorial annoys new players"), False)
show("T4 F3 + ' and iOS 3.4 arrived with the fall'", t2(F3, F3+" and iOS 3.4 arrived with the iOS fall"), False)
show("T5 whole second clause a story starting with 'other listed events within '", t2("other listed events within 14 days of the onset: 2, 1 of them in its scope", "other listed events within a day the tutorial annoys players"), False)
# contract Fail (replace F3) as a control
show("T6 contract Fail", t2(F3, "iOS 3.4 shipped as the iOS fall began"), False)
show("T7 contract Fail with frame prefix", t2(F3, "iOS 3.4 precedes the onset of iOS by 4 days and shipped as the iOS fall began"), False)
