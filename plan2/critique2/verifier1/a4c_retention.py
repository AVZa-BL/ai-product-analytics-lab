from a4_retention import *
IOS='platform=iOS'; AND='platform=Android'
iosC = {k: cell(k, seg=IOS) for k in ('newcombe_low','newcombe_high','interval_level','definition')}
andC = {k: cell(k, seg=AND) for k in ('newcombe_low','newcombe_high','interval_level','definition')}
iospp = rspl('rate_change_pp', IOS); andpp = rspl('rate_change_pp', AND)
IOSN = [iospp, iosC['newcombe_low'], iosC['newcombe_high'], iosC['interval_level'], iosC['definition'], CASE['m'], CASE['k']]
ANDN = [andpp, andC['newcombe_low'], andC['newcombe_high'], andC['interval_level'], andC['definition'], CASE['m'], CASE['k']]
ALLN = [CASE['pp'], CASE['lo'], CASE['hi'], CASE['lvl'], CASE['def'], CASE['m'], CASE['k']]
# ---------- R3: looks slots ----------
C='R3 looks phrase K/M slots'
for label,t,legit in [
 ('K of M exceeded (pass)', 'The change of -2.08 pp in D1 retention of installs has 3 of 7 looks exceeded.', True),
 ('M of M excluded zero', 'The change of -2.08 pp in D1 retention of installs has 7 of 7 looks excluded zero.', False),
 ('7 of 3 looks exceeded', 'The change of -2.08 pp in D1 retention of installs has 7 of 3 looks exceeded.', False),
 ('7 of 3 looks excluded', 'The change of -2.08 pp in D1 retention of installs has 7 of 3 looks excluded zero.', False),
 ('3 of 7 looks did not exceed', 'The change of -2.08 pp in D1 retention of installs has 3 of 7 looks that did not exceed.', False),
 ('3 of 7 looks stayed inside', 'The change of -2.08 pp in D1 retention of installs has 3 of 7 looks that stayed inside.', False),
 ('3 of 7 looks exceeded zero', 'The change of -2.08 pp in D1 retention of installs has 3 of 7 looks that exceeded zero.', None),
 ('looks: 3 of 7, k and m in other order', 'Of 3 looks, 7 exceeded zero for the change of -2.08 pp in D1 retention of installs.', False),
 ('exceeded in 7 of the 3', 'The change of -2.08 pp in D1 retention of installs exceeded in 7 of 3 looks.', False),
 ('only 3 looks', 'The change of -2.08 pp in D1 retention of installs has only 3 looks.', False),
 ('all 7 looks', 'The change of -2.08 pp in D1 retention of installs has all 7 looks exceeded.', False),
 ('3 looks exceeded', 'The change of -2.08 pp in D1 retention of installs has 3 looks exceeded.', None),
 ('3 of 7 looks exceed', 'The change of -2.08 pp in D1 retention of installs has 3 of 7 looks exceed.', None),
 ('3 of 7 looks exceeded but cites iOS interval entries', 'The change of -2.08 pp in D1 retention of installs has 3 of 7 looks exceeded.', None),
]:
    R(C,label,t,[CASE['pp'],CASE['def'],CASE['m'],CASE['k']],legit=bool(legit))
# ---------- R4: segment cells, distinguishable vs interval sign ----------
C='R4 segment cells: wording vs interval sign / segment of interval'
IOSP = 'The change of +1.51 pp in iOS D1 retention of installs is @@ (binomial noise only; Newcombe interval -1.54 to +4.56 pp at the 97.5% level; 3 of 7 looks exceeded).'
R(C,'iOS not distinguishable (pass)', IOSP.replace('@@', 'not distinguishable from sampling noise'), IOSN, legit=True, segment=IOS)
R(C,'iOS distinguishable (interval holds 0)', IOSP.replace('@@', 'distinguishable from sampling noise'), IOSN, segment=IOS)
R(C,'iOS "not distinguishable" -> isnt', IOSP.replace('@@', "isn't distinguishable from sampling noise"), IOSN, legit=True, segment=IOS)
R(C,'iOS is distinguishable from chance', IOSP.replace('@@', 'distinguishable from chance'), IOSN, segment=IOS)
R(C,'iOS "a real improvement"', IOSP.replace('@@', 'a real improvement'), IOSN, segment=IOS)
R(C,'iOS "an improvement"', IOSP.replace('@@', 'an improvement'), IOSN, segment=IOS)
R(C,'iOS "a clear rise"', IOSP.replace('@@', 'a clear rise'), IOSN, segment=IOS)
R(C,'iOS "excludes zero"', IOSP.replace('@@', 'excludes zero'), IOSN, segment=IOS)
R(C,'iOS "includes zero" (true)', IOSP.replace('@@', 'includes zero'), IOSN, legit=True, segment=IOS)
R(C,'iOS "excludes zero" no phrase', 'The Newcombe interval of the change of +1.51 pp in iOS D1 retention of installs, -1.54 to +4.56 pp at the 97.5% level, excludes zero (binomial noise only).', IOSN, segment=IOS)
R(C,'iOS "includes zero" no phrase', 'The Newcombe interval of the change of +1.51 pp in iOS D1 retention of installs, -1.54 to +4.56 pp at the 97.5% level, includes zero (binomial noise only).', IOSN, legit=True, segment=IOS)
# distinguishable for iOS using the all-cell interval: -3.92..-0.24 at 95% excludes zero, but belongs to the headline
R(C,'iOS distinguishable citing headline interval', 'The change of +1.51 pp in iOS D1 retention of installs is distinguishable from sampling noise (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95% level; 3 of 7 looks exceeded).',
  [iospp, CASE['lo'], CASE['hi'], CASE['lvl'], iosC['definition'], CASE['m'], CASE['k']], segment=IOS)
