import sys; sys.path.insert(0,'.')
import exper
C2='/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T32/tests/copy2'
IDS = ["block-markers","links-and-images","html","backticks","table-bar","newline","control-zero-width-and-blank-looking","lone-surrogate","emphasis","backslash","bare-url","www-host","email-address","dollar-math","character-references"]
T27 = 'tests/test_log_pipeline.py::test_text_from_the_log_cannot_make_structure_in_the_events_table'
o27 = [f'{T27}[{i}]' for i in IDS[1:]]
T='tables.py'
EVN='*(escape_prose(text) for text in (ev, days, kind, scope, name)),'
W7=[(T,EVN,'*(escape_prose(text) for text in (ev, days, kind, scope)), _LEAD.sub(lambda f: _protect(f.group()), _MARKS.sub(lambda f: chr(92) + f.group(), name.strip())),',1)]
a=exper.run(C2,W7,['tests/test_log_pipeline.py'],[]); b=exper.run(C2,W7,['tests/test_log_pipeline.py'],o27)
f=lambda r: sorted({x.split('::')[-1][:90] for x in r.get('failed',[])})
print('W7 name cell: marks and lead but no controls | ALL ->',a.get('summary'),f(a),'| ONLY block-markers ->',b.get('summary'),f(b),a.get('why',''))
