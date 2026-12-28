import sys
sys.path.insert(0, '.')
from common import *
hdr = open('case44/header.md').read() + 'headline: retention\n'
paths = variant('rethead', header=hdr)
for roles in (('header', 'brief'), ('header', 'brief', 'breakdown', 'changelog')):
    code, err, md, js = run('rethead', paths, *roles)
    print(roles, 'exit', code, '|', err.strip()[:300].replace(str(RUNS), '<runs>'))
