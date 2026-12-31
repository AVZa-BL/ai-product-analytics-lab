from analyst_iv_diagnose.premise import Premise, PremiseQuotes
q = PremiseQuotes(size="", direction="", segment="", cause="", other_metric="", paragraph_of={})
p = Premise(size_brief="a", size_agrees="b", direction_agrees="c", cause_text="d", cause_event="e",
            other_metric_text="f", other_metric_agrees="g", segment=None)
def t(label, f):
    try:
        f(); r = "ok"
    except Exception as e:
        r = type(e).__name__
    print(label, r)
def setit(o):
    def f(): o.segment = "x" if hasattr(o, "segment") else None
    return f
t("assign Premise", lambda: setattr(p, "segment", "x"))
t("assign Quotes", lambda: setattr(q, "size", "x"))
t("hash Premise", lambda: hash(p))
t("hash Quotes", lambda: hash(q))
t("positional Premise", lambda: Premise(*["x"] * 7, None))
t("positional Quotes", lambda: PremiseQuotes("", "", "", "", "", {}))
print("eq", p == Premise(size_brief="a", size_agrees="b", direction_agrees="c", cause_text="d", cause_event="e", other_metric_text="f", other_metric_agrees="g", segment=None), repr(p)[:40])
