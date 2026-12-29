import cProfile, pstats, time
from h import *
from p13 import gen
import sys
n = int(sys.argv[1])
d = setup(retention=gen(n))
t = time.time()
pr = cProfile.Profile(); pr.enable()
try:
    pre = __import__("analyst_iv_diagnose.diagnose", fromlist=["prepare"]).prepare(req(paths(d)))
finally:
    pr.disable()
print("%.1fs" % (time.time()-t))
pstats.Stats(pr).sort_stats("cumulative").print_stats(14)
