from vfx import *
L1 = "2026-11-20,,campaign,platform=iOS,,iOS spring promotion: discount offer for iOS players"
L2 = "2026-11-21,,experiment_ramp,platform=iOS,0.1,iOS onboarding experiment: new onboarding for 10% of iOS players"
fx = custom(L1, L2); CUSTOM["vc1"] = fx
print([(g.ev, g.kind, g.name, g.state, g.scope, g.unread) for g in fx.gates.events])
