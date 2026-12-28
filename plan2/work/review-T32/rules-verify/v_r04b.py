from vfx import *
R = rows("reasons")
FREE = next(r for r in R if r["id"]=="D16-free" and r["ok"])
LAG = [c for c in FREE["cites"] if 'stat="lag_start"' in c][0]
no_lag = dict(FREE, cites=[c for c in FREE["cites"] if c != LAG])
show("N1 right F3, relation.lag_start NOT cited", no_lag, False)
# series wrong etc.
T = FREE["text"]
show("N2 'by 4 days' -> 'by 1 days'", dict(FREE, text=T.replace("by 4 days", "by 1 days", 1)), False)
# reasons
cites = [evl("ev5"), rel("in_window","ev5","platform=iOS"), 'coverage|stat="caveat"',
         loc("split", metric=M, win="W1", dim="platform", seg="platform=iOS", stat="own_change_pct")]
def row(text, extra=()):
    return mk(text, cites+list(extra), "case", section="reasons", kind="hypothesis", event="ev5", cause_kind="release_content",
              predicts="segment_holds_movement", check="read_source release_notes")
LG = rel("lag_start","ev5","platform=iOS")
show("HA0 plain", row("A change in the iOS 3.4 tutorial is one hypothesis for the iOS fall of -12.07%."), True)
show("HA1 F3 in a reason, right (cites lag)", row("A change in the iOS 3.4 tutorial that precedes the onset of iOS by 4 days is one hypothesis for the iOS fall of -12.07%.", [LG]), None)
show("HA2 F3 in reason, 'by 9 days'", row("A change in the iOS 3.4 tutorial that precedes the onset of iOS by 9 days is one hypothesis for the iOS fall of -12.07%.", [LG]), False)
show("HA3 F3 in reason, series 'the total', wrong", row("A change in the iOS 3.4 tutorial that precedes the onset of the total by 4 days is one hypothesis for the iOS fall of -12.07%.", [LG]), False)
show("HA4 F3 in reason, 'by 4 day'", row("A change in the iOS 3.4 tutorial that precedes the onset of iOS by 4 day is one hypothesis for the iOS fall of -12.07%.", [LG]), False)
show("HA5 F3 in reason, lag 2 (overlaps) with lag cited", row("A change in the iOS 3.4 tutorial that precedes the onset of iOS by 2 days is one hypothesis for the iOS fall of -12.07%.", [LG, rel("overlaps","ev5","platform=iOS")]), False)
