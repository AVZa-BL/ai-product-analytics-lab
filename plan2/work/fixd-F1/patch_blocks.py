import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixd-F1/tools")
import secpatch as sp

S = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sections/"
SRC = "src/analyst_iv_diagnose/"

FIT = '''FIT_STATES: Final[tuple[FitState, ...]] = (
    "fits",
    "same sign, size not read",
    "does_not_fit",
    "cannot_say",
)
'''
KIND = '''# The typed fields each kind may fill; every other restricted field must be `none`.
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

'''
COND = '''# The seven conditions of the gate, in order; the line printed for an event adds its readings.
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
'''
LABEL = '''def label_of(location: str, *, windows: Windows) -> str:
    """The label: metric, segment, window in words, age, event and stat with its unit.

    The words of a window are the same for every pair of dates, so `windows` is not read."""
'''
LABEL_NEW = '''def label_of(location: str) -> str:
    """The label: metric, segment, window in words, age, event and stat with its unit."""
'''

# periods and its test: T04 is the only quote
for rel in (SRC + "periods.py", "tests/test_periods.py"):
    sp.from_sandbox(S + "T04.md", rel)

# FIT_STATES: every quote of hypotheses.py (T15 era, T28, T32; T35 is the last)
for sec in ("T15", "T28", "T32"):
    sp.cut_block(S + sec + ".md", SRC + "hypotheses.py", FIT)
sp.from_sandbox(S + "T35.md", SRC + "hypotheses.py")
sp.from_sandbox(S + "T15.md", "tests/test_hypotheses.py")

# KIND_RULES: every quote of verify_binding.py (T22, T30; T36 is the last)
for sec in ("T22", "T30"):
    sp.cut_block(S + sec + ".md", SRC + "verify_binding.py", KIND)
    sp.cut_block(S + sec + ".md", SRC + "verify_binding.py", "    Kind,\n")
sp.from_sandbox(S + "T36.md", SRC + "verify_binding.py")

# _empty: the last class that used it is filled in T36
sp.from_sandbox(S + "T36.md", SRC + "verify_claims.py")

# CONDITION_TEXTS: every quote of gates.py that holds it (T28, T32, T34; T35 is the last)
for sec in ("T28", "T32", "T34"):
    sp.cut_block(S + sec + ".md", SRC + "gates.py", COND)
sp.from_sandbox(S + "T35.md", SRC + "gates.py")
sp.from_sandbox(S + "T28.md", "tests/test_gate_states.py")

# label_of: every quote of computed_table.py (T07 ... T27, T32; T34 is the last), its tests and recipes
for sec in ("T07", "T12", "T14", "T17", "T27", "T32"):
    sp.cut_block(S + sec + ".md", SRC + "computed_table.py", LABEL, LABEL_NEW)
sp.from_sandbox(S + "T34.md", SRC + "computed_table.py")
sp.from_sandbox(S + "T34.md", "tests/test_computed_table.py")
t07 = S + "T07.md"
sp.cut_block(t07, "tests/test_computed_table.py",
             "def test_the_label_lists_the_parts_of_the_location_in_order(windows, location, label):\n    assert label_of(location, windows=windows) == label\n",
             "def test_the_label_lists_the_parts_of_the_location_in_order(location, label):\n    assert label_of(location) == label\n")
sp.cut_block(t07, "tests/test_computed_table.py",
             "def test_the_case_ledger_has_its_families_in_order_and_every_location_once(case_facts, windows):",
             "def test_the_case_ledger_has_its_families_in_order_and_every_location_once(case_facts):")
sp.cut_block(t07, "tests/test_computed_table.py",
             "        assert fact.label == label_of(fact.location, windows=windows)\n",
             "        assert fact.label == label_of(fact.location)\n")
sp.cut_block(S + "T18.md", "tests/recipes.py", "                label=label_of(put.location, windows=windows),\n", "                label=label_of(put.location),\n")
sp.from_sandbox(S + "T36.md", "tests/recipes.py")
print("done")
