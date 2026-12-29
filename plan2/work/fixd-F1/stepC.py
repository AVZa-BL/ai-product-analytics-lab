import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixd-F1/tools")
from cut import cut
S = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/"
src = S + "src/analyst_iv_diagnose/verify_binding.py"
cut(src, '''# The typed fields each kind may fill; every other restricted field must be `none`.
KIND_RULES: Final[Mapping[Kind, tuple[str, ...]]] = {
    "describes": (
        "check",
        "action",
    ),  # check only `split_by <dimension>`; action in recommendations
    "accounts": (),
    "coincides": (),
    "hypothesis": ("cause_kind", "predicts", "check", "expect", "action"),
    "acts": ("cause_kind", "action"),  # action product_action only
}

''')
cut(src, "    Kind,\n")
