import re, json
def balanced(s, start):
    """index after the paren group opening at s[start]=='(' ; ignore backtick spans"""
    depth=0; tick=False; i=start
    while i<len(s):
        ch=s[i]
        if ch=='`': tick=not tick
        elif not tick:
            if ch=='(': depth+=1
            elif ch==')':
                depth-=1
                if depth==0: return i+1
        i+=1
    raise ValueError(s)
def parse_printed(raw):
    assert raw.startswith('“')
    j=raw.index('” (')
    text=raw[1:j]
    end=balanced(raw,j+2)
    bracket=raw[j+3:end-1]
    rest=raw[end:].strip()
    why=''
    if rest:
        assert rest.startswith('— '),rest
        why=rest[2:]
    return text,bracket,why
if __name__=='__main__':
    I=json.load(open('items.json'))
    n=0
    for i in I:
        if i['raw'].startswith('“'):
            t,b,w=parse_printed(i['raw']); n+=1
            i['text'],i['bracket'],i['why']=t,b,w
    print(n)
    json.dump(I,open('items.json','w'),ensure_ascii=False,indent=1)
