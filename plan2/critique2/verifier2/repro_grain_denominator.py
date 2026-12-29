"""VERB2-10: words for the cohort grain, the period and the population of a retention figure are not read."""
from repro_common import *
B = "D1 retention of installs of {a} was 35.41% against 37.50% for installs of {b}."
cases = [("control", "2026-11-23 to 2026-11-29", "2026-11-16 to 2026-11-22"), ("current period as one day", "2026-11-23", "2026-11-16 to 2026-11-22"),
         ("monthly vs weekly cohorts", "monthly cohorts", "weekly cohorts"), ("November vs October", "November", "October"), ("Q4 vs Q3", "Q4", "Q3"),
         ("weekly vs daily cohorts", "weekly cohorts of 2026-11-23 to 2026-11-29", "daily cohorts of 2026-11-16 to 2026-11-22"),
         ("onward/backward", "2026-11-23 onward", "2026-11-22 backward")]
rows = [(l, rule_row("retention_words.json", 17, B.format(a=a, b=b))) for l, a, b in cases]
for den in ["players", "users", "sessions", "accounts", "paying players", "everyone"]:
    rows.append((f"population: D1 retention of {den}", rule_row("retention_figures.json", 2, f"D1 retention of {den} fell 2.08 pp between the two windows.")))
report([l for l, _ in rows if l != "control"], rows)
