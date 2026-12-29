"""VERB2-06: the complement of the declared segment passes as the segment (the name is present, its negation is not read)."""
from repro_common import *
ts = [("control", "iOS fell 12.07%."), ("non-iOS", "Non-iOS fell 12.07%."), ("but iOS", "Everything but iOS fell 12.07%."), ("except iOS", "Everything except iOS fell 12.07%."),
      ("platforms but iOS", "All platforms but iOS fell 12.07%."), ("other-than-iOS", "Other-than-iOS fell 12.07%."), ("excluding iOS", "The total excluding iOS fell 12.07%."),
      ("minus iOS", "The total minus iOS fell 12.07%."), ("Android named: refused", "iOS fell 12.07%; Android did not.")]
rows = [(l, ctx_where(t)) for l, t in ts]
report([l for l, _ in rows if l not in ("control", "Android named: refused")], rows)
