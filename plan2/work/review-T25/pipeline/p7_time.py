import time, json
from lib import *
from tests.test_end_to_end import answer_text, saved
from analyst_iv_diagnose.draft import parse_report
from analyst_iv_diagnose.verify import verify
run_ = case_run()
rep = parse_report(answer_text("clean"), run_.closed)
t=time.time(); 
for _ in range(5): verify(rep, run_.ledger, run_.gates, run_.closed)
print("verify 14 sentences: %.3f s each" % ((time.time()-t)/5))
# 51 sentences: repeat sentences across sections up to the caps
base = saved("clean")["draft"][0]["sentences"]
from analyst_iv_diagnose.parameters import MAX_SENTENCES
print(MAX_SENTENCES)
