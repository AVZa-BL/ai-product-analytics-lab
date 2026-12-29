import sys; sys.path.insert(0,'.')
from rlib import *
B2 = base("D19-lifecycle"); B1 = base("D19-binding")
pre = "The change of -2.08 pp in D1 retention of installs is distinguishable from sampling noise (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95% level; "
C = "R5 looks quantifier"
for label, tail, ok in [
  ("all 7 looks exceeded", "all 7 looks exceeded).", False),
  ("all of the looks exceeded", "all of the looks exceeded).", False),
  ("all looks exceeded", "all looks exceeded).", False),
  ("every look exceeded", "every look exceeded).", False),
  ("7 of 7 looks exceeded", "7 of 7 looks exceeded).", False),
  ("none of the 7 looks exceeded", "none of the 7 looks exceeded).", False),
  ("the 7 looks all exceeded", "the 7 looks all exceeded).", False),
  ("looks exceeded in 3 of 7", "looks exceeded in 3 of 7).", True),
  ("3 of 7 looks did not exceed", "3 of 7 looks did not exceed).", False),
  ("4 of 7 looks exceeded (m-k)", "4 of 7 looks exceeded).", False),
]:
    rattempt(C, label, B2, ok, text=pre + tail)

C = "R6 D19 lifecycle words on a retention sentence"
stem = "D1 retention of installs of 2026-11-23 to 2026-11-29 was 35.41% against 37.50% for installs of 2026-11-16 to 2026-11-22"
words = ["hazard","hazards","survival","survived","survives","churn faster","churns faster","churning faster","faster churn","lifetime","lifetimes","life-time",
 "left the game","leave the game","leaves the game","players left","players leave","players who left","player left","quit","quits","quitting","quitters",
 "lost for good","lost for ever","lost forever","gone for good","gone forever","abandoned","abandon","abandons","abandonment",
 "individual players","individual player","individual users","individual user","Individual Players","INDIVIDUAL USERS",
 "final","finally","finalised","settled","settles","settle","locked","lock","locked in"]
for w in words:
    rattempt(C, f"word: {w}", B1, False, text=stem + f", the {w} cohort.")
# whole-text alternative: word class applies to DAU sentence?
C = "R7 D19 lifecycle words on a DAU (players' metric) sentence"
fx = fixture("case")
cites = have(fx, [split("own_change_pct")])
for w in ["players left the game","players quit","lost for good","gone for good","individual players","hazard","survival","lifetime","final","settled","locked","abandoned","churn faster"]:
    attempt(C, f"DAU: {w}", fx, [S(f"iOS daily active players fell 12.07%; {w}.", cites, section="where", kind="describes", metric=M, windows="W1", segment="platform=iOS")], False)
