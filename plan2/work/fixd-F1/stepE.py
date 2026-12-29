import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixd-F1/tools")
from cut import cut
S = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/"
src = S + "src/analyst_iv_diagnose/events.py"
cut(src, '''def evidence_level(relation: Relation) -> Literal[0, 1]:
    """1 when the onset is in the window and the scope moved, else 0."""
    return 1 if relation.in_window == "yes" and relation.scope_moved == "yes" else 0


''')
t = S + "tests/test_events.py"
cut(t, "    evidence_level,\n")
cut(t, '''    assert {r.ev: evidence_level(r) for r in case.relations} == {
        "ev1": 0,
        "ev2": 0,
        "ev3": 0,
        "ev4": 0,
        "ev5": 1,
        "ev6": 0,
    }
''')
cut(t, '''

@pytest.mark.parametrize(
    ("in_window", "moved", "level"),
    [("yes", "yes", 1), ("yes", "no", 0), ("yes", "cannot_say", 0), ("no", "yes", 0)],
)
def test_the_evidence_level_is_1_only_when_the_event_is_in_the_window_and_its_scope_moved(
    in_window, moved, level
):
    found = Relation(
        ev="ev1",
        series="all",
        onset_series="all",
        onset=onset("2026-11-25"),
        in_window=in_window,
        lag_start=0,
        lag_end=0,
        scope_share=F(1),
        scope_share_base=F(1),
        scope_moved=moved,
        overlaps=0,
        overlaps_in_scope=0,
        installs_lag=None,
    )
    assert evidence_level(found) == level
''')
