import pathlib, shutil, subprocess, os, tempfile, concurrent.futures as cf
ROOT = pathlib.Path(__file__).parent
PYD = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/oldcheck/analyst-iv-diagnose/.venv/bin/python"
SRC = (ROOT / "protoD2/src/analyst_iv_diagnose/ledger.py").read_text()
MUTANTS = [
 ("withhold keeps the text", 'blank: dict[str, Any] = {"text": "", "value": None, "unit": None}', 'blank: dict[str, Any] = {"value": None, "unit": None}'),
 ("withhold keeps the value", '{"text": "", "value": None, "unit": None}', '{"text": "", "unit": None}'),
 ("withhold keeps the unit", '{"text": "", "value": None, "unit": None}', '{"text": "", "value": None}'),
 ("withhold does not set the flag", "replace(entry, withheld=True, **blank)", "replace(entry, **blank)"),
 ("withhold ignores unknown ids", "        if unknown:\n            raise ValueError(f\"cannot withhold", "        if False:\n            raise ValueError(f\"cannot withhold"),
 ("withhold changes every entry", "if entry.id in chosen else entry", "if True else entry"),
 ("extended numbers from 0", "first = len(self._entries) + 1", "first = len(self._entries)"),
 ("extended drops the old entries", "return Ledger((*self._entries, *added))", "return Ledger(added)"),
 ("constructor accepts any order", 'if entry.id != f"E{number}":', "if False:"),
 ("contains is always true", "return entry_id in self._by_id", "return True"),
 ("get is always None", "return self._by_id.get(entry_id)", "return None"),
 ("add is open", '        raise TypeError("a diagnosis ledger grows with extended(facts), not add()")', "        return super().add(**_)"),
 ("key is not mirrored", '        object.__setattr__(self, "key", self.location)', "        object.__setattr__(self, 'key', '')"),
 ("source is not mirrored", '        object.__setattr__(self, "source", self.file)', "        object.__setattr__(self, 'source', '')"),
 ("to_json adds key and source", '_JSON_KEYS = ("id", "label", "text", "value", "unit", "file", "location", "trust", "withheld")', '_JSON_KEYS = ("id", "key", "label", "text", "value", "unit", "file", "source", "location", "trust", "withheld")'),
 ("to_json reorders", '_JSON_KEYS = ("id", "label", "text", "value", "unit", "file", "location", "trust", "withheld")', '_JSON_KEYS = ("id", "label", "text", "value", "unit", "file", "trust", "location", "withheld")'),
 ("render shows text of a withheld entry", 'shown = "WITHHELD" if entry.withheld else one_line(entry.text)', "shown = one_line(entry.text)"),
 ("render keeps line breaks in text", "else one_line(entry.text)", "else entry.text"),
 ("render keeps line breaks in label", "label = one_line(entry.label)", "label = entry.label"),
 ("render keeps line breaks in file", 'f"{one_line(entry.file)}, {one_line(entry.location)}"', 'f"{entry.file}, {one_line(entry.location)}"'),
 ("render keeps line breaks in location", 'f"{one_line(entry.file)}, {one_line(entry.location)}"', 'f"{one_line(entry.file)}, {entry.location}"'),
 ("one_line cuts at newline only", 'return " ".join(text.splitlines())', 'return " ".join(text.split("\\n"))'),
 ("render omits the label colon rule", "{label + ': ' if label else ''}", "{label + ': '}"),
 ("trust is not validated", "if self.trust not in TRUSTS:", "if False:"),
 ("unit is not validated", "if self.unit is not None and self.unit not in UNITS:", "if False:"),
 ("unit without a value is allowed", "if self.unit is not None and self.value is None:", "if False:"),
 ("nan is allowed", "if self.value is not None and not math.isfinite(self.value):", "if False:"),
]

def run(item):
    name, old, new = item
    assert SRC.count(old) == 1, (name, SRC.count(old))
    with tempfile.TemporaryDirectory(dir=ROOT / "mutwork") as tmp:
        t = pathlib.Path(tmp)
        shutil.copytree(ROOT / "protoD2/src", t / "src", ignore=shutil.ignore_patterns("__pycache__"))
        (t / "src/analyst_iv_diagnose/ledger.py").write_text(SRC.replace(old, new))
        shutil.copytree(ROOT / "protoD2/tests", t / "tests", ignore=shutil.ignore_patterns("__pycache__"))
        (t / "tests/test_ledger.py").unlink()
        shutil.copy(ROOT / "protoD2/pyproject.toml", t)
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "MAIN_LEDGER": str(ROOT / "main/src/analyst_iv/ledger.py"),
               "PYTHONPATH": f"{ROOT/'heavy-clean/src'}:{t/'src'}"}
        r = subprocess.run([PYD, "-m", "pytest", "-p", "no:cacheprovider", "-q", "-x", "--deselect", "tests/test_copy_drift.py"], cwd=t, env=env, capture_output=True, text=True)
        tail = [l for l in r.stdout.splitlines() if l.startswith(("FAILED", "ERROR"))][:1]
        return name, r.returncode != 0, (tail[0][:110] if tail else "")

os.makedirs(ROOT / "mutwork", exist_ok=True)
with cf.ThreadPoolExecutor(4) as ex:
    results = list(ex.map(run, MUTANTS))
for name, dead, why in results:
    print(("killed   " if dead else "SURVIVED ") + name + ("  <- " + why if why else ""))
print(sum(d for _, d, _ in results), "of", len(results), "killed by the existing suite without test_ledger.py")
