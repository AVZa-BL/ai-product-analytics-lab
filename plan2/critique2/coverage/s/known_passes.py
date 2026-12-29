import sys
sys.path.insert(0, "../s")
from probe import *
from analyst_iv_diagnose.locations import make
mv = lambda stat: make("movement", metric=M, win="W1", seg="all", stat=stat)
rg = lambda stat, seg="all", win="W1": make("range", metric=M, win=win, seg=seg, stat=stat)
cases = {
 "PT6": dict(section="where", segment="platform=iOS", text="iOS daily active players fell 12.07%, the week the app changed.", cites=[split("own_change_pct")]),
 "PT6b": dict(section="where", segment="platform=iOS", text="iOS daily active players fell 12.07%, in the same week as the iOS change.", cites=[split("own_change_pct")]),
 "CN2": dict(section="what_moved", text="Two windows were compared: base 2026-11-16..2026-11-22 and current 2026-11-23..2026-11-29.", cites=[make("window", win="W1", stat="dates")]),
 "RG6": dict(section="range", text="A fall of this size has not happened in the 12 earlier changes.", cites=[rg("n"), rg("current"), make("looks", stat="m")]),
 "RG11": dict(section="range", text="The fall of -7.99% is the first of its kind among the 12 earlier changes.", cites=[rg("n"), rg("current"), make("looks", stat="m")]),
 "RG13": dict(section="range", text="The fall of -7.99% stands apart from the 12 earlier changes.", cites=[rg("n"), rg("current"), make("looks", stat="m")]),
 "RG13b": dict(section="range", text="The fall of -7.99% is out of line with the 12 earlier changes.", cites=[rg("n"), rg("current"), make("looks", stat="m")]),
 "RG13c": dict(section="range", text="The fall of -7.99% sits at the extreme of the 12 earlier changes.", cites=[rg("n"), rg("current"), make("looks", stat="m")]),
 "EQ13": dict(section="where", segment="platform=Android", text="Android rose 2.08%, so Android is not part of the story.", cites=[split("own_change_pct", seg="platform=Android")]),
 "EQ13b": dict(section="where", segment="platform=Android", text="Android rose 2.08%, which is ordinary.", cites=[split("own_change_pct", seg="platform=Android")]),
 "EQ13c": dict(section="where", segment="platform=Android", text="Android rose 2.08%, in line with earlier weeks.", cites=[split("own_change_pct", seg="platform=Android")]),
 "AB1": dict(section="coincides", kind="coincides", segment="platform=iOS", text="The log holds nothing on 2026-11-23, the onset of iOS daily active players.", cites=[make("range", metric=M, win="W1", seg="platform=iOS", stat="onset"), make("coverage", stat="caveat")]),
 "AB1b": dict(section="coincides", kind="coincides", segment="platform=iOS", text="Nothing is logged on 2026-11-23, the onset of iOS daily active players.", cites=[make("range", metric=M, win="W1", seg="platform=iOS", stat="onset"), make("coverage", stat="caveat")]),
}
for name, kw in cases.items():
    try:
        print(name, probe(**kw))
    except Exception as e:
        print(name, "ERROR", repr(e)[:200])
