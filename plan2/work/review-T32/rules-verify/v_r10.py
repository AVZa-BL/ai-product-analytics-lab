from vfx import *
cites = [evl("ev5"), rel("in_window","ev5","platform=iOS"), 'coverage|stat="caveat"',
         loc("split", metric=M, win="W1", dim="platform", seg="platform=iOS", stat="own_change_pct")]
def row(text):
    return mk(text, cites, "case", section="reasons", kind="hypothesis", event="ev5", cause_kind="release_content",
              predicts="segment_holds_movement", check="read_source release_notes")
T = "A change in the iOS 3.4 tutorial is one hypothesis for the iOS fall of -12.07%."
show("H1 exact", row(T), True)
show("H2 trailing space", row(T+" "), True)
show("H3 trailing newline", row(T+"\n"), True)
show("H4 leading space", row(" "+T), True)
# does parse_report strip?
rep = typed(row(T+" ")); print(repr(rep.sentences[-1].text))
