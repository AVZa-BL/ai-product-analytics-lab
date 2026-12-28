from vlib import *
from tests import recipes
def register(name, base="case", puts=()):
    recipes.LEDGER[name] = recipes.LedgerRecipe(base=base, put=tuple(puts), remove=())
    return name
def P(location, text): return recipes.Put(location=location, text=text, value=None, unit=None)
P2="paragraph 2"
kw=dict(section="premise", segment="all", event=None)
print("== R1-05: agree/disagree synonyms; fixture where the entry says 'no'")
fxn = register("v_noagree", puts=[P(pr("size_agrees"),"no: the brief's 12% and the computed -7.99% differ at the brief's rounding"),
                                   P(pr("size_brief"),"12%")])
cites=[pr("size_agrees"), mv("change_pct")]
for t in ["The brief's 12% differs from the computed -7.99%.",          # listed disagree word with 'no': passes
          "The brief's 12% agrees with the computed -7.99%.",          # listed agree word with 'no': D18
          "The brief is accurate: its 12% is the computed -7.99%.",     # synonym of agree
          "The computed -7.99% supports the brief's 12%.",
          "The computed -7.99% reflects the brief's 12%.",
          "The brief's 12% equals the computed -7.99%."]:
    show("D18-no", t, cites, fixture=fxn, **kw)
print("== fixture case: size_agrees yes")
for t in ["The brief is mistaken: its 8% is not the computed -7.99%.", "The brief's 8% is wrong; the computed change is -7.99%.","The computed -7.99% corroborates the brief's 8%."]:
    show("D18-yes", t, cites, **kw)
