import json,sys
G="/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground"
r=json.load(open(G+'/oracle-reuse/data/examples.json'))
items=json.load(open(G+'/work-verify/items.json'))
by={x['cell']:x for x in r if x['cell'] is not None}
for c in map(int,sys.argv[1:]):
    x=by[c]
    print("=== CELL",c,"line",x['line'],"row",x['row'])
    print("CONTRACT:", items[c-1]['text'])
    print("  id=%r ok=%r why=%r section=%r kind=%r metric=%r windows=%r segment=%r event=%r age=%r"%(x['id'],x['ok'],x['why'],x['section'],x['kind'],x['metric'],x['windows'],x['segment'],x['event'],x['age']))
    print("  cause_kind=%r predicts=%r check=%r action=%r expect=%r fixture=%r others=%r prior=%r repeat_of=%r"%(x['cause_kind'],x['predicts'],x['check'],x['action'],x['expect'],x['fixture'],x['others'],x['prior'],x['repeat_of']))
    print("  text:", x['text'])
    print("  notation_cites:", x['notation_cites'])
    print("  cites (%d):"%len(x['cites']))
    for q in x['cites']: print("     ",q)
    if x.get('cites_unresolved'): print("  cites_unresolved:", x['cites_unresolved'])
