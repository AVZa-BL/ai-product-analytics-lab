from vlib import *
IOS="platform=iOS"
OWN=lambda s,d="platform": sp(d,s,"own_change_pct")
ctx=[("iOS fell 12.07%.",[OWN(IOS)],dict(section="where",segment=IOS))]
print("== conclusions (describes) citing only a body-cited entry")
for t in ["Players are leaving the iOS game for a competitor app.",
          "iOS fell while the number of installs fell too.",
          "Retention dropped on iOS, so players are leaving.",
          "The fall happened on mobile.",
          "iOS is where the fall is."]:
    show("concl", t, [OWN(IOS)], section="conclusions", kind="describes", segment=IOS, context=ctx)
print("== same sentences in where (describes) -- has D2 'a figure' rule")
for t in ["The fall happened on mobile.", "iOS is where the fall is."]:
    show("where", t, [OWN(IOS)], section="where", kind="describes", segment=IOS)
print("== what_moved")
show("what_moved","The fall happened on mobile.",[mv("change_pct")],section="what_moved")
print("== recommendations describes")
show("recs","The fall happened on mobile.",[OWN(IOS)],section="recommendations",kind="describes",segment=IOS,context=ctx)
