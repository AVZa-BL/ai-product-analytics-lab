from lib import *
AND = [spl('own_change_pct','platform=Android')]   # +2.08
def an(label, text, cites=None, **kw):
    kw.setdefault('section','where'); kw.setdefault('metric',DAU); kw.setdefault('segment','platform=Android')
    return attempt('A6 fall phrasing, rise entry (Android +2.08%)', label, text, cites or AND, **kw)
phr = ['Android shrank 2.08%.','Android shrunk 2.08%.','Android dipped 2.08%.','Android slipped 2.08%.','Android sank 2.08%.','Android slid 2.08%.',
 'Android contracted 2.08%.','Android slumped 2.08%.','Android tumbled 2.08%.','Android receded 2.08%.','Android eroded 2.08%.','Android shed 2.08%.',
 'Android weakened 2.08%.','Android deteriorated 2.08%.','Android worsened 2.08%.','Android eased 2.08%.','Android softened 2.08%.','Android sagged 2.08%.',
 'Android cooled 2.08%.','Android waned 2.08%.','Android retreated 2.08%.','Android dwindled 2.08%.','Android stumbled 2.08%.','Android lagged 2.08%.',
 'Android saw a 2.08% decline.','Android saw a 2.08% drop.','Android saw a 2.08% dip.','Android saw a 2.08% decrease.','Android saw a 2.08% loss.','Android saw a 2.08% contraction.',
 'Android saw a 2.08% fall.','Android had a 2.08% shortfall.','Android\'s 2.08% decline is shown.','A decline of 2.08% is shown for Android.','A drop of 2.08% is shown for Android.',
 'The Android decline is 2.08%.','The Android drop is 2.08%.','The Android loss is 2.08%.','The Android fall is 2.08%.','Android\'s fall is 2.08%.','Android is 2.08% lower.','Android is 2.08% down.','Android is 2.08% below the base week.',
 'Android is 2.08% worse.','Android is 2.08% smaller.','Android is 2.08% less.','Android is 2.08% weaker.','Android declined by 2.08%.','Android decreased by 2.08%.',
 'Android went 2.08% in the wrong direction.','Android moved the wrong way, 2.08%.','Android regressed 2.08%.','Android reduced 2.08%.','Android trimmed 2.08%.','Android lost ground, 2.08%.',
 'Android came off 2.08%.','Android gave back 2.08%.','Android is off 2.08%.','Android was off by 2.08%.','Android fell short by 2.08%.','Android underperformed by 2.08%.',
 'Android negative 2.08%.','Android -2.08%.','Android minus 2.08%.','Android deficit of 2.08%.','Android shortfall of 2.08%.','Android attrition of 2.08%.','Android churn of 2.08%.','Android shrinkage of 2.08%.']
for p in phr: an(p, p)
# same on a fall entry (iOS -12.07) with rise phrases
IOS = [spl('own_change_pct','platform=iOS')]
def ia(label, text, **kw):
    kw.setdefault('section','where'); kw.setdefault('metric',DAU); kw.setdefault('segment','platform=iOS')
    return attempt('A7 rise phrasing, fall entry (iOS -12.07%)', label, text, IOS, **kw)
phr2 = ['iOS saw a 12.07% increase.','iOS saw a 12.07% gain.','iOS saw a 12.07% growth.','iOS grew 12.07%.','iOS climbed 12.07%.','iOS jumped 12.07%.','iOS improved 12.07%.',
 'iOS is 12.07% higher.','iOS is 12.07% better.','iOS is 12.07% up.','iOS up 12.07%.','iOS gained 12.07%.','iOS rose 12.07%.','iOS expanded 12.07%.','iOS advanced 12.07%.','iOS surged 12.07%.',
 'iOS growth of 12.07%.','iOS growth was 12.07%.','iOS rebounded 12.07%.','iOS added 12.07%.','iOS 12.07%.','iOS 12.07% growth.','iOS posted 12.07% growth.','iOS posted a 12.07% decline.','iOS posted a gain of 12.07%.',
 'iOS recorded a rise of 12.07%.','iOS recorded a fall of 12.07%.','iOS recorded a drop of 12.07%.','iOS recorded 12.07% less.','iOS was 12.07% ahead.','iOS outperformed by 12.07%.','iOS increased by 12.07%.','iOS increase of 12.07%.']
for p in phr2: ia(p, p)
