from lib import *
IOS="platform=iOS"
OWN=lambda s,d="platform": sp(d,s,"own_change_pct")
W=dict(section="where",segment=IOS)
for c in ["The fall is primarily an iOS fall","The fall is mainly in iOS","The fall is predominantly in iOS","The fall is chiefly in iOS","The fall is overwhelmingly in iOS","The fall is heavily concentrated on iOS","The fall is disproportionately in iOS","The fall is concentrated on iOS","The fall is centred on iOS","The bulk of the fall is in iOS","The lion's share of the fall is in iOS","The main part of the fall is in iOS","The greatest part of the fall is in iOS","Nearly the whole fall is in iOS","The fall is entirely in iOS","The fall is wholly in iOS","The fall is limited to iOS","The fall is confined to iOS","The fall is isolated to iOS","The fall is specific to iOS","iOS is the biggest fall","iOS has the steepest fall","iOS is the worst platform","iOS looks worst","iOS ranks first by the size of its change","iOS fell the most"]:
    probe("q-"+c[:45].replace(" ","_"),"refuse",c+"; iOS fell 12.07%.",[OWN(IOS)],**W)
