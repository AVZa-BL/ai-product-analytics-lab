# mutation a: the closed sets are built as for a run with a brief even when no brief was given
import analyst_iv_diagnose.diagnose as d
real = d.closed_sets
d.closed_sets = lambda ledger, header, gates, *, has_brief: real(ledger, header, gates, has_brief=True)
