"""Hand-made mutations of verify_claims.py, each run against the three test files in a private copy."""
import json, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

P = Path(sys.argv[1])
W = P / "work/T20"
GOOD = (W / "verify_claims.good.py").read_text()
PY = P / "sandbox2/analyst-iv-diagnose/.venv/bin/python"
REL = "src/analyst_iv_diagnose/verify_claims.py"


def drop_form(form):
    start = GOOD.index("WORD_CLASSES: Final")
    end = GOOD.index("# fmt: on")
    region = GOOD[start:end]
    token = f'"{form}",'
    assert region.count(token) == 1, (form, region.count(token))
    return (token + " ", "") if (token + " ") in region else (token, "")


MUTATIONS = []


def m(name, change, old, new, count=1):
    MUTATIONS.append((name, change, old, new, count))


def forms(name, change, form):
    MUTATIONS.append((name, change, ("form", form), None, 1))


exec((W / "mutations_list.py").read_text())


def apply(text, old, new, count):
    if isinstance(old, tuple):
        old, new = drop_form(old[1])
        start = text.index("WORD_CLASSES: Final")
        end = text.index("# fmt: on")
        region = text[start:end]
        assert region.count(old) == 1, old
        return text[:start] + region.replace(old, new) + text[end:]
    assert text.count(old) == count, (old, text.count(old))
    return text.replace(old, new)


def run(item):
    name, change, old, new, count = item
    dest = W / "mut" / name
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(W / "mut/base", dest)
    try:
        mutated = apply(GOOD, old, new, count)
    except AssertionError as err:
        return {"name": name, "change": change, "caught_by": f"NOT APPLIED {err}", "caught": False}
    assert mutated != GOOD
    (dest / REL).write_text(mutated)
    env = {
        "PATH": "/usr/bin:/bin",
        "PYTHONPATH": f"{dest}/src:{dest}",
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTEST_ADDOPTS": "-p no:cacheprovider",
    }
    out = subprocess.run(
        [str(PY), "-m", "pytest", *os.environ.get("MUT_TESTS", "tests/test_verify_claims.py tests/test_each_form.py tests/test_rules.py").split(), "-q", "-x", "--tb=no"],
        cwd=dest, env=env, capture_output=True, text=True, timeout=900,
    ).stdout
    failed = re.findall(r"^FAILED (\S+)", out, re.M)
    shutil.rmtree(dest)
    if failed:
        return {"name": name, "change": change, "caught_by": failed[0], "caught": True}
    last = out.strip().splitlines()[-1] if out.strip() else "no output"
    return {"name": name, "change": change, "caught_by": f"SURVIVED ({last})", "caught": False}


only = sys.argv[2:] 
items = [i for i in MUTATIONS if not only or i[0] in only]
with ThreadPoolExecutor(3) as pool:
    results = list(pool.map(run, items))
for r in results:
    print(("CAUGHT  " if r["caught"] else "MISSED  ") + r["name"], "|", r["caught_by"])
out_file = W / ("mutations_run.json" if not only else "mutations_partial.json")
out_file.write_text(json.dumps(results, indent=2) + "\n")
