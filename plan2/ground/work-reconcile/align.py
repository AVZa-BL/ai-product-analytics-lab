import json, collections
D='/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground/oracle-reuse/data/'
A=json.load(open(D+'examples.A.json')); B=json.load(open(D+'examples.B.json'))
# B pointer records: notation_cites starts with 'as D' / 'the last Fail'
def is_ptr(r):
    nc=r['notation_cites']
    return len(nc)==1 and (nc[0].startswith('as D') or nc[0].startswith('the last Fail of D13'))
Bp=[r for r in B if is_ptr(r)]
Bn=[r for r in B if not is_ptr(r)]
def keyed(L):
    cnt=collections.Counter(); out={}
    for r in L:
        k=(r['line'], 'P' if r['ok'] else 'F'); cnt[k]+=1
        out[(k[0],k[1],cnt[k])]=r
    return out
KA=keyed(A); KB=keyed(Bn)
if __name__=='__main__':
    print(len(Bp),len(Bn),len(KA),len(KB))
    print(sorted(set(KA)-set(KB)), sorted(set(KB)-set(KA)))
    print(sorted((r['line'],r['ok'],r['cell']) for r in Bp))
