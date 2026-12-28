import sys, time
sys.path.insert(0,'.')
from tests import rules_harness as h, recipes
from tests.case_data import file_set
for seed in (44,1,2):
    t=time.time()
    fx = h._run(recipes.Data(files=file_set("A", seed)))
    print(seed, round(time.time()-t,1), [(g.ev, g.name, g.state[:45], [ (r.ev,r.fit.state) for r in g.rivals]) for g in fx.gates.events if g.ev=='ev5'], fx.gates.range.position, fx.gates.range.n)
    print('   unread', [g.unread for g in fx.gates.events if g.ev=='ev5'])
