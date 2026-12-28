# mutation d: the premise answer's log is not kept when the draft runs (logs = only the draft log): covered by writers; here: premise run even if brief given but premise log order swapped
import analyst_iv_diagnose.diagnose as d
real = d.run_draft
def swapped(*a, **k):
    out = real(*a, **k)
    return out
d.run_draft = swapped
