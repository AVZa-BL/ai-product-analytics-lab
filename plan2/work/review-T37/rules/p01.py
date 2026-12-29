from probe import *
M = dict(metric=D1, age="1", segment="all")
cites = [mov("change_pp"), DEF()]
show("base pass", "pass", "D1 retention of installs fell 2.08 pp between the two windows.", cites, **M)
# age forms
for i, (t, want) in enumerate([
    ("D1 retention of installs fell 2.08 pp between the two windows.", "pass"),
    ("1-day retention of installs fell 2.08 pp between the two windows.", "fail"),
    ("1 day retention of installs fell 2.08 pp between the two windows.", "fail"),
    ("Day 1 retention of installs fell 2.08 pp between the two windows.", "fail"),
    ("Day-1 retention of installs fell 2.08 pp between the two windows.", "fail"),
    ("D 1 retention of installs fell 2.08 pp between the two windows.", "fail"),
    ("d1 retention of installs fell 2.08 pp between the two windows.", "fail"),
    ("D-1 retention of installs fell 2.08 pp between the two windows.", "fail"),
    ("Retention of installs on day one fell 2.08 pp between the two windows.", "fail"),
    ("Next-day retention of installs fell 2.08 pp between the two windows.", "fail"),
    ("One-day retention of installs fell 2.08 pp between the two windows.", "fail"),
    ("D7 retention of installs fell 2.08 pp between the two windows.", "fail"),
    ("D1 retention and D7 retention of installs fell 2.08 pp between the two windows.", "fail"),
    ("Retention of installs fell 2.08 pp between the two windows.", "fail"),
    ("D1 retention of installs fell 2.08 pp between the two windows (D1).", "pass"),
    ("W1 retention of installs fell 2.08 pp between the two windows.", "fail"),
    ("D1 retention fell 2.08 pp between the two windows.", "pass"),
    ("D1 retention of players fell 2.08 pp between the two windows.", "pass"),
]):
    show(f"age{i}", want, t, cites, **M)
# no definition
show("nodef", "fail", "D1 retention of installs fell 2.08 pp between the two windows.", [mov("change_pp")], **M)
# age not declared
show("noage", "fail", "D1 retention of installs fell 2.08 pp between the two windows.", cites, metric=D1, age="none", segment="all")
