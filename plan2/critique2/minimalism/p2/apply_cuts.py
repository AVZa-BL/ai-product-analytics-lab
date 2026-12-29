"""Delete events.evidence_level and gates.CONDITION_TEXTS, and the tests that only guard them."""
import sys
from pathlib import Path
root = Path(sys.argv[1])
p = root / 'src/analyst_iv_diagnose/events.py'; s = p.read_text()
a = s.index('def evidence_level'); b = s.index('def _meets'); p.write_text(s[:a] + s[b:])
p = root / 'tests/test_events.py'; s = p.read_text()
s = s.replace('    evidence_level,\n', '', 1)
a = s.index('    assert {r.ev: evidence_level(r) for r in case.relations} == {'); b = s.index('    }\n', a) + 6
s = s[:a] + s[b:]
a = s.index('@pytest.mark.parametrize(\n    ("in_window", "moved", "level"),')
end = '    assert evidence_level(found) == level\n'
b = s.index(end) + len(end)
p.write_text(s[:a].rstrip('\n') + '\n' + s[b:])
p = root / 'src/analyst_iv_diagnose/gates.py'; s = p.read_text()
a = s.index('# The seven conditions of the gate, in order; the line printed')
b = s.index('# The words of `gate.state` that no condition gives'); p.write_text(s[:a] + s[b:])
p = root / 'tests/test_gate_states.py'; s = p.read_text()
p.write_text(s.replace('    CONDITION_TEXTS,\n', '', 1).replace('    assert len(CONDITION_TEXTS) == 7\n', '', 1))
