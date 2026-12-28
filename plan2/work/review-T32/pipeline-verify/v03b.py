from vcommon import *
import json
from analyst_iv_diagnose import computed_table as ct
ct._SHARES = ct._SHARES | {('lifecycle','new_change_pct')}   # in-process only: tests the suggested one-row fix
exec(open(HERE/'v03.py').read().split("paths = variant")[0].split("from vcommon import *")[1])
paths = variant('newprev0_fix', header=hdr, players=p)
code, err, md, js = run('newprev0_fix', paths, 'header','breakdown','changelog','players', flags=FL)
print('exit', code)
print('\n'.join(l for l in section(md,'Lifecycle').split('\n') if 'new change pct' in l))
for e in json.loads(js)['ledger']:
    if 'new_change_pct' in e['location']: print(e['id'], repr(e['text']), e['withheld'])
