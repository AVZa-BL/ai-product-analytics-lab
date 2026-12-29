import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixd-F1/tools")
from cut import cut
S = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/"
cut(S + "src/analyst_iv_diagnose/computed_table.py", '''def label_of(location: str, *, windows: Windows) -> str:
    """The label: metric, segment, window in words, age, event and stat with its unit.

    The words of a window are the same for every pair of dates, so `windows` is not read."""
''', '''def label_of(location: str) -> str:
    """The label: metric, segment, window in words, age, event and stat with its unit."""
''')
t = S + "tests/test_computed_table.py"
cut(t, '''def test_the_label_lists_the_parts_of_the_location_in_order(windows, location, label):
    assert label_of(location, windows=windows) == label
''', '''def test_the_label_lists_the_parts_of_the_location_in_order(location, label):
    assert label_of(location) == label
''')
cut(t, "def test_the_case_ledger_has_its_families_in_order_and_every_location_once(case_facts, windows):",
       "def test_the_case_ledger_has_its_families_in_order_and_every_location_once(case_facts):")
cut(t, "        assert fact.label == label_of(fact.location, windows=windows)\n", "        assert fact.label == label_of(fact.location)\n")
cut(S + "tests/recipes.py", "                label=label_of(put.location, windows=windows),\n", "                label=label_of(put.location),\n")
