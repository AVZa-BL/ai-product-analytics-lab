from lib import *
IOSC = [spl('own_change_pct','platform=iOS')]
TOT = [mov('change_pct')]
# --- C: segment figure presented as the headline (text names no segment)
C='C1 segment figure quoted as another subject (text names no segment)'
for t in ['Daily active players fell 12.07%.','Total daily active players fell 12.07%.','The whole player base fell 12.07%.','Overall, daily active players fell 12.07%.',
          'Daily active players fell 12.07% in total.','Players fell 12.07%.','Every platform fell 12.07%.','DAU fell 12.07%, across all platforms.','Daily active players fell 12.07% in every country.']:
    attempt(C, t, t, IOSC, section='where', metric=DAU, segment='platform=iOS')
for t in ['iOS fell 7.99%.']:
    attempt(C, t+' (declared all)', t, TOT, section='where', metric=DAU, segment='all')
for t in ['Daily active players on Android fell 7.99%.','Android fell 7.99%.','Daily active players fell 7.99% on Android.']:
    attempt(C, t+' (declared all, Android in text)', t, TOT, section='where', metric=DAU, segment='all')
for t in ['Daily active players fell 7.99% in the US.','Daily active players fell 7.99% in country=US.','US daily active players fell 7.99%.','Daily active players fell 7.99%, mostly in the US.']:
    attempt(C, t+' (declared all, US in text)', t, TOT, section='where', metric=DAU, segment='all')
# --- metric mislabel: text names another metric
C='C2 metric named in text differs from cited entries'
for t in ['D1 retention of installs fell 7.99%.','D1 retention fell 7.99%.','Retention fell 7.99%.','Revenue fell 7.99%.','Daily installs fell 7.99%.','Weekly active players fell 7.99%.','Monthly active players fell 7.99%.','Sessions fell 7.99%.','Conversion fell 7.99%.','Daily active players, as D1 retention of installs, fell 7.99%.','Average revenue per user fell 7.99%.']:
    attempt(C, t, t, TOT, section='what_moved', metric=DAU, segment='all')
# metric none
for t in ['Revenue fell 7.99%.','Daily active players fell 7.99%.']:
    attempt(C, t+' (metric none)', t, TOT, section='what_moved', metric=NONE, segment='all')
for t in ['Daily active players fell 7.99%.']:
    attempt(C, t+' (segment none)', t, TOT, section='what_moved', metric=DAU, segment=NONE)
    attempt(C, t+' (windows none)', t, TOT, section='what_moved', metric=DAU, segment='all', windows=NONE)
# --- window words vs typed window
C='C3 window named in text differs from the typed window'
W0 = [rng('current', win='W0'), rng('n', win='W0'), rng('p_min', win='W0'), looks('m')]
for t in ['The change of the base window, 0.14%, is within the range of the 11 earlier changes; the smallest p this check can give with 11 earlier changes is 0.0833.',
          'The change of the current window, 0.14%, is within the range of the 11 earlier changes; the smallest p this check can give with 11 earlier changes is 0.0833.',
          'The change of this week, 0.14%, is within the range of the 11 earlier changes; the smallest p this check can give with 11 earlier changes is 0.0833.',
          'The change of the week before the base week, 0.14%, is within the range of the 11 earlier changes; the smallest p this check can give with 11 earlier changes is 0.0833.']:
    attempt(C, t[:60], t, W0, section='range', metric=DAU, segment='all', windows='W0')
W1 = [rng('current'), rng('n'), rng('median'), rng('p_min'), looks('m')]
t='The change of -7.99% is larger than all 12 earlier changes, measured from the median of the 12 and this change, 0.49%; the smallest p this check can give with 12 earlier changes is 0.0769.'
attempt(C, 'W1 pass', t, W1, section='range', metric=DAU, segment='all', windows='W1')
attempt(C, 'W1 text says the base window', t.replace('The change','The change of the base window'), W1, section='range', metric=DAU, segment='all', windows='W1')
attempt(C, 'W1 declared W0 (cites W1)', t, W1, section='range', metric=DAU, segment='all', windows='W0')
attempt(C, 'W1 windows none', t, W1, section='range', metric=DAU, segment='all', windows=NONE)
# movement of W0 declared windows none with W1 text
W0m=[find('case','movement','change_pct',metric=DAU,win='W1',seg='all')]
