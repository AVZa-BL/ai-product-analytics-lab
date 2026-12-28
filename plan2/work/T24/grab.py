import re, sys
P='/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2'
def grab(sec, path, out):
    lines=open(f'{P}/sections/{sec}.md').read().split('\n')
    i=lines.index(f'<!-- file: {path} -->')
    fence=lines[i+1]
    m=re.match(r'^(`{3,})', fence); n=len(m.group(1))
    j=i+2
    body=[]
    while not (lines[j].startswith('`'*n) and lines[j].strip()=='`'*n):
        body.append(lines[j]); j+=1
    open(out,'w').write('\n'.join(body)+'\n')
base='analyst-iv-diagnose/'
grab('T14', base+'src/analyst_iv_diagnose/report.py', P+'/work/T24/prev/report.py')
grab('T14', base+'src/analyst_iv_diagnose/tables.py', P+'/work/T24/prev/tables.py')
grab('T09', base+'tests/test_report.py', P+'/work/T24/prev/test_report.py')
