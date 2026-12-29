"""VERB2-11: legitimate sentences refused for a listed word in a harmless, definitional or negated use."""
from repro_common import *
W = ctx_where; M = ctx_what
ts = [(M, "Daily active players are counted once per player per day, and fell 7.99%."), (M, "A player counts as active when the export has a row for that day; daily active players fell 7.99%."),
      (M, "Daily active players fell 7.99% in the current window, which is complete."), (M, "Daily active players fell 7.99% against a stable base window."),
      (W, "iOS fell 12.07%; no cause is claimed."), (W, "iOS fell 12.07%; the cause is not read."), (W, "iOS fell 12.07%; the update is listed in the log."),
      (W, "iOS fell 12.07%; a sale is listed in the log."), (W, "iOS fell 12.07%; the log lists the Halloween campaign."), (W, "iOS fell 12.07%; Thanksgiving is in the log as a holiday."),
      (W, "iOS fell 12.07%; the platform split is complete."), (W, "iOS fell 12.07% while the normal weekday pattern held."), (W, "iOS fell 12.07%; every platform is listed in the table."),
      (W, "iOS fell 12.07%; it matches the export."), (W, "iOS fell 12.07%; more data would help."), (W, "iOS fell 12.07%; without the (total) row the sum cannot be checked."),
      (W, "iOS fell 12.07%; the only dimension is platform."), (W, "iOS fell 12.07%; the platform is a real platform in the export.")]
rows = [(t[:60], fn(t)) for fn, t in ts]
report([], rows)
n = sum(1 for _, r in rows if verdict(r) != "PASS")
print(f"{n} of {len(rows)} refused")
