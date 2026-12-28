import sys
sys.path.insert(0, ".")
import tests.test_end_to_end as t
from analyst_iv_diagnose.diagnose import prepare, run_diagnosis
import pytest
mp = pytest.MonkeyPatch()
orig = t.run_diagnosis
def spy(request, proposer):
    r = orig(request, proposer)
    for d in r.diagnosis.dropped:
        print("DROPPED", d.sentence.id, [p.line() for p in d.problems])
    return r
t.run_diagnosis = spy
try:
    t.test_a_kept_free_text_action_carries_its_notice_and_a_text_without_it_is_not_written(mp)
except AssertionError as e:
    print("assert failed")
