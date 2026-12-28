import sys, time, datetime as dt
sys.path.insert(0, '.')
from common import *
D = dt.date.fromisoformat
H = "start,end,kind,scope,rollout_share,text\n"
for n, width in ((30, 20), (31, 20), (30, 3000), (30, 20000)):
    rows = ''.join(f"{(D('2026-11-01') + dt.timedelta(days=i % 28)).isoformat()},,release,platform={'iOS' if i % 2 else 'Android'},,V{i}: " + 'x' * width + "\n" for i in range(n))
    paths = variant(f'big{n}_{width}', changelog=H + rows)
    t = time.time()
    code, err, md, js = run(f'big{n}_{width}', paths, 'header', 'brief', 'breakdown', 'changelog')
    print(n, width, 'exit', code, round(time.time() - t, 1), 's |', err.strip()[:230].replace(str(RUNS), '<runs>'), '| md bytes', len(md), 'json bytes', len(js))
