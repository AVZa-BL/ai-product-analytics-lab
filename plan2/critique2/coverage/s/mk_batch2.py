import json, re
SRC = "../copy/src/analyst_iv_diagnose/"
M = []
def add(name, file, old, new, what, count=1):
    M.append(dict(name=name, file=file, old=old, new=new, what=what, count=count, tests=None))
lines = open(SRC + "gates.py").read().split("\n")
# blocker raises removed (single-line append)
for n in (496, 498, 521, 525, 534, 545, 575, 577, 613, 615, 617, 619, 879, 887, 958, 965, 975, 977):
    line = lines[n - 1]
    m = re.search(r'_blocker\("(\w+)"', line)
    code = m.group(1)
    stripped = line.strip()
    assert stripped.startswith("found.append("), (n, stripped)
    add(f"B_{code}", "gates.py", stripped, "pass", f"9.5 blocker {code} never raised")
add("B_new_players_not_read", "gates.py", 'return [_blocker("new_players_not_read")] if unread else []', 'return []', "9.5 blocker new_players_not_read never raised")
add("B_time_of_year", "gates.py", '        _blocker("time_of_year"),\n', '', "9.5 blocker time_of_year always printed")
# parameters and caps
add("P_cites_cap", "verify_evidence.py", "if len(times) > MAX_CITES:", "if len(times) > MAX_CITES + 1:", "7.1 max_cites 16 (17 refused)")
add("P_text_cap_boundary", "verify_evidence.py", "    if len(sentence.text) <= cap:", "    if len(sentence.text) < cap:", "7.1 text at the cap passes")
add("P_change_log_max", "readers/changelog.py", "if len(table.rows) > CHANGE_LOG_MAX:", "if len(table.rows) > CHANGE_LOG_MAX + 1:", "3.6 30 events allowed, 31 refused")
add("P_funnel_steps_max", "decompose.py", "if len(steps) > FUNNEL_STEPS_MAX:", "if len(steps) > FUNNEL_STEPS_MAX + 1:", "5 funnel_steps_max 6")
add("P_f4_cap", "parameters.py", "TEXT_CHARS_F4: Final[int] = 500", "TEXT_CHARS_F4: Final[int] = 501", "7.1 500 cap")
M_json = json.dumps(M, indent=1)
open("batch2.json", "w").write(M_json)
print(len(M))
