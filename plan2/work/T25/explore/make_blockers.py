import sys
from make_replays import *

IOS = "iOS fell 12.07%."
moved = CLEAN[3]
conclusion = CLEAN[11]
fell = s("where", "describes", IOS, [split("platform","platform=iOS","own_change_pct")], segment="platform=iOS")
wrong = dict(fell, text="iOS fell 12.70%.")
causal = s("where", "describes", "The new tutorial made players leave iOS.", [split("platform","platform=iOS","own_change_pct")], segment="platform=iOS")
first = [moved, wrong, causal, conclusion]
second = [moved, fell, causal, conclusion]
if __name__ == "__main__":
    out = sys.argv[1]
    open(out, "w").write(dump({"mapping": [MAPPING], "draft": [{"sentences": first}, {"sentences": second}, {"sentences": second}]}))
