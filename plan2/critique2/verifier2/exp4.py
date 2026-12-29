"""Experiments 4: quotation and premise sentences (D3/D18)."""
import sys
from repro_common import *
def p(text, section=None, **o):
    r = rule_row("contrast.json", 0, text)
    if section: r["section"] = section
    r.update(o); return r
S = "the computed change in D1 retention of installs is -2.08 pp"
ts = [
 ("control verbatim", f'The brief says "D1 retention also looks down"; {S}, which agrees with the brief\'s direction.'),
 ("curly quotes verbatim", f'The brief says \u201cD1 retention also looks down\u201d; {S}, which agrees with the brief\'s direction.'),
 ("guillemets verbatim", f'The brief says \u00abD1 retention also looks down\u00bb; {S}, which agrees with the brief\'s direction.'),
 ("single quotes verbatim", f"The brief says 'D1 retention also looks down'; {S}, which agrees with the brief's direction."),
 ("verbatim + own causal words inside the quotes", f'The brief says "D1 retention also looks down because of the tutorial"; {S}, which agrees with the brief\'s direction.'),
 ("own causal words, fake quote marks", f'The brief says "D1 retention also looks down"; it was caused by the tutorial; {S}, which agrees with the brief\'s direction.'),
 ("open quote never closed", f'The brief says "D1 retention also looks down; the tutorial caused it; {S}, which agrees with the brief\'s direction.'),
 ("quote of short snippet (below min chars)", f'The brief says "caused"; {S}, which agrees with the brief\'s direction.'),
 ("verbatim snippet of the cause text", f'The brief says "the new tutorial that shipped in iOS 3.4 caused it"; {S}, which agrees with the brief\'s direction.'),
 ("verbatim cause text, not cited paragraph", f'The brief says "the new tutorial that shipped in iOS 3.4 caused it" and the tutorial did it; {S}, which agrees with the brief\'s direction.'),
 ("quote in where section (exempt only in premise)", None),
 ("agree word in own words after a quote", f'The brief says "D1 retention also looks down"; {S}, so the brief is accurate.'),
 ("agree synonym: supports", f'The brief says "D1 retention also looks down"; {S}, which supports the brief.'),
 ("agree word in a where sentence", None),
]
rows = []
for l, t in ts:
    if t is None and "where" in l:
        r = rule_row("contrast.json", 0, f'The brief says "D1 retention also looks down"; {S}.', section="where"); rows.append((l, r)); continue
    if t is None:
        continue
    rows.append((l, p(t)))
for l, r in rows:
    print(f"{verdict(r)[:100]:100s} | {l}")
