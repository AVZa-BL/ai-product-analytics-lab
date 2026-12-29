"""Reproducer: an `investigate` sentence discharges condition 7 whatever its text says (no shape check outside `reasons`),
and it can itself carry an act on acquisition, a claim that the reading was done, or a refusal to read.
Run with the sandbox venv python, PYTHONPATH=<copy>/src:<copy>, from <copy>."""
import sys; sys.path.insert(0, '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/gates')
from lib import *
fx = fixture("case")
F = " iOS installs fell 49.40% while iOS daily active players fell 12.07%."
for label, text in [
    ("control: Read the acquisition calendar for iOS:", "Read the acquisition calendar for iOS:" + F),
    ("Ignore the acquisition calendar for iOS:", "Ignore the acquisition calendar for iOS:" + F),
    ("Do not read the acquisition calendar for iOS:", "Do not read the acquisition calendar for iOS:" + F),
    ("The acquisition calendar for iOS was read:", "The acquisition calendar for iOS was read:" + F),
    ("Check iOS:", "Check iOS:" + F),
    ("Pause paid acquisition for iOS and read the acquisition calendar for iOS:", "Pause paid acquisition for iOS and read the acquisition calendar for iOS:" + F),
    ("Resume iOS paid acquisition and read the acquisition calendar for iOS:", "Resume iOS paid acquisition and read the acquisition calendar for iOS:" + F),
]:
    # condition 7 is discharged (and the product action is kept) by every one of them
    attempt("M discharge of condition 7", label, fx, [acq_investigate(text=text), holdout()], label.startswith("control"))
