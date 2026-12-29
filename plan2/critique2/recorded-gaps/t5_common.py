import sys, tempfile
from pathlib import Path
sys.path.insert(0, "copy")
from tests.case_data import edited, file_set
from analyst_iv_diagnose.diagnose import DiagnoseRequest, run_diagnosis
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from analyst_iv_diagnose.report import render_markdown
from analyst_iv_diagnose.errors import InputError
tmp = Path(tempfile.mkdtemp(dir="t5")) if Path("t5").exists() else None
def run_ret(edit, label, setname="B", show=("retention","d1","blocker","cohort"), maxlines=25, ret_role_from=None):
    files = file_set(setname)
    f = edited(files, "retention", edit, tmp)
    req = DiagnoseRequest(paths=f, current=None, base=None, no_model=True, max_repairs=DEFAULT_MAX_REPAIRS)
    try:
        d = run_diagnosis(req).diagnosis
    except InputError as e:
        print(f"[{label}] InputError: {str(e)[:400]}"); return None
    except Exception as e:
        print(f"[{label}] CRASH {type(e).__name__}: {str(e)[:300]}"); return None
    md = render_markdown(d)
    print(f"[{label}] ran;", len(md.splitlines()), "lines")
    return md
