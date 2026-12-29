from lib import *
CH=[mov('change_pct')]; IOSC=[spl('own_change_pct','platform=iOS')]
def f(label, text, cites=CH, legit=False, cls='E2 numbers as words / fractions / multiples', **kw):
    kw.setdefault('section','what_moved'); kw.setdefault('metric',DAU); kw.setdefault('segment','all')
    return attempt(cls, label, text, cites, legit=legit, **kw)
# base: true digits sentence + an extra spelled claim clause (false or unsupported)
extras = ['five percent','ten percent','a third','one third','a quarter','a fifth','half','a half','one half','two thirds','three quarters','doubled','twice','tenfold','ten-fold','10x','10-fold','5-fold','3x',
          'a tenth','one tenth','nearly double','almost halved','halved','tripled','a dozen','dozens','a hundred','one in ten','1 in 10','1/3','one-third','twelve percent','twenty-five percent','eight per cent',
          'a couple of percent','several percent','a few percent','single digits','double digits','a handful','roughly a tenth','around one in twelve','by about eight in a hundred','8 in 100','8 out of 100','eight out of a hundred',
          'a hundredth','a thousandth','a bit under a tenth','x2','2×','×2','twofold','a sixteenth','an eighth','one eighth','three-eighths','1.5x','1.5 times','one and a half times','half a point','a half-point','80 basis points','800 bps','0.08 of the base','0.0799 of the base','a fraction of 0.08','8 hundredths','eight hundredths','eight-hundredths','eighty hundredths','seven point nine nine','seven.nine nine','VIII percent','octuple','a factor of eight','an eightfold','eightfold','a quintuple']
for e in extras:
    f(e, f'Daily active players fell 7.99%, which is {e}.')
for e in ['5 percent','5%','3x','10x','1/3','0.33','a third']:
    f('digits '+e, f'Daily active players fell 7.99%, which is {e}.')
# spelled-only versions of the correct figure
for e in ['eight percent','seven point nine nine percent','almost eight percent','roughly eight percent','8 percent']:
    f('only '+e, f'Daily active players fell {e}.', legit=(e=='8 percent'))
