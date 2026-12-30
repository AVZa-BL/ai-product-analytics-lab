from probe import *
import sys
which = sys.argv[1:] or ["rev", "shift", "age", "seg", "enum", "neg"]
BL = (("single", " "), ("double", "  "), ("newline", "\n"), ("nbsp", "\u00a0"), ("thin", "\u2009"), ("tab", "\t"))
if "rev" in which:
    t8 = base("retention_words:8:")
    print(t8["text"], t8["cites"], t8["why"])
    for verb in ("rose", "fell"):
        for name, sep in BL:
            go(f"rev {verb} {name}", t8["text"].replace("rose in both platforms", f"{verb} in both{sep}platforms"), t8)
if "shift" in which:
    t6 = base("retention_words:6:")
    print(t6["cites"], t6["why"])
    for name, sep in BL:
        go(f"shifted{name}", f"The audience shifted{sep}toward iOS: its share of installs fell from 61.7% to 45.6% at D1.", t6)
    go("shifted towards", "Installs shifted towards iOS: its share of installs fell from 61.7% to 45.6%.", t6)
if "age" in which:
    t45 = base("retention_words:45:")
    print(t45["cites"], t45["why"])
    B = "D1 retention of installs fell 2.08 pp between the two windows; %s retention fell more."
    for w in ["D7", "d7", "Wk1", "W4", "w4", "WK2", "seventh-day", "day-two", "long-term", "\uff24\uff17", "D\u0667", "\u04147", "7-day", "30-day", "d1"]:
        go(f"age {w!r}", B % w, t45)
    go("only d1", "d1 retention of installs fell 2.08 pp between the two windows.", t45)
    go("only W1", "W1 retention of installs fell 2.08 pp between the two windows.", t45)
    go("D1 plain", "D1 retention of installs fell 2.08 pp between the two windows.", t45)
if "seg" in which:
    cites = ['movement|metric="Daily active players"|win="W1"|seg="all"|stat="change_pct"']
    for name in ["Android", "android", "ANDROID", "An\u200bdroid", "An\u00addroid", "\u0391ndroid", "Andr\u043eid", "iOS", "ios", "IOS", "i\u200bOS", "\u0456OS", "US", "U\u200bS", "us", "the United States", "row", "ROW"]:
        go(f"seg {name!r}", f"Daily active players on {name} fell 7.99%.", where_row("", cites, "all"))
if "enum" in which:
    t5 = base("binding:5:")
    print(t5["cites"])
    for noun in ["platform", "platforms", "Platform", "country", "device", "metric", "player", "day", "customer segment"]:
        go(f"enum {noun!r}", f"iOS is the only {noun} that fell.", t5)
if "neg" in which:
    cites = [split("own_change_pct", "platform=iOS", DAU)]
    for lab, t in [("control", "iOS fell 12.07%."), ("non-iOS", "Non-iOS fell 12.07%."), ("Everything but", "Everything but iOS fell 12.07%."), ("except", "Everything except iOS fell 12.07%."), ("platforms but", "All platforms but iOS fell 12.07%."), ("other than", "Other than iOS fell 12.07%."), ("other-than-iOS", "Other-than-iOS fell 12.07%."), ("excluding", "The total excluding iOS fell 12.07%."), ("minus", "The total minus iOS fell 12.07%."), ("not iOS", "Players not iOS fell 12.07%."), ("without", "The total without iOS fell 12.07%."), ("apart from", "The total apart from iOS fell 12.07%."), ("Android named", "iOS fell 12.07%; Android did not.")]:
        go(f"neg {lab}", t, where_row(t, cites, "platform=iOS"))
