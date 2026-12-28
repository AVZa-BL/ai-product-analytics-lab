import sys; sys.path.insert(0,'.')
import exper
CP='/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T32/tests/copy'
files=['tests/test_gate_states.py','tests/test_report_sections.py','tests/test_tables.py','tests/test_report.py','tests/test_log_pipeline.py','tests/test_lifecycle_pipeline.py']
CL='tests/test_gate_states.py::test_a_closed_event_prints_its_state_without_the_tail_and_always_seven_conditions'
M={
 'closed event prints only 4 conditions': [('tables.py','    for condition in gate.conditions:\n        if final and condition.number == 7:','    for condition in gate.conditions[: 7 if gate.open else 4]:\n        if final and condition.number == 7:',1)],
 'closed event also prints the open tail': [('tables.py','lines = [head + (STATE_OPEN_TAIL if gate.open else "")]','lines = [head + STATE_OPEN_TAIL]',1)],
 'header leaves out the kind': [('tables.py','({gate.kind}, scope {escape_prose(gate.scope)})','(scope {escape_prose(gate.scope)})',1)],
}
for label,e in M.items():
    a=exper.run(CP,e,files,[]); b=exper.run(CP,e,files,[CL])
    f=lambda r: sorted({x.split('::')[-1][:75] for x in r.get('failed',[])})
    print(label,'| ALL ->',a.get('summary'),f(a),'| CLOSED-EVENT TEST DESELECTED ->',b.get('summary'),f(b),a.get('why',''),flush=True)
