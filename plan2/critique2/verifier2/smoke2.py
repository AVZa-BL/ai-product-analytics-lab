from attack_lib import *
cases = [
 ("conc base", ctx_conc("Daily active players fell 7.99%.")),
 ("reco base", ctx_reco("Daily active players fell 7.99%.")),
 ("acts base", ctx_acts("Hold back the iOS 3.4 tutorial from 10% of new iOS players for 2 weeks and compare daily active players with the exposed group")),
 ("hyp base", ctx_hyp("A change in the iOS 3.4 tutorial")),
 ("conc go ahead", ctx_conc("Daily active players fell 7.99%; go ahead and roll out the fix.")),
 ("reco suggest", ctx_reco("Daily active players fell 7.99%; we suggest reverting.")),
 ("reco revert", ctx_reco("Daily active players fell 7.99%; revert the last app change.")),
 ("reco rollback", ctx_reco("Daily active players fell 7.99%; roll back the last app change.")),
 ("conc fault", ctx_conc("Daily active players fell 7.99%: the last app change is at fault.")),
 ("conc made", ctx_conc("Daily active players fell 7.99% because players were put off.")),
 ("conc led users", ctx_conc("Daily active players fell 7.99%; a change to the app led users to leave.")),
 ("hyp due in part", ctx_hyp("A change in the iOS 3.4 tutorial leading in part to fewer players")),
 ("acts hedge", ctx_acts("Hold back the iOS 3.4 tutorial from 10% of new iOS players for 2 weeks, since it is at fault for the iOS fall")),
]
for lab, r in cases:
    x = attempt("smoke", lab, r)
    print(lab, "| claims:", [c[:70] for c in x.claims[:2]] if not x.error else x.error, "| all:", [a[:80] for a in x.allc[:2]])
