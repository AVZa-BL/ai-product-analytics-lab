"""pytest plugin: line coverage of src with sys.monitoring (py3.12). Output JSON at COV_OUT."""
import sys, os, json, types
SRC=os.environ['COV_SRC']
OUT=os.environ['COV_OUT']
hit={}
mon=sys.monitoring
TOOL=mon.COVERAGE_ID
def on_line(code, line):
    fn=code.co_filename
    if fn.startswith(SRC):
        hit.setdefault(fn,set()).add(line)
    return mon.DISABLE
def pytest_configure(config):
    mon.use_tool_id(TOOL,'cov')
    mon.register_callback(TOOL,mon.events.LINE,on_line)
    mon.set_events(TOOL,mon.events.LINE)
def lines_of(code,acc):
    for _,_,l in code.co_lines():
        if l: acc.add(l)
    for c in code.co_consts:
        if isinstance(c,types.CodeType): lines_of(c,acc)
def pytest_unconfigure(config):
    mon.set_events(TOOL,0)
    out={}
    for root,_,fs in os.walk(SRC):
        for f in fs:
            if f.endswith('.py'):
                p=os.path.join(root,f)
                src=open(p).read()
                acc=set(); lines_of(compile(src,p,'exec'),acc)
                h=hit.get(p,set())
                out[p]=dict(total=sorted(acc),hit=sorted(h&acc))
    json.dump(out,open(OUT,'w'))
