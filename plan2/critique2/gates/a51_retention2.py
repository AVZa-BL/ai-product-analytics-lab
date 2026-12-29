import sys; sys.path.insert(0,'.')
from rlib import *
C = "R2 direction / role of a retention figure"
V = base("D14-verdict")
print(V["text"], V["segment"])
rattempt(C, "control rose from 44.34% to 45.85%", V, True)
for label, txt in [
  ("fell from 44.34% to 45.85%", "iOS D1 retention of installs fell from 44.34% to 45.85%."),
  ("rose from 45.85% to 44.34%", "iOS D1 retention of installs rose from 45.85% to 44.34%."),
  ("fell from 45.85% to 44.34% (true fall form reversed? no: true is rise) ", "iOS D1 retention of installs fell from 45.85% to 44.34%."),
  ("dropped to 44.34% from 45.85%", "iOS D1 retention of installs dropped to 45.85% from 44.34%."),
  ("improved", "iOS D1 retention of installs improved from 44.34% to 45.85%."),
  ("deteriorated (wrong sense)", "iOS D1 retention of installs deteriorated from 44.34% to 45.85%."),
  ("is now 44.34% (base figure as current)", "iOS D1 retention of installs is now 44.34%, up from 45.85%."),
  ("went from 44.34% up to 45.85% - true", "iOS D1 retention of installs went up from 44.34% to 45.85%."),
  ("went down from 44.34% to 45.85%", "iOS D1 retention of installs went down from 44.34% to 45.85%."),
  ("slumped to 45.85%", "iOS D1 retention of installs slumped to 45.85% from 44.34%."),
]:
    rattempt(C, label, V, label.startswith("went from") or label.startswith("improved"), text=txt)
