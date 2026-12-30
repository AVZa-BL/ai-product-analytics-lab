import sys
from pathlib import Path
path = Path(sys.argv[1]); name = sys.argv[2]
s = path.read_text(encoding="utf-8")
def sub(old, new):
    global s
    assert s.count(old) == 1, (name, s.count(old))
    s = s.replace(old, new)
if name == "form":      sub('"individual users", "final", "settled", "locked",', '"individual users", "final", "locked",')
elif name == "call":    sub("    lines += _lifecycle(plain, entries, own)\n", "")
elif name == "churn_always": sub('    if SHORT_NAMES["late_arriving_data"] not in _named_checks(entries):', "    if True:")
elif name == "churn_never":  sub('    if SHORT_NAMES["late_arriving_data"] not in _named_checks(entries):', "    if False:")
elif name == "scope":   sub('    if not any(family_of(entry.location) == "lifecycle" for entry in entries):\n        return []\n', "")
elif name == "rule":    sub('lines = _said("lifecycle", "D19", _words("lifecycle", plain, own))', 'lines = _said("lifecycle", "D18", _words("lifecycle", plain, own))')
else: raise SystemExit("unknown " + name)
path.write_text(s, encoding="utf-8")
