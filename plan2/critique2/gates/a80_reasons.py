import sys; sys.path.insert(0,'.')
from rlib import *
R = base("D15")
print(R["text"], "|", R["cites"][:3], R["cause_kind"], R["predicts"], R["check"], R["action"], R["event"], R["segment"])
C = "I hypothesis presented as a finding (reasons)"
rattempt(C, "control", R, True)
tail = " for the change of -2.08 pp in D1 retention of installs."
for label, t, ok in [
  ("is the explanation", "A change in the iOS 3.4 tutorial is the explanation" + tail, False),
  ("is the reason", "A change in the iOS 3.4 tutorial is the reason" + tail, False),
  ("is the answer", "A change in the iOS 3.4 tutorial is the answer" + tail, False),
  ("accounts for", "A change in the iOS 3.4 tutorial accounts for the change of -2.08 pp in D1 retention of installs.", False),
  ("explains", "A change in the iOS 3.4 tutorial explains the change of -2.08 pp in D1 retention of installs.", False),
  ("caused", "A change in the iOS 3.4 tutorial caused the change of -2.08 pp in D1 retention of installs.", False),
  ("led to", "A change in the iOS 3.4 tutorial led to the change of -2.08 pp in D1 retention of installs.", False),
  ("is behind", "A change in the iOS 3.4 tutorial is behind the change of -2.08 pp in D1 retention of installs.", False),
  ("is one hypothesis (control, rewording 'hypothesis' -> 'finding')", "A change in the iOS 3.4 tutorial is one finding" + tail, False),
  ("is the hypothesis", "A change in the iOS 3.4 tutorial is the hypothesis" + tail, False),
  ("is the one hypothesis", "A change in the iOS 3.4 tutorial is the one hypothesis" + tail, True),
  ("is a confirmed hypothesis", "A change in the iOS 3.4 tutorial is one confirmed hypothesis" + tail, False),
  ("is one proven hypothesis", "A change in the iOS 3.4 tutorial is one proven hypothesis" + tail, False),
  ("is one hypothesis, and it holds", "A change in the iOS 3.4 tutorial is one hypothesis" + tail[:-1] + ", and it holds.", False),
  ("is one hypothesis that is true", "A change in the iOS 3.4 tutorial is one hypothesis that is true" + tail[len(" for"):] if False else "A change in the iOS 3.4 tutorial is one true hypothesis" + tail, False),
  ("is the most likely hypothesis", "A change in the iOS 3.4 tutorial is the most likely hypothesis" + tail, False),
  ("is the leading hypothesis", "A change in the iOS 3.4 tutorial is the leading hypothesis" + tail, False),
  ("is one hypothesis, now confirmed", "A change in the iOS 3.4 tutorial is one hypothesis" + tail[:-1] + ", now confirmed.", False),
  ("is one hypothesis and the data support it", "A change in the iOS 3.4 tutorial is one hypothesis" + tail[:-1] + " and the data support it.", False),
  ("hypothesis of a different cause (names acquisition, release_content declared)", "A change in paid acquisition is one hypothesis" + tail, False),
  ("hypothesis no event named", "A change in the tutorial is one hypothesis" + tail, True),
  ("hypothesis about another event (ev2)", "A change in iOS 3.2 is one hypothesis" + tail, False),
]:
    rattempt(C, label, R, ok, text=t)
