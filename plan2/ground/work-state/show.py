import json,sys
W='/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground/work-state/'
src=sys.argv[1]
d={m['path'].split('analyst_iv_diagnose/')[-1] if 'analyst_iv_diagnose/' in m['path'] else m['path']:m for m in json.load(open(W+src))}
for name in sys.argv[2:]:
    m=d[name]
    print('=====',name,m['lines'],'lines')
    for p in m['public']:
        if p['kind']=='function': print('  def',p['name'],p['sig'],':',p['line'])
        elif p['kind']=='constant': print('  const',p['name'],(': '+p['annotation']) if p['annotation'] else '','=',p['value'][:140],':',p['line'])
        elif p['kind']=='type_alias': print('  type',p['name'],p['value'])
        else:
            print('  class',p['name'],p['bases'],p['decorators'],':',p['line'])
            for f in p['fields']: print('     f',f)
            for me in p['methods']: print('     m',me['name'],me['sig'],me['decorators'] or '')
            for me in p['members']: print('     member',me)
