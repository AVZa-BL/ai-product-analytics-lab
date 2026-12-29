import json, re
P='/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/'
def t33():
    m=json.load(open(P+'T33/mutations.in.json'))
    out=[]
    for i,x in enumerate(m):
        f={'cohorts':'cohorts.py','retention':'readers/retention.py'}[x['file']]
        out.append(dict(id=f'T33-{i}',file=f,old=x['old'],new=x['new'],change=x['change'],tests=['tests/test_cohorts.py','tests/test_retention_reader.py']))
    return out
def t34():
    m=json.load(open('/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/tests/muts.json'))['T34']
    return [dict(id='T34-'+a,file=b,old=c,new=d,change=e,tests=['tests/test_retention_pipeline.py','tests/test_rules.py']) for a,b,c,d,e in m]
def t35():
    src=open(P+'T35/mutate.py').read()
    start=src.index('H, G, D = ')
    end=src.index('\ndef run(')
    ns={}
    exec(src[start:end],ns)
    return [dict(id=f'T35-{i}',file=f,old=o,new=n,change=c,tests=['tests/test_gate_states_retention.py','tests/test_gate_seeds_retention.py']) for i,(f,o,n,c) in enumerate(ns['MUTATIONS'])]
def t36():
    src=open(P+'T36/mut.py').read()
    end=src.index('\ndef run(')
    ns={'Path':__import__('pathlib').Path,'json':json}
    pre=src[:end]
    pre=pre.replace('import json\n','import json\n',1)
    exec(pre,ns)
    out=[]
    for i,m in enumerate(ns['M']):
        out.append(dict(id=f'T36-{i}',file=m['file'],edits=m['edits'],change=m['change'],tests=m['tests']))
    return out
if __name__=='__main__':
    for f in (t33,t34,t35,t36):
        r=f(); print(f.__name__,len(r))
