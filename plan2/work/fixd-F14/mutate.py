import subprocess, sys, shutil, os
ROOT = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2"
S = ROOT + "/sandbox2/analyst-iv-diagnose"
AFTER = ROOT + "/work/patches/fixd-F14/after"
env = dict(os.environ, PYTEST_ADDOPTS="-p no:cacheprovider", RUFF_NO_CACHE="true", PYTHONDONTWRITEBYTECODE="1")
MUTS = [
 ("draft.py: the prompt says 'a coincides sentence that names a lag' again", "src/analyst_iv_diagnose/draft.py",
  'f"a coincides sentence, {TEXT_CHARS_ACTION}', 'f"a coincides sentence that names a lag, {TEXT_CHARS_ACTION}', "tests/test_draft.py"),
 ("draft.py: the prompt gives the first cap (400) to a coincides sentence", "src/analyst_iv_diagnose/draft.py",
  'f"{_CAPS}. A sentence makes one claim in at most {TEXT_CHARS} characters ({TEXT_CHARS_F4} for "',
  'f"{_CAPS}. A sentence makes one claim in at most {TEXT_CHARS} characters ({TEXT_CHARS} for "', "tests/test_draft.py"),
 ("verify_evidence.py: the 500 goes to a coincides sentence that lists events only", "src/analyst_iv_diagnose/verify_evidence.py",
  'elif sentence.kind == "coincides":', 'elif sentence.kind == "coincides" and "listed events" in sentence.text:', "tests/test_verify_evidence.py"),
 ("verify_evidence.py: a coincides sentence has the cap of any other (400)", "src/analyst_iv_diagnose/verify_evidence.py",
  'cap = TEXT_CHARS_F4', 'cap = TEXT_CHARS', "tests/test_verify_evidence.py"),
 ("parameters.py: TEXT_CHARS_F4 501 in place of 500", "src/analyst_iv_diagnose/parameters.py",
  'TEXT_CHARS_F4: Final[int] = 500', 'TEXT_CHARS_F4: Final[int] = 501', "tests/test_parameters.py tests/test_verify_evidence.py tests/test_draft.py"),
]
for name, rel, old, new, tests in MUTS:
    path = f"{S}/{rel}"
    src = open(path, encoding="utf-8").read()
    assert src.count(old) == 1, (name, src.count(old))
    open(path, "w", encoding="utf-8").write(src.replace(old, new))
    try:
        r = subprocess.run([f"{S}/.venv/bin/python", "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", *tests.split()], cwd=S, env=env, capture_output=True, text=True)
        tail = [l for l in r.stdout.splitlines() if l.startswith("FAILED")][:2]
        print("CAUGHT" if r.returncode else "NOT CAUGHT", "|", name, "|", tail, flush=True)
    finally:
        shutil.copyfile(f"{AFTER}/{rel.replace('src/analyst_iv_diagnose/', 'src/')}", path)
