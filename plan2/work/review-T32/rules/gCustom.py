from customfx import *
L1 = "2026-11-20,,campaign,platform=iOS,,iOS spring promotion: discount offer for iOS players"
L2 = "2026-11-21,,experiment_ramp,platform=iOS,0.1,iOS onboarding experiment: new onboarding for 10% of iOS players"
fx = custom(L1, L2)
for e in fx.gates.events:
    print(e.ev, e.kind, e.name, e.scope, "|", e.state, "|", e.open, [(getattr(r,'name',None) or r.cause_kind, r.fit.state) for r in e.rivals])
print(fx.closed.events)
