"""Write an instrumented copy of the heavy ledger.py into heavy/src: counts every access."""
import re, pathlib
p = pathlib.Path(__file__).parent / "heavy/src/analyst_iv/ledger.py"
s = p.read_text()

probe = '''
import atexit as _atexit, json as _json, os as _os, sys as _sys
_HITS: dict = {}
_OUT = _os.environ.get("LEDGER_PROBE_OUT", "")

def _hit(name):
    f = _sys._getframe(2)
    via = ""
    while f is not None:
        fn = f.f_code.co_filename
        if fn.endswith("analyst_iv/ledger.py"):
            f = f.f_back
            continue
        if fn.endswith("dataclasses.py"):
            via = "asdict/replace"
            f = f.f_back
            continue
        break
    if f is None:
        return
    fn = f.f_code.co_filename
    if "/analyst_iv_diagnose/" in fn:
        where = "src"
    elif "/tests/" in fn:
        where = "tests"
    elif "/analyst_iv/" in fn:
        where = "lib"
    else:
        where = "other"
    key = "|".join([name, where, fn.split("/")[-1], str(f.f_lineno), via])
    _HITS[key] = _HITS.get(key, 0) + 1

def _dump():
    if _OUT:
        _os.makedirs(_os.path.dirname(_OUT), exist_ok=True)
        old = {}
        pid = _os.getpid()
        with open(f"{_OUT}.{pid}", "w") as fh:
            _json.dump(_HITS, fh)
_atexit.register(_dump)

def _ga(self, name):
    if not name.startswith("_") and name in _FIELDS:
        _hit("Entry." + name if type(self).__name__ == "Entry" else "Fact." + name)
    return object.__getattribute__(self, name)
'''
s = s.replace('ENTRY_ID = re.compile', probe + '\nENTRY_ID = re.compile', 1)
# field name sets
s = s.replace('@dataclass(frozen=True, kw_only=True)\nclass Fact:', '_FIELDS = {"label","text","file","location","trust","value","unit","id","withheld"}\n\n@dataclass(frozen=True, kw_only=True)\nclass Fact:', 1)
# add __getattribute__ to Fact and Entry
s = s.replace('    def __post_init__(self) -> None:', '    __getattribute__ = _ga\n\n    def __post_init__(self) -> None:', 1)
s = s.replace('    withheld: bool = False\n', '    withheld: bool = False\n\n    __getattribute__ = _ga\n', 1)
# Ledger methods
def wrap(sig, name):
    global s
    assert sig in s, sig
    s = s.replace(sig, sig + f'\n        _hit("Ledger.{name}")', 1)
wrap('    def __len__(self) -> int:', '__len__')
wrap('    def __iter__(self) -> Iterator[Entry]:', '__iter__')
wrap('    def __contains__(self, entry_id: object) -> bool:', '__contains__')
wrap('    def get(self, entry_id: str) -> Entry | None:\n        """Return the entry with this id, or None."""', 'get')
wrap('    def extended(self, facts: Iterable[Fact]) -> Ledger:\n        """Return a new ledger with the facts appended after the existing entries."""', 'extended')
s = s.replace('        chosen = set(ids)\n', '        _hit("Ledger.withhold")\n        chosen = set(ids)\n', 1)
s = s.replace('        return "\\n".join(_line(entry) for entry in self.entries)', '        _hit("Ledger.render")\n        return "\\n".join(_line(entry) for entry in self.entries)', 1)
s = s.replace('        return [asdict(entry) for entry in self.entries]', '        _hit("Ledger.to_json")\n        return [asdict(entry) for entry in self.entries]', 1)
s = s.replace('def build_ledger(facts: Iterable[Fact]) -> Ledger:\n    """Number facts E1.. in the order given and return the ledger."""', 'def build_ledger(facts: Iterable[Fact]) -> Ledger:\n    """Number facts E1.. in the order given and return the ledger."""\n    _hit("build_ledger")', 1)
# entries attribute: make it a property-like counted access via __getattribute__ on Ledger
s = s.replace('    entries: tuple[Entry, ...]\n\n    def __init__', '    entries: tuple[Entry, ...]\n\n    def __getattribute__(self, name):\n        if name == "entries":\n            _hit("Ledger.entries")\n        return object.__getattribute__(self, name)\n\n    def __init__', 1)
p.write_text(s)
print("ok")
