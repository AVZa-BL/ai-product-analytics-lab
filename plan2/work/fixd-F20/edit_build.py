from pathlib import Path
P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")

def edit(path: Path, pairs: list[tuple[str, str]]) -> None:
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        assert text.count(old) == 1, (path.name, text.count(old), old[:70])
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")

# ---- common.py: measure the ledger that a draft call carries, for the case and for the six-week input
common = P / "assembly/common.py"
text = common.read_text(encoding="utf-8")
start = text.index('_LEDGER_SCRIPT = """')
end = text.index("def _modules()")
new_block = '''_LEDGER_SCRIPT = """
import json
import sys
from pathlib import Path

from analyst_iv.proposers import ReplayProposer

from analyst_iv_diagnose.diagnose import LEDGER_CHARACTERS, DiagnoseRequest, prepare
from analyst_iv_diagnose.premise import run_premise
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS

mapping = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["mapping"]
core = {"header": "header.md", "brief": "brief.md", "breakdown": "breakdown.csv", "changelog": "changelog.csv"}
case = core | {"players": "players.csv", "retention": "retention.csv"}
six_weeks = core | {"retention": "retention6w.csv"}


def size(roles):
    request = DiagnoseRequest(paths={r: str(Path("case") / f) for r, f in roles.items()}, current=None, base=None,
                              no_model=False, max_repairs=DEFAULT_MAX_REPAIRS)
    quotes, _ = run_premise(prepare(request).inputs.ledger, ReplayProposer({"mapping": mapping}),
                            metric="Daily active players", max_repairs=DEFAULT_MAX_REPAIRS)
    ledger = prepare(request, quotes).ledger
    return {"entries": len(ledger.entries), "characters": len(ledger.render())}


print(json.dumps({"case": size(case), "six_weeks": size(six_weeks), "limit": LEDGER_CHARACTERS}))
"""


def _ledger_size() -> dict:
    """The rendered ledger that a draft call carries, for the case with every input and for the six-week input (the runs
    of the manual task), with the premise entries that the saved premise answer of tests/replays/clean.json gives (a
    live premise adds entries of its own): the package's own `prepare`, run in a temporary folder outside the built tree,
    on the files that the case's own scripts write there."""
    py = Path(os.environ.get("PLAN_PYTHON") or PROJECT_DIR / ".venv/bin/python")
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    tmp = Path(tempfile.mkdtemp(prefix="ledger-size-", dir=WORK))
    try:
        for script in ("make_files.py", "gen_retention.py"):
            proc = subprocess.run([str(py), str(PROJECT_DIR / "tests" / "case" / script), "case"], cwd=tmp, env=env,
                                  capture_output=True, text=True, timeout=300, check=False)
            if proc.returncode != 0:
                raise RuntimeError(f"tests/case/{script} failed: {proc.stderr[-500:]}")
        clean = PROJECT_DIR / "tests" / "replays" / "clean.json"
        proc = subprocess.run([str(py), "-c", _LEDGER_SCRIPT, str(clean)], cwd=tmp, env=env, capture_output=True, text=True,
                              timeout=300, check=False)
        if proc.returncode != 0:
            raise RuntimeError(f"measuring the ledger failed: {proc.stderr[-500:]}")
        return json.loads(proc.stdout.strip().split("\\n")[-1])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


'''
text = text[:start] + new_block + text[end:]
assert text.count("MEASURE_SCHEMA = 2") == 1
text = text.replace("MEASURE_SCHEMA = 2", "MEASURE_SCHEMA = 3")
old_how = "the ledger of the case rendered by the \"\n               \"package's own prepare() in a temporary folder\""
assert text.count(old_how) == 1, "how"
text = text.replace(old_how, "the ledger of a draft call (the case, and the six-week input) rendered by the \"\n               \"package's own prepare() in a temporary folder, with the premise of the saved clean replay\"")
common.write_text(text, encoding="utf-8")

# ---- parts_front.py: marks
front = P / "assembly/parts_front.py"
old_marks = front.read_text(encoding="utf-8")
a = old_marks.index('    ledger = ctx.measured["ledger_case"]')
edit(front, [
    ('    ledger = ctx.measured["ledger_case"]\n', '    ledger = ctx.measured["ledger_case"]\n    case, six = ledger["case"], ledger["six_weeks"]\n'),
    ('''        "ledger_entries": _num(ctx, "ledger_case_entries", ledger["entries"], "entries of the case's ledger with every input, before the premise (package's own prepare, assembly/data/measured.json)"),
        "ledger_characters": _num(ctx, "ledger_case_characters", ledger["characters"], "characters of that ledger rendered for the prompt (Ledger.render)"),
''', '''        "ledger_entries": _num(ctx, "ledger_case_entries", round(case["entries"], -1),
                               "entries of the ledger of a draft call for the case with every input, with the premise of the saved clean replay (package's own prepare, assembly/data/measured.json), to the nearest ten"),
        "ledger_characters": _num(ctx, "ledger_case_characters", round(case["characters"], -3),
                                  "characters of that ledger rendered for the prompt (Ledger.render), to the nearest thousand"),
        "ledger_six_entries": _num(ctx, "ledger_six_entries", round(six["entries"], -1),
                                   "entries of the ledger of a draft call for the six-week input, measured as the case's, to the nearest ten"),
        "ledger_six_characters": _num(ctx, "ledger_six_characters", round(six["characters"], -3),
                                      "characters of that ledger rendered for the prompt, to the nearest thousand"),
'''),
])

# ---- the template
edit(P / "assembly/templates/front-live-run.md", [
    ("for the case with every input {{ledger_characters}} characters in {{ledger_entries}} entries (the limit is {{ledger_limit}}).",
     "for the case with every input about {{ledger_characters}} characters in about {{ledger_entries}} entries, and about {{ledger_six_characters}} in about {{ledger_six_entries}} for the six-week input (measured with the premise of a saved answer, so a live run differs a little; the limit is {{ledger_limit}})."),
])
print("ok")
