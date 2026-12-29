from lib import *
P2='paragraph 2'
def prem(label, text, cites, **kw):
    kw.setdefault('section','premise'); kw.setdefault('metric',NONE); kw.setdefault('segment',NONE); kw.setdefault('windows',NONE)
    return attempt('D2 trust spoofing (parsed figure as computed)', label, text, cites, **kw)
for t in ['The computed change is 8%.','The computed fall is 8%.','The computed change is 8% week over week.','The data show 8%.','Computed change: 8%.','The computed change of 8% agrees with the brief.',
          'The report computes a change of 8%.','The measured change is 8%.','Daily active players changed by 8% (computed).','Week over week the metric moved 8%, as computed.']:
    prem(t, t, [P2])
