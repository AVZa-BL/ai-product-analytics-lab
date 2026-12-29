import os,re,sys,json
P2=os.environ['P2']; V=os.environ['V']
src=open(P2+'/assembly/installed/2026-12-03-analyst-iv-diagnose-replayable-plan.md',encoding='utf-8').read()
L=src.split('\n')
def write(name,lines): open(f'{V}/corrupt/{name}.md','w',encoding='utf-8').write('\n'.join(lines))
def find(pred,start=0):
    for i in range(start,len(L)):
        if pred(L[i]): return i
    raise SystemExit('not found')
out={}
# C1 broken index link
L1=list(L); i=find(lambda l:l.startswith('| [T10]('))
L1[i]=L1[i].replace('(#task-t10--','(#task-t11--',1); write('c1_index_link',L1)
# C2 swap T05 and T06 sections
h=[i for i,l in enumerate(L) if re.match(r'^## Task T0[567] ',l)]
a,b,c=h
L2=L[:a]+L[b:c]+L[a:b]+L[c:]; write('c2_swap_sections',L2)
# C3 index depends-on changed for T07
L3=list(L); i=find(lambda l:l.startswith('| [T07]('))
L3[i]=L3[i].replace('| T03, T05, T06 |','| T03 |',1); assert L3[i]!=L[i]; write('c3_index_deps',L3)
# C4 index Tests changed T07 101 -> 7
L4=list(L); i=find(lambda l:l.startswith('| [T07]('))
L4[i]=re.sub(r'\| 101 \|','| 7 |',L4[i],1); assert L4[i]!=L[i]; write('c4_index_tests',L4)
# C5 prose number in For the owner changed
L5=list(L); i=find(lambda l:'4,210 test cases' in l and l.startswith('**What is built.**')); L5[i]=L5[i].replace('4,210 test cases','4,201 test cases'); write('c5_prose_number',L5)
# C6 last quote of a file changed (one char): pick the T20 quote of verify_claims? choose a file quoted once: tests/test_independence.py (T00)
def block_range(marker):
    i=find(lambda l:l==marker); j=i+1
    f=re.match(r'^(`{3,})',L[j]).group(1); k=j+1
    while not (L[k].strip() and set(L[k].strip())=={'`'} and len(L[k].strip())>=len(f)): k+=1
    return i,j,k
i,j,k=block_range('<!-- file: analyst-iv-diagnose/tests/test_independence.py -->')
L6=list(L); L6[j+3]=L6[j+3]+' '  ; write('c6_last_quote_trailing_space',L6)
# C6b change in a line with code
L6b=list(L); idx=[n for n in range(j+1,k) if 'assert' in L6b[n]][0]; L6b[idx]=L6b[idx].replace('assert','assert  ',1); write('c6b_last_quote_code',L6b)
# C7 superseded block (first quote of a file quoted twice): tests/test_tables.py first quote in T08
i,j,k=block_range('<!-- file: analyst-iv-diagnose/tests/test_tables.py -->')
L7=list(L); idx=[n for n in range(j+1,k) if 'def test' in L7[n]][0]; L7[idx]=L7[idx].replace('def test','def tst',1); write('c7_superseded_quote',L7)
# C8 marker removed from a file block (file silently missing from extraction)
i,j,k=block_range('<!-- file: analyst-iv-diagnose/tests/data/forms/claims_a.json -->')
L8=list(L); del L8[i]; write('c8_marker_removed',L8)
# C9 whole file block + marker deleted (data file missing)
i,j,k=block_range('<!-- file: analyst-iv-diagnose/tests/data/rules/claims_a.json -->')
L9=L[:i]+L[k+1:]; write('c9_file_block_deleted',L9)
# C10 commit block lost in a task: replace 'git commit' in T12 with 'git comit'
t12=find(lambda l:l.startswith('## Task T12 ')); t13=find(lambda l:l.startswith('## Task T13 '))
L10=list(L)
for n in range(t12,t13):
    if 'git commit' in L10[n]: L10[n]=L10[n].replace('git commit','git comit')
write('c10_no_commit',L10)
# C11 broken relative link
L11=list(L); i=find(lambda l:'../design/2026-12-02-analyst-iv-diagnose-design.md' in l); L11[i]=L11[i].replace('../design/2026-12-02-analyst-iv-diagnose-design.md','../design/2026-12-02-analyst-iv-diagnose-desgn.md',1); write('c11_dead_file_link',L11)
# C12 step 6 heading renamed in T20
t20=find(lambda l:l.startswith('## Task T20 ')); s6=find(lambda l:l.startswith('### Step 6'),t20)
L12=list(L); L12[s6]='### Step 7 — commit'; write('c12_step_heading',L12)
# C13 corrupt extract script (fence length rule >= to >) in For the executor
L13=list(L); i=find(lambda l:'len(closing) >= len(fence.group(1))' in l); L13[i]=L13[i].replace('>=','>',1); write('c13_extract_script_bug',L13)
# C14 T38: add executable bash fence + a text run in T38
t38=find(lambda l:l.startswith('## Manual task T38 ')); 
L14=list(L); L14.insert(t38+3,'\n```bash\ngit commit -m "x"\n```\n\n```text\n$ rm -rf x\n```\n'); write('c14_t38_executable',L14)
# C15 delete T38 heading word Manual -> Task
L15=list(L); L15[t38]=L15[t38].replace('## Manual task T38','## Task T38',1); write('c15_t38_heading_task',L15)
# C16 index row of T12 duplicated
L16=list(L); i=find(lambda l:l.startswith('| [T12]('));L16.insert(i,L16[i]); write('c16_index_dup',L16)
# C17 index Creates drop a file for T05
L17=list(L); i=find(lambda l:l.startswith('| [T05]('));L17[i]=L17[i].replace('`tests/test_quality.py`','`tests/test_qualty.py`'); assert L17[i]!=L[i]; write('c17_index_creates',L17)
print('ok')
