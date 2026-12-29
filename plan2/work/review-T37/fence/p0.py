from h import *
d = setup()
r = run_diagnosis(req(paths(d), no_model=False), Recorder()) if False else None
rec = Recorder()
try:
    run_diagnosis(req(paths(d), no_model=False), rec)
except Exception as e:
    print("raised", type(e).__name__, str(e)[:300])
print(len(rec.requests))
q = rec.requests[0]
for b in q.content:
    t = b["text"]
    print("BLOCK len", len(t))
    print(unfenced(t))
print(q.system[-400:])
