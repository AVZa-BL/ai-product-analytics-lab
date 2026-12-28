import json, sys
sys.path.insert(0, '.')
import exper
C2 = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T32/tests/copy2'
sys.path.insert(0, C2)
IDS = ["block-markers","links-and-images","html","backticks","table-bar","newline","control-zero-width-and-blank-looking","lone-surrogate","emphasis","backslash","bare-url","www-host","email-address","dollar-math","character-references"]
T27 = 'tests/test_log_pipeline.py::test_text_from_the_log_cannot_make_structure_in_the_events_table'
T28 = 'tests/test_gate_states.py::test_the_words_of_the_log_and_the_brief_reach_the_report_escaped_and_never_the_statement'
others = [f'{T27}[{i}]' for i in IDS[1:]] + [f'{T28}[{i}]' for i in IDS[1:]]
files = ['tests/test_log_pipeline.py', 'tests/test_gate_states.py']
T = 'tables.py'
SINK = {
 'events table: scope cell not escaped': [(T, '*(escape_prose(text) for text in (ev, days, kind, scope, name)),', '*(escape_prose(text) for text in (ev, days, kind)), scope, escape_prose(name),', 1)],
 'events table: name cell not escaped': [(T, '*(escape_prose(text) for text in (ev, days, kind, scope, name)),', '*(escape_prose(text) for text in (ev, days, kind, scope)), name,', 1)],
 'gate line: scope not escaped': [(T, 'scope {escape_prose(gate.scope)}): ', 'scope {gate.scope}): ', 1)],
 'gate line: condition text not escaped': [(T, 'first, *rest = (escape_prose(piece) for piece in condition.text.split("\\n"))', 'first, *rest = (piece for piece in condition.text.split("\\n"))', 1)],
 'named cause row: quote not escaped': [(T, "row = f'- named cause: \"{escape_prose(quote.text)}\"; resolved event: '", "row = f'- named cause: \"{quote.text}\"; resolved event: '", 1)],
}
FN = {
 'escape_prose: no _controls': [(T, '    return _controls(text)\n\n\ndef _protect', '    return text\n\n\ndef _protect', 1)],
 'escape_prose: no _MARKS': [(T, 'text = _MARKS.sub(lambda found: "\\\\" + found.group(), text.strip())', 'text = text.strip()', 1)],
 'escape_prose: no _LEAD': [(T, 'text = _LEAD.sub(lambda found: _protect(found.group()), text)', 'pass', 1)],
}
res = []
def go(label, edits, args, deselect=()):
    r = exper.run(C2, edits, args, list(deselect))
    res.append({'label': label, **r})
    print(label, '->', r.get('summary'), 'failing:', len(r.get('failed', [])), sorted({f.split('::')[0].split('/')[-1] + '::' + f.split('::')[1][:40] for f in r.get('failed', [])}), r.get('why', ''), flush=True)
for label, edits in SINK.items():
    go(label + ' | 30 rows', edits, files)
    go(label + ' | only [block-markers] rows kept', edits, files, others)
for label, edits in FN.items():
    go(label + ' | earlier batteries only (test_report, test_report_sections, test_tables)', edits, ['tests/test_report.py', 'tests/test_report_sections.py', 'tests/test_tables.py'])
    go(label + ' | T27+T28 batteries only', edits, files)
json.dump(res, open('batch3.json', 'w'), indent=1)
