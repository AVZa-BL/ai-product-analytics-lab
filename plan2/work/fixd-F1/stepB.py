import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixd-F1/tools")
from cut import cut
S = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/"
cut(S + "src/analyst_iv_diagnose/hypotheses.py", '''FIT_STATES: Final[tuple[FitState, ...]] = (
    "fits",
    "same sign, size not read",
    "does_not_fit",
    "cannot_say",
)
''')
t = S + "tests/test_hypotheses.py"
cut(t, "    FIT_STATES,\n")
cut(t, '''        pytest.param(
            FIT_STATES,
            ("fits", "same sign, size not read", "does_not_fit", "cannot_say"),
            id="fit-states",
        ),
''')
