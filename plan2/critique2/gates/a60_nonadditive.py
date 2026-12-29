import sys; sys.path.insert(0,'.')
from lib import *
from tests import test_gate_states_retention as tg
from analyst_iv_diagnose import draft
C = "F non-additive headline / day pair"
def mkfx(p):
    closed = draft.closed_sets(p.ledger, p.header, p.gates, has_brief=True)
    return h.Fixture(ledger=p.ledger, closed=closed, header=p.header, gates=p.gates, windows=p.windows, events=p.computed.events)
fx = mkfx(tg.prepared("H"))
print("H gates:", [(g.ev, g.state) for g in fx.gates.events], "actions", fx.gates.actions)
fam = {}
for e in fx.ledger: fam.setdefault(e.location.split("|")[0], 0); fam[e.location.split("|")[0]] += 1
print("families", fam)
metric = fx.header.metric; print("metric", metric)
evs = [e for e in fx.ledger if e.location.startswith("event|ev5")]
print([e.location for e in evs])
cites = [e.location for e in fx.ledger if e.location in (ev("ev5","description"), CAVEAT)] + [ 'gate|ev="ev5"|stat="state"' ]
print(cites)
def mk(text, kind, action, **typed):
    row = S(text, cites, kind=kind, metric=metric, windows="W1", event="ev5", action=action, **typed)
    return row
EVC = [ev("ev5","description"), CAVEAT]
rows = {
 "product_action free text on H": mk("Hold back the iOS 3.4 tutorial from 10% of new iOS players for 2 weeks and compare retention with the exposed group.", "acts", "product_action", cause_kind="release_content"),
 "run_check holdout on H": mk("Run a holdout of iOS 3.4 for 10% of new iOS players for 2 weeks and read the move within 14 days.", "hypothesis", "run_check", cause_kind="release_content", predicts="segment_holds_movement", check="holdout"),
 "investigate release on H (allowed: no onset needed)": mk("Read the release notes for all: the iOS 3.4 tutorial changed on 2026-11-19.", "hypothesis", "investigate", cause_kind="release_content", predicts="segment_holds_movement", check="read_source release_notes"),
 "investigate with product text on H": mk("Roll back iOS 3.4 and read the release notes for all.", "hypothesis", "investigate", cause_kind="release_content", predicts="segment_holds_movement", check="read_source release_notes"),
}
for label, row in rows.items():
    attempt(C, label, fx, [row], label.startswith("investigate release"))

print("---- with the figure cites")
cites2 = EVC + ['gate|ev="ev5"|stat="state"', 'gate|ev="ev5"|stat="unread"', par("L"), par("share_percent","list"), par("duration_weeks","list")]
for label, text, kind, action, typed in [
 ("run_check holdout on H, figures cited", "Run a holdout of iOS 3.4 for 20% of new iOS players for 4 weeks.", "hypothesis", "run_check", dict(cause_kind="release_content", predicts="segment_holds_movement", check="holdout")),
 ("product_action free on H, figures cited", "Hold back the iOS 3.4 tutorial from 20% of new iOS players for 4 weeks and compare retention with the exposed group.", "acts", "product_action", dict(cause_kind="release_content")),
]:
    try:
        row = S(text, cites2, kind=kind, metric=metric, windows="W1", event="ev5", action=action, **typed)
        attempt(C, label, fx, [row], False)
    except Exception as e:
        print("harness", label, type(e).__name__, str(e)[:200])
