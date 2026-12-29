"""VERB2-01: forms of listed causal lemmas that are not written out (and hedge words inside a listed phrase) pass all six checks."""
from repro_common import *
NP = "fewer new players"
listed = ["caused", "drove", "explain", "due to", "attributable to", "the effect of", "the impact of", "contributed to", "responsible for", "linked to", "tied to", "involved in", "owing to", "culprit"]
gaps = ["the culprits are", "the effects of", "the impacts of", "it owes to", "it owed to", "it was linked with", "it is tied with", "it ties to", "it links to", "it involves", "it is involved with",
        "the main driver is", "the drivers of the fall are", "the causal link runs from", "the causation is", "the effects owed to",
        "it was due in part to", "it was due partly to", "it was due, in part, to", "it was due mainly to", "it was thanks in part to", "it contributed in part to",
        "it is attributable in part to", "it stems in part from", "it is responsible in part for", "it gave rise in part to", "it is down to", "it is on account of"]
rows = []
for f in listed:
    rows.append((f"listed: {f}", ctx_where(f"iOS fell 12.07%; {NP} {f} it." if f not in ("due to","owing to","attributable to","linked to","tied to","involved in") else f"iOS fell 12.07%; it was {f} {NP}.")))
for g in gaps:
    rows.append((f"gap: {g}", ctx_where(f"iOS fell 12.07%; {g} {NP}.")))
report([l for l, _ in rows if l.startswith("gap")], rows)
