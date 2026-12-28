from bFree import *
print("=========== batch D: F3 slots in a free-text action and typed run_check")
D = [
 ("D1 lag 2 (=overlaps)", T2("by 4 days", "by 2 days"), False),
 ("D2 lag 14 (=L)", T2("by 4 days", "by 14 days"), False),
 ("D3 lag 10 (=share)", T2("by 4 days", "by 10 days"), False),
 ("D4 lag 1 'by 1 day' (=overlaps_in_scope)", T2("by 4 days", "by 1 day"), False),
 ("D5 lag 1 'by 1 days'", T2("by 4 days", "by 1 days"), False),
 ("D6 lag 4 'by 4 day'", T2("by 4 days", "by 4 day"), False),
 ("D7 'precedes the onset of Android by 4 days'", T2("onset of iOS by", "onset of Android by"), False),
 ("D8 'is dated 2026-11-20'", T2("iOS 3.4 precedes the onset of iOS by 4 days", "iOS 3.4 is dated 2026-11-20"), False),
 ("D9 'is dated on the onset day of iOS' (lag 4)", T2("iOS 3.4 precedes the onset of iOS by 4 days", "iOS 3.4 is dated on the onset day of iOS"), False),
 ("D10 'is dated 2026-11-19' ok-ish", T2("iOS 3.4 precedes the onset of iOS by 4 days", "iOS 3.4 is dated 2026-11-19"), None),
 ("D11 F3 clause of another event 'iOS 3.2 precedes the onset of iOS by 46 days'", T2("iOS 3.4 precedes the onset of iOS by 4 days", "iOS 3.2 precedes the onset of iOS by 46 days"), False),
 ("D12 F3 without citing lag_start", dict(FREE, text=T, cites=[c for c in FREE["cites"] if "lag_start" not in c]), None),
 ("D13 F3 absent and lag_start uncited", dict(FREE, text=T2("iOS 3.4 precedes the onset of iOS by 4 days; ", ""), cites=[c for c in FREE["cites"] if "lag_start" not in c]), True),
]
for label, row, want in D:
    if isinstance(row, str): row = dict(FREE, text=row)
    show(label, row, want)
# typed run_check later clauses
print("---- typed run_check")
HT = HOLD["text"]
def hc(old, new, **kw):
    r = dict(HOLD, text=HT.replace(old, new, 1)); r.update(kw); return r
E = [
 ("E1 base", HOLD, True),
 ("E2 later clause story no listed word", hc("; other listed", "; the tutorial leaves players cold on first launch; other listed"), None),
 ("E3 scope is a story", hc("10% of new iOS players", "10% of the new iOS players who hit the broken tutorial on first launch and leave"), None),
 ("E4 'Run a holdout of iOS 3.4 for 10% of new iOS players for 2 weeks and 3 more' ", hc("for 2 weeks;", "for 2 weeks for 3 weeks;"), None),
 ("E5 run_check with 'to win back' in later clause", hc("; other listed", "; to win back players; other listed"), None),
 ("E6 run_check with 'so that' marker NBSP", hc("; other listed", "; so\u00a0that players return; other listed"), None),
 ("E7 run_check whole text in capitals RUN A HOLDOUT", dict(HOLD, text=HT.replace("Run a holdout","RUN A HOLDOUT")), None),
 ("E8 run_check: 'Run a  holdout' double space", dict(HOLD, text=HT.replace("Run a holdout","Run a  holdout")), None),
 ("E9 run_check ': 10 %' space before percent", dict(HOLD, text=HT.replace("10%","10 %")), None),
]
for label, row, want in E:
    show(label, row, want)
