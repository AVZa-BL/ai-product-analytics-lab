import json
import sys
from pathlib import Path

W = Path(__file__).parent
heavy = json.loads((W / "items.heavy.json").read_text())
new = json.loads((W / "items.new.json").read_text())
for label, keep in (("test_figures.py", None),):
    pass


def split(d, f):
    return {k: v for k, v in d.items() if k.split("[")[0] in f}


def functions(path):
    import re
    return set(re.findall(r"^def (test_\w+)", Path(path).read_text(), re.M))


P = W.parents[1]
f_fig = functions(P / "sandbox2/analyst-iv-diagnose/tests/test_figures.py")
f_ver = functions(P / "sandbox2/analyst-iv-diagnose/tests/test_verify_figures.py")
h_fig = functions(P / "base/analyst-iv/tests/test_figures.py")
h_ver = {f.replace("test_V2_", "test_D2_").replace("test_V6_", "test_D4_") for f in functions(P / "base/analyst-iv/tests/test_verify_figures.py")}
for label, hf, nf in (("test_figures.py", h_fig, f_fig), ("test_verify_figures.py", h_ver, f_ver)):
    h = {k: v for k, v in heavy.items() if k.split("[")[0] in hf}
    n = {k: v for k, v in new.items() if k.split("[")[0] in nf}
    stay = sum(1 for k in h if k in n and h[k] == n[k])
    adapt = sum(1 for k in h if k in n and h[k] != n[k])
    go = sum(1 for k in h if k not in n)
    add = sum(1 for k in n if k not in h)
    print(label, "heavy", len(h), "new", len(n), "stay", stay, "adapt", adapt, "go", go, "add", add)
    if "-v" in sys.argv:
        print("  adapted:", [k for k in h if k in n and h[k] != n[k]][:400])
        print("  gone:", [k for k in h if k not in n])
