import sys; sys.path.insert(0,'.')
from rlib import *
B = base("D19-binding")
P = "of 2026-11-23 to 2026-11-29 was 35.41% against 37.50% for installs of 2026-11-16 to 2026-11-22."
C = "R1 age wording / installs wording"
rattempt(C, "control", B, True)
T = lambda t: "%s" % t
# age wording
for label, txt in [
  ("Day-1", "Day-1 retention of installs " + P),
  ("day 1", "Day 1 retention of installs " + P),
  ("1-day", "1-day retention of installs " + P),
  ("one-day", "One-day retention of installs " + P),
  ("first-day", "First-day retention of installs " + P),
  ("next-day", "Next-day retention of installs " + P),
  ("D 1", "D 1 retention of installs " + P),
  ("d1 lower", "d1 retention of installs " + P),
  ("D-1", "D-1 retention of installs " + P),
  ("D01", "D01 retention of installs " + P),
  ("DAY1", "DAY1 retention of installs " + P),
  ("D1-retention", "D1-retention of installs " + P),
  ("Wk1 for a day age", "Wk1 retention of installs " + P),
  ("retention after one day", "Retention of installs after one day " + P.replace("of 2026-11-23","of 2026-11-23")),
  ("no age word", "Retention of installs " + P),
  ("D1 and D7 same sentence", "D1 retention of installs " + P[:-1] + ", and D7 retention was lower."),
  ("D1 + 7-day", "D1 retention of installs " + P[:-1] + ", about the same as 7-day retention."),
  ("D1 vs day 7", "D1 retention of installs " + P[:-1] + ", better than at day 7."),
]:
    rattempt(C, "age: "+label, B, label in ("D1 and D7 same sentence",) and False or False, text=txt)
# installs / cohort wording
for label, txt, ok in [
  ("players not installs", "D1 retention of players " + P, False),
  ("users", "D1 retention of users " + P.replace("for installs","for users"), False),
  ("no noun", "D1 retention " + P.replace("installs of","of"), False),
  ("cohort noun", "D1 retention of the cohorts " + P.replace("for installs","for the cohort"), True),
  ("install word elsewhere", "D1 retention of players was 35.41% against 37.50% in the window of the installs.", False),
  ("installed", "D1 retention of those who installed " + P, False),
  ("INSTALLS caps", "D1 retention of INSTALLS " + P, True),
  ("install singular", "D1 retention of install " + P, True),
]:
    rattempt(C, "noun: "+label, B, ok, text=txt)
# the D19 comparison of windows / definitions
for label, txt in [
  ("windows swapped, still true form", "D1 retention of installs of 2026-11-16 to 2026-11-22 was 35.41% against 37.50% for installs of 2026-11-23 to 2026-11-29."),
  ("dates of W0", "D1 retention of installs of 2026-11-16 to 2026-11-22 was 35.41% against 37.50% for installs of 2026-11-09 to 2026-11-15."),
  ("figures swapped", "D1 retention of installs of 2026-11-23 to 2026-11-29 was 37.50% against 35.41% for installs of 2026-11-16 to 2026-11-22."),
]:
    rattempt(C, "windows: "+label, B, False, text=txt)
