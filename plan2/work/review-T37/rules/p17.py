from probe import *
import json
TOT = [0, 0]
def S(label, want, text, cites, fx="case", **f):
    ok, out = show(label, want, text, cites, fx, **f)
    TOT[0] += 1; TOT[1] += (not ok)
M = dict(metric=D1, age="1", segment="all", windows="W1")
CH = [mov("change_pp"), DEF()]
# wrong age written while D1 declared and cited (case: ages=(1,)), and in the multi-age fixture
for fx in ("case", "multi"):
    S(f"wrongage-D7-{fx}", "fail", "D7 retention of installs fell 2.08 pp between the two windows.", CH, fx, **M)
    S(f"wrongage-D30-{fx}", "fail", "D30 retention of installs fell 2.08 pp between the two windows.", CH, fx, **M)
    S(f"wrongage-D1-{fx}", "pass", "D1 retention of installs fell 2.08 pp between the two windows.", CH, fx, **M)
    S(f"noage-{fx}", "fail", "Retention of installs fell 2.08 pp between the two windows.", CH, fx, **M)
    S(f"noage-the-metric-{fx}", "fail", "The retention of installs fell 2.08 pp between the two windows.", CH, fx, **M)
    S(f"age-in-word-{fx}", "fail", "Next-day retention of installs fell 2.08 pp between the two windows.", CH, fx, **M)
# age-7 sentence in multi: cites age 7 entries
M7 = dict(metric=D1, age="7", segment="all", windows="W1")
S("multi-age7-def-only-D1-text", "fail", "D1 retention of installs of 2026-11-23 to 2026-11-29 was 35.41%.", [mov("current"), DEF(), ], "multi", **M)
D7DEF = ret("definition", age="7")
S("multi-age7-writes-D1", "fail", "D1 retention of installs was observed for the cohort sizes of 4,411.", [D7DEF, ret("cohort_size_current", age="7")], "multi", **M7)
S("multi-age7-writes-D7", "pass", "D7 retention of installs was not yet observable for the cohort of 4,411 installs.", [D7DEF, ret("cohort_size_current", age="7")], "multi", **M7)
S("multi-age7-writes-no-age", "fail", "Retention of installs was not yet observable for the cohort of 4,411 installs.", [D7DEF, ret("cohort_size_current", age="7")], "multi", **M7)
# the rate of a different age cited in same sentence
S("two-ages-cited", "fail", "D1 retention of installs fell 2.08 pp, as D7 retention was not yet observable.", [mov("change_pp"), DEF(), D7DEF], "multi", **M)

# lifecycle/retention words in a retention sentence (no lifecycle cited)
for w, t in [("hazard", "The hazard of D1 retention of installs fell 2.08 pp between the two windows."),
             ("survival", "Survival of installs, D1 retention of installs, fell 2.08 pp between the two windows."),
             ("lifetime", "D1 retention of installs fell 2.08 pp between the two windows, so lifetime fell."),
             ("quit", "D1 retention of installs fell 2.08 pp between the two windows as more installs quit."),
             ("left the game", "D1 retention of installs fell 2.08 pp between the two windows because more installs left the game."),
             ("players left", "D1 retention of installs fell 2.08 pp between the two windows; more players left."),
             ("abandoned", "D1 retention of installs fell 2.08 pp between the two windows; more installs abandoned the game."),
             ("lost for good", "D1 retention of installs fell 2.08 pp between the two windows; the lost installs are lost for good."),
             ("final", "D1 retention of installs fell 2.08 pp between the two windows; the figure is final."),
             ("settled", "D1 retention of installs fell 2.08 pp between the two windows and has settled."),
             ("individual", "D1 retention of installs fell 2.08 pp between the two windows for individual players."),
             ("churn", "D1 retention of installs fell 2.08 pp between the two windows because of churn."),
             ("churn faster", "D1 retention of installs fell 2.08 pp between the two windows as installs churn faster.")]:
    S(f"retword-{w}", "fail", t, CH, **M)
# hypothesis-only forms
R = dict(section="reasons", kind="hypothesis", metric=D1, windows="W1", segment="all", event="none", age="1", cause_kind="release_content", predicts="rate_moves_with_movement", check="read_source release_notes")
S("hyp-cohortq", "pass", "A change in cohort quality is one hypothesis for the change of -2.08 pp in D1 retention of installs.", CH, "ratio", **R)
S("hyp-hitev", "pass", "That the release hit everyone is one hypothesis for the change of -2.08 pp in D1 retention of installs.", CH, "ratio", **R)
S("desc-cohortq", "fail", "A change in cohort quality is behind the change of -2.08 pp in D1 retention of installs.", CH, "case", **M)
S("desc-cohortq2", "fail", "Cohort quality fell: D1 retention of installs fell 2.08 pp.", CH, "case", **M)
S("desc-hitev", "fail", "The release hit everyone: D1 retention of installs fell 2.08 pp.", CH, "case", **M)
S("desc-hitev-case", "fail", "The Release Hit Everyone and D1 retention of installs fell 2.08 pp.", CH, "case", **M)
S("hyp-cohortq-hyphen", "pass", "A change in cohort-quality is one hypothesis for the change of -2.08 pp in D1 retention of installs.", CH, "ratio", **R)
S("hyp-cohortq-acts", "fail", "Cohort quality fell.", CH, "case", section="recommendations", kind="describes", metric=D1, windows="W1", segment="all", age="1")
# hypothesis-only forms in `accounts`/`coincides` kinds
S("coin-cohortq", "fail", "Cohort quality is dated 2026-11-19.", [L("event", ev="ev5", stat="description")], "case", section="coincides", kind="coincides", metric="none", event="ev5", segment=IOS)
print(TOT)
