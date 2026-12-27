"""Own parse of the bracket of a printed item (contract line 9 notation)."""
import re, json
SECTIONS={'premise','what_moved','range','where','coincides','reasons','conclusions','recommendations'}
KINDS={'describes','accounts','coincides','hypothesis','acts'}
ACTIONS={'provide_data','rerun_when_complete','fix_tracking','monitor','investigate','run_check','product_action'}
CAUSES={'release_content','acquisition','campaign','holiday','instrumentation','other_external'}
FIXTURES={'short','tiny','within','partial_failed','noretention','tier','daypair','retention6w','lean','ratio','weekcohorts','installs_up','installs_small','rise','campaign_logged'}
GROUPS={
 'EVC':['event.ev5','relation.in_window','coverage.caveat'],
 'F4C':['event.ev5','relation.lag_start','relation.in_window','coverage.events_listed','parameters.L','candidates.n_in_L','candidates.n_window_scope','candidates.n_days_at_least','candidates.n_days_checked','coverage.caveat'],
 'PA':['event.ev5','gate.state','gate.unread','relation.overlaps','relation.overlaps_in_scope','parameters.L','coverage.caveat','parameters.share_percent','parameters.duration_weeks'],
 'INST':['installs.change_pct','installs.days_below_base','installs.first_day_below_base','window.length_days'],
}
def split_top(s, sep=', '):
    out=[];cur='';depth=0;tick=False;i=0
    while i<len(s):
        if s[i]=='`': tick=not tick; cur+=s[i]; i+=1; continue
        if not tick:
            if s[i]=='(': depth+=1
            elif s[i]==')': depth-=1
            if depth==0 and s.startswith(sep,i):
                out.append(cur); cur=''; i+=len(sep); continue
        cur+=s[i]; i+=1
    out.append(cur)
    return out
def parse_bracket(b):
    """-> dict(head tokens classified, cites raw list, as_in text or None)"""
    if b.startswith('as in '): 
        return dict(as_in=b)
    head,_,cites=b.partition('; cites ')
    d=dict(section=None,kind='describes',w0=False,segment=None,event=None,cpc=None,action=None,fixture=None,after=[],raw_head=head)
    toks=split_top(head)
    after=False
    for t in toks:
        if t in SECTIONS and d['section'] is None: d['section']=t
        elif t in KINDS: d['kind']=t
        elif t=='W0': d['w0']=True
        elif t in CAUSES: d['cause_bare']=t
        elif re.fullmatch(r'ev\d+',t): d['event']=t
        elif '/' in t: d['cpc']=t
        elif t in ACTIONS: d['action']=t
        elif t in FIXTURES: d['fixture']=t
        elif t.startswith('after '): d['after'].append(t[6:]); after=True
        elif after and t in ('ACQ','CAMP','REL'): d['after'].append(t)
        else:
            assert d['segment'] is None,(t,b); d['segment']=t
    raw=[]
    for c in split_top(cites):
        c=c.strip()
        if c.startswith('`') and c.endswith('`'):
            raw+= [x.strip() for x in split_top(c[1:-1])]
        else: raw.append(c)
    d['cites_raw']=raw
    exp=[]
    for c in raw:
        if c in GROUPS: exp+=GROUPS[c]
        else: exp.append(c)
    d['cites_notation']=exp
    return d
if __name__=='__main__':
    I=json.load(open('items.json'))
    for i in I:
        if 'bracket' in i:
            p=parse_bracket(i['bracket']); i['p']=p
    json.dump(I,open('items.json','w'),ensure_ascii=False,indent=1)
    import collections
    c=collections.Counter()
    for i in I:
        if 'p' in i and 'section' in i['p']: c['full']+=1
        elif 'p' in i: c['as_in']+=1
    print(c)
