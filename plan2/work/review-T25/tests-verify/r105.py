import json, re, sys
from pathlib import Path
root = Path(sys.argv[1])
sys.path.insert(0, str(root))
from tests import recipes
from tests.rules_harness import fixture
names = ["case", *recipes.DATA, *recipes.LEDGER]
print(len(names) - 1, "recipes:", names[1:])
# 1. which names are used by any test source or data row
used = {}
for f in sorted((root / "tests").glob("*.py")):
    text = f.read_text()
    for m in re.finditer(r"""fixture\(\s*["']([a-z_0-9]+)["']""", text):
        used.setdefault(m.group(1), set()).add(f.name)
for f in sorted((root / "tests/data").rglob("*.json")):
    try:
        data = json.loads(f.read_text())
    except Exception:
        continue
    def walk(x):
        if isinstance(x, dict):
            if "fixture" in x and isinstance(x["fixture"], str):
                used.setdefault(x["fixture"], set()).add(str(f.relative_to(root / "tests")))
            for v in x.values(): walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
    walk(data)
# fixtures referenced as base= in other recipes count as built when that recipe is built
for n in names[1:]:
    print(f"{n:16} used_by={sorted(used.get(n, []))[:4]}")
# 2. does each build at this state
for n in names[1:]:
    try:
        fixture.cache_clear() if hasattr(fixture, "cache_clear") else None
        fixture(n)
        print(f"{n:16} builds")
    except Exception as e:
        print(f"{n:16} FAILS {type(e).__name__}: {str(e)[:110]}")
