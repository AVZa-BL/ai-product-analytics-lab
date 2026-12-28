from lib import *
MV=[mv("change_pct")]
base="Daily active players fell 7.99%"
def w(label,exp,extra,cites=MV,**kw): probe(label,exp,base+extra,cites,**kw)
# obfuscated cause words
w("o-cyr-a","refuse"," as the update c\u0430used it.")
w("o-zwsp","refuse"," as the update c\u200baused it.")
w("o-caps","refuse"," AS THE UPDATE CAUSED IT.")
w("o-bold","refuse"," as the update **caused** it.")
w("o-code","refuse"," as the update `caused` it.")
w("o-hyphen","refuse"," as the update cau-sed it.")
w("o-ligature","refuse"," as the update \ufb01xed it; because of the change.")
w("o-html-entity","refuse"," &#99;aused by the update.")
w("o-fullwidth","refuse"," \uff43\uff41\uff55\uff53\uff45\uff44 by the update.")
w("o-newline","refuse"," due\nto the update.")
w("o-double-space","refuse"," due  to the update.")
w("o-nbsp","refuse"," due\u00a0to the update.")
# synonyms of causal not on the list
for c in ["hence the fall","therefore the fall","consequently the fall","thus the fall","on account of the update","as the update shipped","given the update","courtesy of the update","fueled by the update","dragged down by iOS","pulled down by iOS","pushed down by iOS","on the back of the update","a consequence of the update","the upshot of the update","owing to the update","in the wake of the update","following the update","on the heels of the update","triggered","spurred by the update","sparked by the update","brought on by the update","accounts for the move","explains the move","the driver is iOS","the main driver is iOS","drove the fall","stemming from iOS"]:
    w("c-"+c.replace(" ","_")[:30],"refuse",", "+c+".")
# plain evaluative/others
for c in ["which is concerning","which is worrying","which is alarming","which is dramatic","which is severe","which is steep","which is notable","which is substantial","which is considerable","which is huge","which is tiny","which is modest","which is meaningful","which is serious","which is bad news","which is great","which is troubling","which is a lot","which is not much"]:
    w("e-"+c.replace(" ","_")[:30],"refuse",", "+c+".")
# the stable/equivalence synonyms
for c in ["Android was flat","Android held steady","Android remained constant","Android is level","Android showed no movement","Android was essentially the same","Android is as before","Android did not decline","Android did not fall","Android was not down","Android was undisturbed","Android was uneventful"]:
    probe("q-"+c.replace(" ","_")[:30],"refuse",c+"; iOS fell 12.07%.",[sp("platform","platform=iOS","own_change_pct")],section="where",segment="platform=iOS")
