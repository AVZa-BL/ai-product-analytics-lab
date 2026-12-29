from lib import *
C='H1 hidden characters / whitespace vs raw-text triggers'
TOT=[mov('change_pct')]
def f(label, text, cites=TOT, legit=False, **kw):
    kw.setdefault('section','what_moved'); kw.setdefault('metric',DAU); kw.setdefault('segment','all')
    return attempt(C, label, text, cites, legit=legit, **kw)
ZW='\u200b'; NB='\u00a0'
# segment names written in the text but not declared
for form,name in [('Android','plain'),('An'+ZW+'droid','zwsp'),('An\u00addroid','soft hyphen'),('An\u2060droid','word joiner'),('\u0391ndroid','greek Alpha'),('Andr\u043eid','cyrillic o'),('ANDROID','upper'),('android','lower'),('Android\u200d','zwj after'),('A\u200cndroid','zwnj'),('\uff21ndroid','fullwidth A'),('Andro\u0131d','dotless i'),('An&shy;droid','html shy entity'),('And&#114;oid','html numeric entity')]:
    f(f'segment name {name}', f'Daily active players on {form} fell 7.99%.', segment='all')
for form,name in [('iOS','plain'),('i'+ZW+'OS','zwsp'),('\u0456OS','cyrillic i'),('ios','lower'),('iO\u0405','cyrillic S'),('IOS','upper')]:
    f(f'segment iOS {name}', f'Daily active players on {form} fell 7.99%.', segment='all')
for form,name in [('US','plain'),('U'+ZW+'S','zwsp'),('\u0423S','cyrillic U'),('the United States','spelled')]:
    f(f'segment US {name}', f'Daily active players in {form} fell 7.99%.', segment='all')
# event names
EVN = 'iOS 3.4'
for form,name in [('iOS 3.4','plain'),('iOS'+ZW+' 3.4','zwsp'),('iOS'+NB+'3.4','nbsp'),('iOS  3.4','double space'),('IOS 3.4','upper'),('ios 3.4','lower'),('iOS 3.4.0','with .0')]:
    f(f'event name {name}', f'Daily active players fell 7.99% after {form} shipped on 2026-11-19.', segment='all')
# metric names / other words: write a different metric word
for form,name in [('Daily installs','plain'),('Daily'+ZW+' installs','zwsp'),('daily installs','lower')]:
    f(f'other metric {name}', f'{form} fell 7.99%.')
