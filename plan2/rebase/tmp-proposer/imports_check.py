import sys
for name in ("referee", "numpy", "scipy", "yaml", "anthropic", "docx", "lxml"):
    sys.modules[name] = None
import analyst_iv.proposers as p, analyst_iv.ledger
loaded = sorted(m for m in sys.modules if m.startswith("analyst_iv") or m in ("defusedxml",))
print("loaded:", loaded)
print("forbidden loaded:", [m for m in ("referee","numpy","scipy","yaml") if sys.modules.get(m) is not None])
print("names:", [n for n in dir(p) if not n.startswith("_")])
