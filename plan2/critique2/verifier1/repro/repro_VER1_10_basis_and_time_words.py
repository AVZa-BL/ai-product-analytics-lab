"""The ledger says the window is week_over_week (window.basis); a sentence may call the same -7.99% year over year, month over month, a record low,
or give a calendar month: only `since`, `after`, `before`, `following` ... are asked for an ISO date (D6 time words)."""
from rlib import *
CH = mov('change_pct'); W1D = win('dates','W1'); BAS = win('basis','W1')
kw = dict(section='what_moved', metric=DAU, windows='W1', segment='all')
for t in ['Daily active players fell 7.99% week over week.', 'Daily active players fell 7.99% year over year.', 'Daily active players fell 7.99% month over month.', 'Daily active players fell 7.99% day over day.',
          'Daily active players fell 7.99% in November.', 'Daily active players fell 7.99% in Q4.', 'Daily active players fell 7.99% yesterday.', 'Daily active players fell 7.99% to an all-time low.', 'Daily active players fell 7.99% for the third week running.']:
    go('basis/time words', t, [CH, W1D, BAS], **kw)
