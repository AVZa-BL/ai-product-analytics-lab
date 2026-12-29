import atexit, json, os, sys
mon = sys.monitoring
TOOL = 4
hits = set()
def make():
    SRC = "/analyst-iv-diagnose/src/analyst_iv_diagnose/"
    H = hits
    D = mon.DISABLE
    def on_line(code, line):
        fn = code.co_filename
        if fn and SRC in fn and "sandbox2" in fn:
            H.add((fn.split(SRC)[1], line))
        return D
    return on_line
mon.use_tool_id(TOOL, "myplug")
mon.register_callback(TOOL, mon.events.LINE, make())
mon.set_events(TOOL, mon.events.LINE)
OUT = os.environ["COV_OUT"]
def dump():
    mon.set_events(TOOL, 0)
    json.dump(sorted(hits), open(OUT, "w"))
atexit.register(dump)
