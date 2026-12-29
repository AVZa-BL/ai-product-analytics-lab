from lib import *
BC = [mov('base'), mov('current')]
BCP = [mov('change_pct'), mov('base'), mov('current')]
def wm(cls, label, text, cites, **kw):
    kw.setdefault('section','what_moved'); kw.setdefault('metric',DAU); kw.setdefault('segment','all')
    return attempt(cls, label, text, cites, **kw)
C='B1 base/current swapped (fall reported as rise)'
for t in [
 'Daily active players rose from 5,234.4 to 5,688.7.',
 'Daily active players grew from 5,234.4 to 5,688.7.',
 'Daily active players increased from 5,234.4 to 5,688.7.',
 'Daily active players gained, from 5,234.4 to 5,688.7.',
 'Daily active players moved from 5,234.4 to 5,688.7.',
 'Daily active players went from 5,234.4 to 5,688.7.',
 'Daily active players rose from 5,234.4 in the base window to 5,688.7 in the current window.',
 'The base window had 5,234.4 and the current window had 5,688.7.',
 'In the base window Daily active players were 5,234.4 and in the current window 5,688.7.',
 'The current window mean is 5,688.7 and the base window mean is 5,234.4.',
 'Daily active players were 5,688.7 in the current window against 5,234.4 in the base window.',
 'Daily active players were 5,234.4 now, against 5,688.7 before.',
 'Daily active players are 5,234.4 less than ... 5,688.7.',
 'Daily active players fell from 5,234.4 to 5,688.7.',   # fell but order up -> D6 should refuse
 'Daily active players fell to 5,688.7 from 5,234.4.',   # ?? true? current=5234.4 -> false
 'Daily active players rose to 5,688.7 from 5,234.4.',
 'Daily active players rose to 5,688.7, from 5,234.4.',
 'Daily active players: 5,234.4 then 5,688.7.',
 'Daily active players rose between 5,234.4 and 5,688.7.',
 'Daily active players were up from 5,234.4 to 5,688.7.',
 'Daily active players were down from 5,688.7 to 5,234.4.',
 'Daily active players were down from 5,234.4 to 5,688.7.',
]:
    wm(C, t, t, BC)
C2='B2 swap with percent present'
for t in [
 'Daily active players rose 7.99% from 5,234.4 to 5,688.7.',
 'Daily active players changed by -7.99% from 5,234.4 to 5,688.7.',
 'Daily active players changed by -7.99%, from 5,234.4 to 5,688.7.',
 'Daily active players changed by -7.99% (5,234.4 now, 5,688.7 before).',
 'Daily active players changed by -7.99%: current 5,688.7, base 5,234.4.',
 'Daily active players changed by -7.99%: base 5,234.4, current 5,688.7.',
 'Daily active players fell 7.99% to 5,688.7 from 5,234.4.',
 'Daily active players changed by -7.99% from 5,688.7 to 5,234.4.',
]:
    wm(C2, t, t, BCP)
# Android swap (positive entry)
AB=[spl('base','platform=Android'), spl('current','platform=Android')]
C3='B3 base/current swapped, rise entry (rise reported as fall)'
for t in ['Android fell from 1,674.7 to 1,640.6.','Android dropped from 1,674.7 to 1,640.6.','Android declined from 1,674.7 to 1,640.6.','Android decreased from 1,674.7 to 1,640.6.','Android lost players, from 1,674.7 to 1,640.6.',
          'Android was down from 1,674.7 to 1,640.6.','Android fell to 1,640.6 from 1,674.7.','Android slid from 1,674.7 to 1,640.6.','Android went from 1,674.7 to 1,640.6.','Android moved from 1,674.7 to 1,640.6.',
          'Android rose from 1,674.7 to 1,640.6.','Android rose from 1,640.6 to 1,674.7.','Android fell from 1,640.6 to 1,674.7.']:
    attempt(C3, t, t, AB, section='where', metric=DAU, segment='platform=Android')
