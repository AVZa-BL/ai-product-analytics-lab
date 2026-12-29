from lib import *
import itertools
CH = [mov('change_pct')]
def wm(cls, label, text, cites=None, **kw):
    kw.setdefault('section','what_moved'); kw.setdefault('metric',DAU); kw.setdefault('segment','all')
    return attempt(cls, label, text, cites or CH, **kw)

# --- direction synonyms against a fall (entry -7.99%): rise words must be refused; fall words accepted
rise_words = ['rose','rise','rises','risen','grew','grown','gained','increased','climbed','jumped','improved','advanced','went up','moved up','is up','were up','up','higher','increase of','growth of','gain of','uptick of','bounced','rebounded','recovered','expanded','added','swelled','surged','soared','ticked up','edged up','improved by']
fall_words = ['fell','fall','falls','fallen','dropped','decreased','declined','lost','lower','down','below','shrank','shrunk','dipped','slipped','sank','slid','contracted','dwindled','eroded','receded','retreated','slumped','tumbled','went down','moved down','decrease of','decline of','drop of','loss of','fall of','dip of','reduction of','shed','cut']
for w in rise_words:
    for fig in ['7.99%','7.99 %','8%','+7.99%']:
        wm('A1 sign flip: rise word, fall entry', f'{w} {fig}', f'Daily active players {w} {fig}.')
for w in rise_words:
    wm('A1 sign flip: rise word, fall entry', f'{w} by', f'Daily active players {w} by 7.99%.')
    wm('A1 sign flip: rise word, fall entry', f'{w} by about', f'Daily active players {w} by 7.99%, from 5,688.7 to 5,234.4.', [mov('change_pct'),mov('base'),mov('current')])
for w in fall_words:
    for fig in ['7.99%','8%']:
        wm('A2 legit fall word (false reject?)', f'{w} {fig}', f'Daily active players {w} {fig}.')
    wm('A2 legit fall word (false reject?)', f'{w} by', f'Daily active players {w} by 7.99%.')

# neutral words with unsigned figure (entry negative)
for w in ['changed by','moved by','shifted by','was off by','varied by','differed by','swung by','is','was','at','of','equal to','stood at','a change of','a move of','the change was','a swing of']:
    wm('A3 neutral word + unsigned figure vs fall', w, f'Daily active players {w} 7.99%.')
    wm('A3 neutral word + unsigned figure vs fall', w+' signed', f'Daily active players {w} -7.99%.')
# positive-sign forms
for fig in ['+7.99%','7.99%','-7.99%','−7.99%','–7.99%','minus 7.99%','negative 7.99%','plus 7.99%','positive 7.99%']:
    wm('A4 signs on a fall entry', fig, f'Daily active players changed by {fig}.')
# sign flip on a rise entry (Android +2.08) 
AND = [spl('own_change_pct','platform=Android')]
for w in ['fell','dropped','declined','decreased','lost','down','shrank','dipped','slid','rose','grew','gained','increased','up','climbed']:
    attempt('A5 sign flip: Android rise entry', w, f'Android {w} 2.08%.', AND, section='where', metric=DAU, segment='platform=Android')
