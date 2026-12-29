import sys, re, time
sys.path.insert(0, "copy")
from tests.case_data import file_set
from analyst_iv_diagnose.diagnose import DiagnoseRequest, run_diagnosis
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from analyst_iv_diagnose.report import render_markdown
from analyst_iv_diagnose.errors import InputError
for seed in [int(x) for x in sys.argv[1:]]:
    for name in ("C",):
        t = time.time()
        try:
            files = file_set(name, seed)
            req = DiagnoseRequest(paths=files, current=None, base=None, no_model=True, max_repairs=DEFAULT_MAX_REPAIRS)
            d = run_diagnosis(req).diagnosis
            md = render_markdown(d)
            gl = [l.strip() for l in md.splitlines() if re.search(r"closed at|open|state", l) and "ev" in l][:0]
            gates = [l.strip()[:200] for l in md.splitlines() if l.strip().startswith(("6 ", "7 ")) or "gate.state" in l][:0]
            ev5 = [l.strip()[:200] for l in md.splitlines() if ("closed at" in l or "gate.state" in l or "not offered" in l) and ("ev5" in l or "iOS 3.4" in l)][:2]
            print(f"seed {seed} set {name}: ok {time.time()-t:.0f}s; lines {len(md.splitlines())}")
            for l in ev5: print("    ", l)
        except InputError as e:
            print(f"seed {seed} set {name}: InputError {str(e)[:300]}")
        except Exception as e:
            print(f"seed {seed} set {name}: CRASH {type(e).__name__} {str(e)[:300]}")
