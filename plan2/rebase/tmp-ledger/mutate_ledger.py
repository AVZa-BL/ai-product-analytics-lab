import pathlib, shutil, subprocess, sys, os, tempfile
ROOT = pathlib.Path(__file__).parent
PY = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/baseline2/venv/bin/python"
SRC = (ROOT / "finalproj/src/analyst_iv_diagnose/ledger.py").read_text()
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
killed = 0; rows = []
for name, old, new in MUTANTS:
    assert SRC.count(old) == 1, (name, SRC.count(old))
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        t = pathlib.Path(tmp)
        (t / "src/analyst_iv_diagnose").mkdir(parents=True)
        shutil.copy(ROOT / "finalproj/src/analyst_iv_diagnose/vocab.py", t / "src/analyst_iv_diagnose/vocab.py")
        (t / "src/analyst_iv_diagnose/ledger.py").write_text(SRC.replace(old, new))
        shutil.copytree(ROOT / "finalproj/tests", t / "tests")
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": f"{ROOT/'main/src'}:{t/'src'}"}
        r = subprocess.run([PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", "-x", "tests/test_ledger.py"], cwd=t, env=env, capture_output=True, text=True)
        dead = r.returncode != 0
        killed += dead
        rows.append((name, "killed" if dead else "SURVIVED"))
for n, s in rows: print(f"{s:9} {n}")
print(f"{killed} of {len(MUTANTS)} killed")
