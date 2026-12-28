import json, sys
sys.path.insert(0, '.')
import exper
C2 = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T32/tests/copy2'
IDS = ["block-markers","links-and-images","html","backticks","table-bar","newline","control-zero-width-and-blank-looking","lone-surrogate","emphasis","backslash","bare-url","www-host","email-address","dollar-math","character-references"]
T27 = 'tests/test_log_pipeline.py::test_text_from_the_log_cannot_make_structure_in_the_events_table'
T28 = 'tests/test_gate_states.py::test_the_words_of_the_log_and_the_brief_reach_the_report_escaped_and_never_the_statement'
o27 = [f'{T27}[{i}]' for i in IDS[1:]]
o28 = [f'{T28}[{i}]' for i in IDS[1:]]
T='tables.py'
EVN = '*(escape_prose(text) for text in (ev, days, kind, scope, name)),'
W = {
 'W1 name cell: only | and \\ escaped': (T, EVN, '*(escape_prose(text) for text in (ev, days, kind, scope)), name.replace("\\\\", "\\\\\\\\").replace("|", "\\\\|"),', 'T27'),
 'W2 name cell: controls only': (T, EVN, '*(escape_prose(text) for text in (ev, days, kind, scope)), _controls(name),', 'T27'),
 'W3 name cell: marks only (no controls, no lead)': (T, EVN, '*(escape_prose(text) for text in (ev, days, kind, scope)), _MARKS.sub(lambda f: "\\\\" + f.group(), name),', 'T27'),
 'W4 name cell: no marks (controls + lead)': (T, EVN, '*(escape_prose(text) for text in (ev, days, kind, scope)), _controls(_LEAD.sub(lambda f: _protect(f.group()), name.strip())),', 'T27'),
 'W5 gate scope: controls only': (T, 'scope {escape_prose(gate.scope)}): ', 'scope {_controls(gate.scope)}): ', 'T28'),
 'W6 gate scope: marks only': (T, 'scope {escape_prose(gate.scope)}): ', 'scope {_MARKS.sub(lambda f: chr(92) + f.group(), gate.scope)}): ', 'T28'),
}
res=[]
for label,(f,old,new,which) in W.items():
    args = ['tests/test_log_pipeline.py'] if which=='T27' else ['tests/test_gate_states.py']
    full = exper.run(C2, [(f,old,new,1)], args, [])
    kept = exper.run(C2, [(f,old,new,1)], args, o27 if which=='T27' else o28)
    res.append({'label':label,'full':full,'kept':kept})
    nf=lambda r: sorted({x.split('::')[-1][:90] for x in r.get('failed',[])})
    print(label,'| ALL ROWS ->',full.get('summary'),'| ONLY block-markers ->',kept.get('summary'), kept.get('why',''), flush=True)
    print('    tests failing with all rows:', nf(full)); print('    tests failing with block-markers only:', nf(kept), flush=True)
json.dump(res, open('batch4.json','w'), indent=1)
