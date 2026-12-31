import os, sys; sys.path.insert(0, os.getcwd())
import dataclasses, hashlib, json, sys, tempfile, pickle, copy
from pathlib import Path
from analyst_iv_diagnose import inputs as I
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from tests.case_data import file_set

out = {}
def attempt(label, fn):
    try:
        r = fn()
        out[label] = ("ok", r if isinstance(r, (str, int, bool, type(None))) else type(r).__name__)
    except BaseException as e:
        out[label] = (type(e).__name__, str(e)[:120])

files = file_set("A")
req = DiagnoseRequest(paths={r: p for r, p in files.items() if r in ("header", "brief", "breakdown")},
                      current=None, base=None, no_model=True, max_repairs=DEFAULT_MAX_REPAIRS)
inp = I.read_inputs(req.paths)
import re
norm = lambda x: re.sub(r"0x[0-9a-f]+", "0x", re.sub(r"/tmp/\S+?case-\w+", "CASE", x))
out["inputs_repr"] = hashlib.sha256(norm(repr(inp)).encode()).hexdigest()
out["prepared_repr"] = hashlib.sha256(norm(repr(prepare(req))).encode()).hexdigest()
from analyst_iv_diagnose.diagnose import run_diagnosis
from analyst_iv_diagnose.report import render_markdown, render_json
res = run_diagnosis(req)
out["markdown"] = hashlib.sha256(norm(render_markdown(res.diagnosis)).encode()).hexdigest()
out["json"] = hashlib.sha256(norm(render_json(res.diagnosis)).encode()).hexdigest()
out["status"] = str(res.status)
out["fields"] = [(f.name, f.kw_only) for f in dataclasses.fields(I.Inputs)]
out["match_args"] = list(getattr(I.Inputs, "__match_args__", ()))
out["params"] = {"Inputs": repr(I.Inputs.__dataclass_params__), "File": repr(I._File.__dataclass_params__)}
inp2 = I.read_inputs(req.paths)
attempt("eq", lambda: inp == inp2)
attempt("hash", lambda: hash(inp))
attempt("setattr", lambda: setattr(inp, "notes", ("x",)))
attempt("delattr", lambda: delattr(inp, "notes"))
attempt("pos_construct", lambda: I.Inputs(inp.records, inp.facts, inp.ledger, inp.tables, inp.texts, inp.notes))
attempt("replace", lambda: dataclasses.replace(inp, notes=("z",)))
attempt("pickle", lambda: len(pickle.dumps(inp)) > 0)
attempt("deepcopy_eq", lambda: copy.deepcopy(inp) == inp)
attempt("asdict", lambda: len(dataclasses.asdict(inp)))
f = I._File(name="a", kind="csv", data=b"x")
attempt("f_hash", lambda: hash(f))
attempt("f_setattr", lambda: setattr(f, "name", "b"))
attempt("f_pos", lambda: I._File("a", "csv", b"x"))
attempt("f_eq", lambda: f == I._File(name="a", kind="csv", data=b"x"))
attempt("f_pickle", lambda: len(pickle.dumps(f)) > 0)
print(json.dumps(out, indent=1, sort_keys=True))
