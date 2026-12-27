import shutil, subprocess, sys, pathlib
from concurrent.futures import ThreadPoolExecutor
ROOT = pathlib.Path(__file__).parent
PY = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/baseline2/venv/bin/python"
SRC = (ROOT / "tree/src/analyst_iv_diagnose/problems.py").read_text()
MUTANTS = {
 "problem_line_no_one_line": ('return one_line(f"[{self.code}] {self.where}: {self.message}")', 'return f"[{self.code}] {self.where}: {self.message}"'),
 "problem_line_no_colon": ('{self.where}: {self.message}', '{self.where} {self.message}'),
 "problem_line_swap": ('f"[{self.code}] {self.where}: {self.message}"', 'f"[{self.where}] {self.code}: {self.message}"'),
 "problem_line_no_brackets": ('f"[{self.code}] ', 'f"{self.code} '),
 "question_line_no_one_line": ('return one_line(f"{self.path}: {self.text}")', 'return f"{self.path}: {self.text}"'),
 "question_line_no_colon": ('{self.path}: {self.text}', '{self.path} {self.text}'),
 "question_line_swap": ('f"{self.path}: {self.text}"', 'f"{self.text}: {self.path}"'),
 "repairable_default_false": ("repairable: bool = True", "repairable: bool = False"),
 "problem_not_frozen": ("@dataclass(frozen=True, kw_only=True)\nclass Problem", "@dataclass(kw_only=True)\nclass Problem"),
 "problem_not_kw_only": ("@dataclass(frozen=True, kw_only=True)\nclass Problem", "@dataclass(frozen=True)\nclass Problem"),
 "question_not_frozen": ("@dataclass(frozen=True, kw_only=True)\nclass Question", "@dataclass(kw_only=True)\nclass Question"),
 "question_not_kw_only": ("@dataclass(frozen=True, kw_only=True)\nclass Question", "@dataclass(frozen=True)\nclass Question"),
 "kind_drops_missing": ('"missing", "ambiguous"', '"ambiguous"'),
 "kind_drops_unresolved": ('"data", "unresolved"', '"data"'),
 "problem_drops_message_field": ("    message: str\n    repairable", "    repairable"),
}
def run(item):
    name, (old, new) = item
    assert SRC.count(old) == 1, (name, SRC.count(old))
    d = ROOT / "m" / name
    if d.exists(): shutil.rmtree(d)
    shutil.copytree(ROOT / "tree", d)
    (d / "src/analyst_iv_diagnose/problems.py").write_text(SRC.replace(old, new))
    r = subprocess.run([PY, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "--no-header"], cwd=d, env={"PYTHONPATH": "src", "PATH": "/usr/bin:/bin"}, capture_output=True, text=True)
    tail = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-200:]
    first = [l for l in r.stdout.splitlines() if l.startswith(("FAILED", "ERROR"))][:1]
    return name, r.returncode, tail, first
names = sys.argv[1:]
items = [(k, v) for k, v in MUTANTS.items() if not names or k in names]
with ThreadPoolExecutor(5) as ex:
    for name, rc, tail, first in ex.map(run, items):
        print(("SURVIVED" if rc == 0 else "killed  "), name, "|", tail, "|", first, flush=True)
