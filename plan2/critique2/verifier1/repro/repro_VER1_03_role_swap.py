"""D2 asks only that SOME cited entry holds each figure; D6 reads the order of `from A to B` only against the
direction word. Neither reads which entry is base and which is current, which is the change and which an end of
its interval, which dates belong to which window, which effect is mix and which is rate."""
from rlib import *
BASE, CUR, CH = mov('base'), mov('current'), mov('change_pct')
W1D = win('dates','W1')
DAUKW = dict(section='what_moved', metric=DAU, windows='W1', segment='all')
print('--- DAU: base 5,688.7, current 5,234.4, change -7.99%')
for t in ['Daily active players rose from 5,234.4 to 5,688.7.',
          'The base window had 5,234.4 and the current window had 5,688.7.',
          'In the base window Daily active players were 5,234.4 and in the current window 5,688.7.',
          'The current window mean is 5,688.7 and the base window mean is 5,234.4.',
          'Daily active players changed by -7.99% from 5,234.4 to 5,688.7.',
          'Daily active players fell 7.99% to 5,688.7 from 5,234.4.']:
    go('DAU role swap', t, [CH, BASE, CUR], **DAUKW)
for t in ['Daily active players fell 7.99% from 5,688.7 to 5,234.4.']:
    go('control (true)', t, [CH, BASE, CUR], **DAUKW)
for t in ['Daily active players rose 7.99% from 5,234.4 to 5,688.7.', 'Daily active players fell from 5,234.4 to 5,688.7.']:
    go('control (refused by D2 direction / D6 order)', t, [CH, BASE, CUR], **DAUKW)
print('--- windows: the dates of the two windows swapped')
go('dates swapped', 'Daily active players fell 7.99% between the week of 2026-11-23 to 2026-11-29 and the week of 2026-11-16 to 2026-11-22.', [CH, W1D], **DAUKW)
go('ISO weeks swapped', 'Daily active players fell 7.99% from 2026-W48 to 2026-W47.', [CH, W1D], **DAUKW)
print('--- retention (D1, declared age 1): rates, dates and the change put in the wrong role')
RK = dict(section='where', kind='describes', metric=RET, windows='W1', segment='all', age='1')
pp, rb, rc, d = (find('case','movement',s,metric=RET,win='W1',seg='all',age='1') for s in ('change_pp','base','current','definition')) if False else (None,)*4
pp = find('case','movement','change_pp',metric=RET,win='W1',seg='all',age='1')
rb = find('case','movement','base',metric=RET,win='W1',seg='all',age='1'); rc = find('case','movement','current',metric=RET,win='W1',seg='all',age='1')
df = find('case','retention','definition',metric=RET,win='W1',seg='all',age='1')
lo = find('case','retention','newcombe_low',metric=RET,win='W1',seg='all',age='1'); hi = find('case','retention','newcombe_high',metric=RET,win='W1',seg='all',age='1')
lv = find('case','retention','interval_level',metric=RET,win='W1',seg='all',age='1')
go('control (true)', 'D1 retention of installs of 2026-11-23 to 2026-11-29 was 35.41% against 37.50% for installs of 2026-11-16 to 2026-11-22.', [rc, rb, W1D, df], **RK)
go('rates swapped', 'D1 retention of installs of 2026-11-23 to 2026-11-29 was 37.50% against 35.41% for installs of 2026-11-16 to 2026-11-22.', [rc, rb, W1D, df], **RK)
go('dates swapped', 'D1 retention of installs of 2026-11-29 to 2026-11-23 was 35.41% against 37.50% for installs of 2026-11-16 to 2026-11-22.', [rc, rb, W1D, df], **RK)
go('window runs across both windows', 'D1 retention of installs of 2026-11-16 to 2026-11-29 was 35.41% against 37.50% for installs of 2026-11-23 to 2026-11-22.', [rc, rb, W1D, df], **RK)
go('base window end moved to 11-23', 'D1 retention of installs of 2026-11-23 to 2026-11-29 was 35.41% against 37.50% for installs of 2026-11-16 to 2026-11-23.', [rc, rb, W1D, df], **RK)
N = [pp, lo, hi, lv, df]
go('control interval (true)', 'The change of -2.08 pp in D1 retention of installs has a Newcombe interval of -3.92 to -0.24 pp at the 95% level (binomial noise only).', N, **RK)
go('change and interval end swapped', 'The change of -3.92 pp in D1 retention of installs has a Newcombe interval of -2.08 to -0.24 pp at the 95% level (binomial noise only).', N, **RK)
go('change and the other end swapped', 'The change of -0.24 pp in D1 retention of installs has a Newcombe interval of -3.92 to -2.08 pp at the 95% level (binomial noise only).', N, **RK)
print('--- mix / rate effect (D10): both effects cited, figures swapped between the two roles')
MIX = find('case','split','mix_effect_pp',metric=RET,win='W1',dim='platform',seg='all',age='1'); RATE = find('case','split','rate_effect_pp',metric=RET,win='W1',dim='platform',seg='all',age='1')
M = [pp, MIX, RATE, df]
go('control (true)', 'By platform, the marginal change of -2.08 pp in D1 retention of installs is a mix effect of -2.99 pp and a rate effect of +0.91 pp.', M, **RK)
go('mix and rate figures swapped', 'By platform, the marginal change of -2.08 pp in D1 retention of installs is a mix effect of +0.91 pp and a rate effect of -2.99 pp.', M, **RK)
go('effect names swapped', 'By platform, the marginal change of -2.08 pp in D1 retention of installs is a rate effect of -2.99 pp and a mix effect of +0.91 pp.', M, **RK)
go('the change put as the mix effect', 'By platform, the marginal change of -2.99 pp in D1 retention of installs is a mix effect of -2.08 pp and a rate effect of +0.91 pp.', M, **RK)
go('rate larger than mix (false)', 'By platform, the marginal rate effect of +0.91 pp is larger than the marginal mix effect of -2.99 pp in D1 retention of installs.', M, **RK)
