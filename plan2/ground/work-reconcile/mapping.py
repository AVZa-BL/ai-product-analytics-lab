import json, collections
from align import *
I=json.load(open('items.json'))
byk=collections.defaultdict(list)
for i in I: byk[(i['line'],'P' if i['ok'] else 'F')].append(i)
def is_skip(i):
    r=i['raw']
    return r in ('see the rows',) or r.startswith('a renderer test') or r.startswith('the same text without the `reversal`') or r.startswith('as D') or r.startswith('the last Fail of D13')
mapping={}
for (line,pf),its in byk.items():
    n=0
    for i in its:
        if is_skip(i): continue
        n+=1; mapping[(line,pf,n)]=i
SEG={'iOS':'platform=iOS','Android':'platform=Android','US':'country=US','iOS;US':'platform=iOS;country=US','tier=2':'tier=2'}
