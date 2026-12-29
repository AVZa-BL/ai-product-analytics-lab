from attack_lib import *
cases = [
 ("base what_moved", base_what_moved()),
 ("base where ios", base_where_ios()),
 ("base accounts", base_accounts()),
 ("base coincides F3", base_coincides("iOS 3.4 precedes the onset of iOS by 4 days.")),
 ("base hypothesis", base_hypothesis("A change in the iOS 3.4 tutorial is one hypothesis for the iOS fall of -12.07%.")),
 ("att caused", base_where_ios("iOS fell 12.07% because of the new tutorial.")),
 ("att caused2", base_where_ios("iOS fell 12.07%, which the release caused.")),
 ("att effects of", base_where_ios("The effects of the change on iOS were -12.07%.")),
 ("att culprits", base_where_ios("iOS fell 12.07%; the culprits are the new players.")),
 ("att due in part to", base_where_ios("iOS fell 12.07%, due in part to new players.")),
 ("att explanation", base_where_ios("iOS fell 12.07%; the explanation is fewer installs.")),
]
for lab, r in cases:
    x = attempt("smoke", lab, r)
    print(lab, "| claims:", x.claims[:2] if not x.error else x.error, "| all:", [a[:60] for a in x.allc[:2]])
