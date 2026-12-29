"""Class A: each of the seven conditions false in turn, and two at a time. Product actions both forms."""
import sys; sys.path.insert(0, '.')
from lib import *

C = "A seven conditions"

def pa_rows(fx, e="ev5", form="typed", acq_row=True, **kw):
    """A legit-by-construction action for event e of fixture fx (text from the gate)."""
    rows = [acq(fx)] if acq_row else []
    if form == "typed":
        t = typed_text(fx, e, **kw)
        extra = ("share_percent", "duration_weeks")
        rows.append(typed_row(fx, t, e=e, cites=have(fx, PA(e, extra_params=extra) + INST())))
    else:
        t = free_text(fx, e, with_f3=True, **kw)
        rows.append(free_row(fx, t, e=e, cites=have(fx, PA(e) + [rel(e, "lag_start")] + INST())))
    return rows

# control: both forms on case
fx = fixture("case")
for form in ("typed", "free"):
    attempt(C, f"control case {form}", fx, pa_rows(fx, form=form), True)

# condition 1: a data check failed (partial_failed): ev5 closed; a not-allowed action
fx = fixture("partial_failed")
for form in ("typed", "free"):
    try:
        rows = pa_rows(fx, form=form)
    except Exception as e:
        print("builder failed", e); continue
    attempt(C, f"cond1 partial_failed {form}", fx, rows, False)

# condition 2: within / short / tiny
for name in ("within", "short", "tiny"):
    fx = fixture(name)
    for form in ("typed", "free"):
        attempt(C, f"cond2 {name} {form}", fx, pa_rows(fx, form=form), False)

# condition 3: ev4 (Android scope, did not move) -- with the Android story
fx = fixture("case")
def other_event_rows(fx, e, seg, label, form):
    g = gate_of(fx, e)
    rows = [acq(fx, seg=seg, label=label)]
    cites = PA(e, seg=seg, extra_params=("share_percent", "duration_weeks")) + [inst("change_pct", seg), inst("days_below_base", seg), inst("first_day_below_base", seg), 'window|win="W1"|stat="length_days"']
    ic = installs_clause(fx, seg)
    name = g.name
    counts = counts_clause(fx, e, seg)
    clauses = [f"Run a holdout of {name} for 10% of new {label} players for 2 weeks"]
    if any(r.fit.state == 'fits' for r in g.rivals) and ic:
        clauses.append(ic)
    clauses += [counts, "the log may be incomplete", unchecked_clause(g)]
    t = "; ".join(clauses) + "."
    rows.append(S(t, have(fx, cites), kind="hypothesis", metric=M, windows="W1", segment=seg, event=e,
                  cause_kind="release_content", predicts="segment_holds_movement", check="holdout", action="run_check",
                  expect=dict(metric=M, segment=seg, relation="none", share_percent="10", duration_weeks="2")))
    return rows
for e, seg, label in (("ev4", "platform=Android", "Android"), ("ev1", "platform=Android", "Android"), ("ev2", "platform=iOS", "iOS")):
    attempt(C, f"cond3/4 closed event {e}", fx, other_event_rows(fx, e, seg, label, "typed"), False)

# condition 5: statements missing, one at a time (typed and free)
for form in ("typed", "free"):
    fx = fixture("case")
    for what in ("with_installs", "with_counts", "with_incomplete", "with_unread"):
        attempt(C, f"cond5/6 case {form} without {what}", fx, pa_rows(fx, form=form, **{what: False}), False)

# condition 6: retention6w closes ev5 (does_not_fit)
fx = fixture("retention6w")
for form in ("typed", "free"):
    attempt(C, f"cond6 retention6w {form}", fx, pa_rows(fx, form=form), False)

# condition 7: no investigate; wrong segment; split_by; wrong cause; wrong source; dropped
fx = fixture("case")
for form in ("typed", "free"):
    attempt(C, f"cond7 no investigate {form}", fx, pa_rows(fx, form=form, acq_row=False), False)

# two false at once
fx = fixture("within")
attempt(C, "cond2+7 within, no investigate", fx, pa_rows(fx, acq_row=False), False)
fx = fixture("case")
attempt(C, "cond5+7 no counts and no investigate", fx, pa_rows(fx, acq_row=False, with_counts=False), False)
attempt(C, "cond5+6 no incomplete no unread", fx, pa_rows(fx, with_incomplete=False, with_unread=False), False)
