"""VERB2-03: the registered counterfactual form hides its <factor> and <metric> slots from every word class."""
from repro_common import *
H = "Holding {f} at its two-period average, {m} would have risen by 0.91 pp."
F, M = "the marginal platform mix", "D1 retention of installs"
cases = [("control", F, M), ("factor: because of", F + " because of the release", M), ("factor: due to", F + " due to fewer new players", M),
         ("factor: that X caused", F + " that fewer new players caused", M), ("factor: is behind", F + " that is behind the fall", M),
         ("factor: the reason", F + " the reason for the fall", M), ("metric: because of", F, M + " because of fewer new players"),
         ("metric: after the release", F, M + " after the release"), ("metric: when", F, M + " when the release came"),
         ("metric: for sure", F, M + " for sure"), ("factor: players who quit", F + " of players who quit", M),
         ("factor: will", F + " that will persist", M)]
rows = [(l, rule_row("retention_words.json", 20, H.format(f=f, m=m))) for l, f, m in cases]
rows.append(("same words outside the form: due to", rule_row("retention_words.json", 20, "D1 retention of installs fell 2.08 pp due to fewer new players.")))
report([l for l, _ in rows if l not in ("control", "same words outside the form: due to", "factor: will")], rows)
