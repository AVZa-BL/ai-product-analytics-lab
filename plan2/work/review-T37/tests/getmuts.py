import ast, json, sys
P='/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/'
out={}
for t,fn in (('T34','T34/mut.py'),('T35','T35/mutate.py'),('T36','T36/mut.py')):
    tree=ast.parse(open(P+fn).read())
    for node in ast.walk(tree):
        if isinstance(node,(ast.Assign,ast.AnnAssign)):
            tg=node.targets[0] if isinstance(node,ast.Assign) else node.target
            if isinstance(tg,ast.Name) and tg.id=='MUTATIONS':
                try:
                    v=ast.literal_eval(node.value)
                    out[t]=v
                except Exception as e:
                    print(t,'ERR',e)
for t,v in out.items(): print(t,len(v),v[0][:2] if isinstance(v[0],(tuple,list)) else list(v[0])[:3])
json.dump(out,open(P+'review-T37/tests/muts.json','w'))
