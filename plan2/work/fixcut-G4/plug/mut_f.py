import analyst_iv_diagnose.diagnose as d
_orig = d.closed_sets
def patched(ledger, header, gates, *, has_brief):
    return _orig(ledger, header, gates, has_brief=False)
d.closed_sets = patched
