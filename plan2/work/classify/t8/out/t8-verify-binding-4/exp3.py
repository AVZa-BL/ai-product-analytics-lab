import sys; sys.path.insert(0, ".")
from analyst_iv_diagnose.draft import DraftReport
from analyst_iv_diagnose.verify_binding import check_binding
from tests.rules_harness import fixture
from tests.test_event_frames import FILTER, filter_frame, ledger, sentence
held = ledger()
firsts = [e.id for e in held if "first_day_below_base" in e.location and "installs" in e.location]
print("firsts", [(e.id, e.location) for e in held if "first_day" in e.location])
held = held.withhold([e.id for e in held if e.location.endswith('seg="platform=iOS"|stat="first_day_below_base"')])
rep = DraftReport(sentences=(sentence(f"iOS 3.4 {filter_frame()}.", FILTER, held),))
print([p.message for p in check_binding(rep, held, fixture("case").closed) if p.code == "D13"])
