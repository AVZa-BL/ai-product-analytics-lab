import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixd-F1/tools")
from cut import cut
S = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/"
src = S + "src/analyst_iv_diagnose/gates.py"
cut(src, '''# The seven conditions of the gate, in order; the line printed for an event adds its readings.
CONDITION_TEXTS: Final[tuple[str, ...]] = (
    "No data check failed (a not_checkable one is named in the sentence, cited through "
    "`gate.unread`)",
    "The move is outside the usual range with the history an action needs",
    "The split concentrates in the event's scope",
    "The event precedes the onset within L days and the onset is located",
    "The overlapping events are stated, the coverage caveat is printed and, when the rival "
    "fits, the installs are stated",
    "None of the fits of every `predicts` that the event's cause kind allows is `does_not_fit`; "
    "each `cannot_say` but `none` is named in the sentence by its unread phrase",
    "No rival has a distinguishing prediction whose fit is not `does_not_fit`, unless an "
    "`investigate` sentence for that rival comes earlier in the report",
)
''')
t = S + "tests/test_gate_states.py"
cut(t, "    CONDITION_TEXTS,\n")
cut(t, "    assert len(CONDITION_TEXTS) == 7\n")
