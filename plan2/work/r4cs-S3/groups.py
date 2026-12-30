import importlib.util, sys
from pathlib import Path
P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
spec = importlib.util.spec_from_file_location("ch", P / "tools/check_headers.py")
ch = importlib.util.module_from_spec(spec); spec.loader.exec_module(ch)
SB = P / "sandbox2/analyst-iv-diagnose/src/analyst_iv_diagnose"
heavy = ch.definitions((P / "work/r4cs-S3/heavy_report.py").read_text())
mine = ch.definitions((SB / "report.py").read_text())
tables = ch.definitions((SB / "tables.py").read_text())
adapted_orig = {"_code", "_not_supported"}  # tables.py: code_span (was _code), not_supported (was _not_supported)
gone = [n for n in heavy if n not in mine]
ten = [n for n in gone if n in tables or n in adapted_orig]
GROUPS = {
 "readout of an A/B test": "_verdict _review_words _effect_notes _amount _primary_metric _p_value _ship_line _ship_basis _SHIP_VALUES _SHIP_VALUES_NOTE _caution_list _allow_list_note _population_notes _stopping_rule_notes _VERDICT _VERDICT_SECTION _FINDING_LINE _referee_json _registered _source _is_counts _no_verdict _NO_VERDICT PLAYER_LEVEL_CHECKS _counts_json _rate_json".split(),
 "texts of What this does not tell you": "CAVEAT_TEXT REFEREE_LIMITS _VERIFIER_LIMITS _limits".split(),
 "figure-aware cut": "_around _held _passages".split(),
 "hidden while withheld": "_hidden _prefix _digest NOT_AN_ID".split(),
 "empty-section lines, file names, class": "NO_RECOMMENDATION _NONE_KEPT _NONE_DRAFTED MARKDOWN_NAME JSON_NAME Readout".split(),
}
flat = [n for g in GROUPS.values() for n in g]
rest = [n for n in gone if n not in ten]
print("gone", len(gone), "ten", len(ten), sorted(ten), "rest", len(rest))
assert len(flat) == len(set(flat)), "a name in two groups"
assert set(flat) == set(rest), (set(flat) ^ set(rest))
for k, v in GROUPS.items():
    print(len(v), k)
