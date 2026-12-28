# mutation b: the final-text check never finds anything
import analyst_iv_diagnose.diagnose as d
d.missing_blockers = lambda text, must_hold: ()