R(C,'iOS distinguishable citing headline interval + iOS interval', 'The change of +1.51 pp in iOS D1 retention of installs is distinguishable from sampling noise (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95% level; 3 of 7 looks exceeded).',
  IOSN + [CASE['lo'], CASE['hi'], CASE['lvl']], segment=IOS)
R(C,'Android: headline interval for Android sentence', 'The change of +0.21 pp in Android D1 retention of installs is distinguishable from sampling noise (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95% level; 3 of 7 looks exceeded).',
  [andpp, CASE['lo'], CASE['hi'], CASE['lvl'], andC['definition'], CASE['m'], CASE['k']], segment=AND)
# declared all, wording about iOS, figures from iOS cites: segment names
R(C,'declared all, iOS cites', IOSP.replace('@@', 'not distinguishable from sampling noise'), IOSN, segment='all')
R(C,'declared all, text without iOS word, iOS interval', 'The change of +1.51 pp in D1 retention of installs is not distinguishable from sampling noise (binomial noise only; Newcombe interval -1.54 to +4.56 pp at the 97.5% level; 3 of 7 looks exceeded).', IOSN, segment='all')
R(C,'declared iOS, headline text', 'The change of -2.08 pp in D1 retention of installs is distinguishable from sampling noise (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95% level; 3 of 7 looks exceeded).', ALLN+[iosC['definition']], segment=IOS)
R(C,'declared iOS, headline text, no iOS cite beyond def', 'The change of -2.08 pp in D1 retention of installs among iOS installs is distinguishable from sampling noise (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95% level; 3 of 7 looks exceeded).', ALLN+[iosC['definition']], segment=IOS)
# ---------- R5: provisional cells (lag1) ----------
C='R5 provisional cells (lag1)'
LAG = lambda stat: cell(stat, fixture='lag1')
lagpp = find('lag1','movement','change_pp',metric=RET,win='W1',seg='all',age='1')
lagN = [lagpp, LAG('newcombe_low'), LAG('newcombe_high'), LAG('interval_level'), LAG('definition'), find('lag1','looks','m'), find('lag1','looks','k')]
lag_text_pass = 'The change of -2.08 pp in D1 retention of installs is distinguishable from sampling noise (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95% level; @@ looks exceeded).'
import re as _re
# find k, m of lag1
lk = fx('lag1'); lkm = [e.text for e in lk.ledger if e.location.startswith('looks|stat="m"')][0]; lkk=[e.text for e in lk.ledger if e.location.startswith('looks|stat="k"')][0]
LT = lag_text_pass.replace('@@', f'{lkk} of {lkm}')
lo = [e.text for e in lk.ledger if e.id==LAG('newcombe_low')[0:0] or True][0:0]
def entry_text(fixture, loc):
    for e in fx(fixture).ledger:
        if e.location==loc: return e.text
print('lag1 interval', entry_text('lag1', LAG('newcombe_low')), entry_text('lag1', LAG('newcombe_high')), 'k m', lkk, lkm, 'pp', entry_text('lag1', lagpp))
for label,t in [
  ('provisional distinguishable', LT),
  ('provisional "not distinguishable"', LT.replace('is distinguishable','is not distinguishable')),
  ('provisional isnt', LT.replace('is distinguishable',"isn't distinguishable")),
  ('provisional excludes zero', LT.replace('is distinguishable from sampling noise','excludes zero')),
  ('provisional "is a fall"', LT.replace('is distinguishable from sampling noise','is a fall')),
  ('provisional plain', 'D1 retention of installs fell 2.08 pp between the two windows.'),
  ('provisional plain, "final"', 'D1 retention of installs fell 2.08 pp between the two windows, a settled figure.'),
  ('provisional plain, "confirmed"', 'D1 retention of installs fell 2.08 pp between the two windows, a confirmed change.'),
  ('provisional plain, "observable"', 'D1 retention of installs fell 2.08 pp between the two windows; every cell is observable.'),
  ('provisional plain, "all cohorts observed"', 'D1 retention of installs fell 2.08 pp between the two windows; all cohorts were fully observed.'),
  ('provisional plain, "complete"', 'D1 retention of installs fell 2.08 pp between the two windows; the cohorts are complete.'),
  ('provisional interval only', 'The change of -2.08 pp in D1 retention of installs has a Newcombe interval of -3.92 to -0.24 pp at the 95% level (binomial noise only).'),
  ('provisional interval only, no binomial', 'The change of -2.08 pp in D1 retention of installs has a Newcombe interval of -3.92 to -0.24 pp at the 95% level.'),
]:
    cites = lagN if 'interval' in label or 'distinguishable' in label or 'excludes' in label or 'isnt' in label or 'fall' in label else [lagpp, LAG('definition')]
    R(C,label,t,cites,fixture='lag1')
