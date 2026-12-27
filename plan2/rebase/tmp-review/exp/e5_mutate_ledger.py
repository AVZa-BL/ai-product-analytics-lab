"""E5: mutate the OWNED ledger.py (option A, as the reference holds it) and run only tests/test_ledger.py."""
import os, pathlib, shutil, subprocess, tempfile
HERE = pathlib.Path(__file__).parent
TREE = HERE.parent / "tree"
PY = str(HERE.parents[2] / "baseline2/venv/bin/python")
SRC = (TREE / "src/analyst_iv_diagnose/ledger.py").read_text()
M = [
 ("withhold keeps the text", '{"text": "", "value": None, "unit": None}', '{"value": None, "unit": None}'),
 ("withhold keeps the value", '{"text": "", "value": None, "unit": None}', '{"text": "", "unit": None}'),
 ("withhold keeps the unit", '{"text": "", "value": None, "unit": None}', '{"text": "", "value": None}'),
 ("withhold does not set the flag", "replace(entry, withheld=True, **blank)", "replace(entry, **blank)"),
 ("withhold ignores unknown ids", "        if unknown:\n", "        if False:\n"),
 ("withhold changes every entry", "if entry.id in chosen else entry", "if True else entry"),
 ("extended numbers from 0", "first = len(self.entries) + 1", "first = len(self.entries)"),
 ("extended drops the old entries", "return Ledger((*self.entries, *added))", "return Ledger(added)"),
 ("constructor accepts any order", 'if entry.id != f"E{number}":', "if False:"),
 ("contains is always true", "return entry_id in self._by_id", "return True"),
 ("get is always None", "return self._by_id.get(entry_id)", "return None"),
 ("render shows the text of a withheld entry", 'shown = "WITHHELD" if entry.withheld else one_line(entry.text)', "shown = one_line(entry.text)"),
 ("render keeps line breaks in text", "else one_line(entry.text)", "else entry.text"),
 ("render keeps line breaks in label", "label = one_line(entry.label)", "label = entry.label"),
 ("render keeps line breaks in file", 'f"{one_line(entry.file)}, {one_line(entry.location)}"', 'f"{entry.file}, {one_line(entry.location)}"'),
 ("render keeps line breaks in location", 'f"{one_line(entry.file)}, {one_line(entry.location)}"', 'f"{one_line(entry.file)}, {entry.location}"'),
 ("one_line cuts at newline only", 'return " ".join(text.splitlines())', 'return " ".join(text.split("\\n"))'),
 ("render omits the label rule", "{label + ': ' if label else ''}", "{label + ': '}"),
 ("trust is not validated", "if self.trust not in TRUSTS:", "if False:"),
 ("unit is not validated", "if self.unit is not None and self.unit not in UNITS:", "if False:"),
 ("unit without a value allowed", "if self.unit is not None and self.value is None:", "if False:"),
 ("nan allowed", "if self.value is not None and not math.isfinite(self.value):", "if False:"),
 ("ENTRY_ID allows zero", 'ENTRY_ID = re.compile(r"E[1-9][0-9]*")', 'ENTRY_ID = re.compile(r"E[0-9]+")'),
 ("is_entry_id uses match not fullmatch", "ENTRY_ID.fullmatch(text)", "ENTRY_ID.match(text)"),
 ("build_ledger numbers from the wrong start", "return Ledger().extended(facts)", "return Ledger().extended(list(facts)[::-1])"),
 ("to_json drops withheld", "return [asdict(entry) for entry in self.entries]", "return [{k: v for k, v in asdict(entry).items() if k != 'withheld'} for entry in self.entries]"),
 ("withhold changes the label", 'blank: dict[str, Any] = {"text": "", "value": None, "unit": None}', 'blank: dict[str, Any] = {"text": "", "value": None, "unit": None, "label": ""}'),
 ("extended mutates in place", "        return Ledger((*self.entries, *added))", "        self.entries = (*self.entries, *added); self._by_id = {e.id: e for e in self.entries}; return self"),
 ("withhold mutates in place", "        return Ledger(\n            replace(entry, withheld=True, **blank) if entry.id in chosen else entry\n            for entry in self.entries\n        )", "        self.entries = tuple(replace(entry, withheld=True, **blank) if entry.id in chosen else entry for entry in self.entries); self._by_id = {e.id: e for e in self.entries}; return self"),
]
killed = 0
rows = []
for name, old, new in M:
    assert SRC.count(old) == 1, (name, SRC.count(old))
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        t = pathlib.Path(tmp)
        shutil.copytree(TREE / "src", t / "src")
        (t / "src/analyst_iv_diagnose/ledger.py").write_text(SRC.replace(old, new))
        (t / "tests").mkdir()
        for f in ("test_ledger.py",):
            shutil.copy(TREE / "tests" / f, t / "tests" / f)
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": str(t / "src")}
        r = subprocess.run([PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", "-x", "tests/test_ledger.py"], cwd=t, env=env, capture_output=True, text=True)
        dead = r.returncode != 0
        killed += dead
        rows.append(("killed " if dead else "SURVIVED", name))
for s, n in rows: print(s, n)
print(f"{killed} of {len(M)} killed by tests/test_ledger.py alone")
