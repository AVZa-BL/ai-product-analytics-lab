import sys
sys.path.insert(0, '.')
from common import *
paths = variant('base')
code, err, md, js = run('A_nomodel', paths, 'header','brief','breakdown','changelog')
print('A exit', code); print(err)
print(md[:200])
import re
for t in ('Data checks','What coincides','Not shown'):
    print('#####', t); print(section(md,t))
code, err, md, js = run('B_nomodel', paths, 'header','brief','breakdown','changelog','retention','players')
print('B exit', code); print(err)
print([l for l in md.split('\n') if l.startswith('## ')])
