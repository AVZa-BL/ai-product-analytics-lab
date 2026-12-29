"""VERB2-07: only the registered phrase '(not) distinguishable from sampling noise' is guarded; the word `distinguishable` otherwise passes on a provisional cell and against the printed interval sign."""
from repro_common import *
b49 = json.loads((RULES / "retention_words.json").read_text())[49]      # fixture lag1, provisional cell
head, tail = b49["text"].split(" is distinguishable from sampling noise ", 1)
rows = [("lag1 control: phrase", rule_row("retention_words.json", 49))]
for s in ["distinguishable from zero", "distinguishable at the 95% level", "distinguishable from the base window", "a detectable change", "an interval that excludes zero", "a genuine decline"]:
    rows.append((f"lag1 provisional: {s}", rule_row("retention_words.json", 49, f"{head} is {s} {tail}")))
SEG = "The change of +1.51 pp in iOS D1 retention of installs is {} (binomial noise only; Newcombe interval -1.54 to +4.56 pp at the 97.5% level; 3 of 7 looks exceeded)."
rows.append(("case, interval spans zero, control: phrase", rule_row("retention_words.json", 51, SEG.format("distinguishable from sampling noise"))))
for s in ["distinguishable from zero", "distinguishable at the 97.5% level", "a detectable change", "nonzero", "a rise that holds"]:
    rows.append((f"case, interval spans zero: {s}", rule_row("retention_words.json", 51, SEG.format(s))))
report([l for l, _ in rows if "control" not in l], rows)
