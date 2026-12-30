"""Mutation run of the F7 fix: each mutant is made in its own copy of the sandbox project and run against the tests."""
import json, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
P = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2"
SB = f"{P}/sandbox2/analyst-iv-diagnose"
W = f"{P}/work/fixd-F7/mut"
PY = f"{SB}/.venv/bin/python"
CLAIMS = "src/analyst_iv_diagnose/verify_claims.py"
TESTS = ["tests/test_retention_words.py", "tests/test_rules.py", "tests/test_verify_claims.py", "tests/test_completeness.py"]
NEG = '    ("not", "never", "hardly", "barely", "scarcely", "neither", "without", "cannot", "no longer")\n'
def drop(word):
    items = ["not", "never", "hardly", "barely", "scarcely", "neither", "without", "cannot", "no longer"]
    kept = ", ".join(f'"{i}"' for i in items if i != word)
    return (NEG, f"    ({kept})\n")
M = [
 ("stem-off", "the stem is never searched (`about` and stray found, then ignored)", ("if about and not any(", "if False and not any(")),
 ("stem-only-distinguishable", "the stem is only the word `distinguishable` (no `distinguished`, `distinguishes`)", ('r"(?<![\\w-])[\\w-]*distinguish\\w*"', 'r"(?<![\\w-])[\\w-]*distinguishable"')),
 ("stem-no-hyphen", "a hyphen no longer joins a prefix to the stem (`non-distinguishable` reads as the phrase)", ('r"(?<![\\w-])[\\w-]*distinguish\\w*"', 'r"(?<!\\w)\\w*distinguish\\w*"')),
 ("stem-any-sentence", "the stem is read in every sentence, not only one that cites a retention or contrast entry", ('about = any(family_of(e.location) in ("retention", "contrast") for e in entries)', "about = True")),
 ("stem-no-cell", "a stray use does not read the cell of the interval", ("        if stray:  # the cell is read as the phrase reads it; its sign is for the phrase to say\n            needs += _unobserved(interval, at)\n", "")),
 ("no-contraction", "`n't` is not read as ` not`", ('plain = _CONTRACTION.sub(" not", plain)', "plain = plain")),
 ("contraction-straight-only", "only the straight apostrophe contracts", ("n['\\u2019]t", "n[']t")),
 ("window-two", "a negator is looked for in the two words before the phrase", ("[-3:]", "[-2:]")),
 ("loose-denial-unsigned", "a denial written with another negator is read against the interval as an affirmation", ("phrase in loose or phrase.group().startswith(\"not\")", "phrase.group().startswith(\"not\")")),
 ("series-no-age", "the range entries of a retention series are looked up without the age", ('    if sentence.age is not None:\n        keys["age"] = str(sentence.age)\n', "")),
 ("median-as-float", "the median clause is compared as a float, not as the entry prints it", ('match["m"] != median.text', 'float(match["m"]) != median.value')),
 ("looks-not-read", "the word `looks` is not refused", ('        lines += refuse("look", "D8")\n', "        pass\n")),
 ("looks-any-sentence", "the word `looks` is refused in every sentence, not only one that cites a looks entry", ('    if any(family_of(entry.location) == "looks" for entry in entries):\n        lines += refuse("look", "D8")\n', '    lines += refuse("look", "D8")\n')),
 ("looks-plural-only", "only `looks` is read, not `look`", ('_pattern(("look", "looks"))', '_pattern(("looks",))')),
 ("looks-singular-only", "only `look` is read, not `looks`", ('_pattern(("look", "looks"))', '_pattern(("look",))')),
] + [(f"negator-{w.replace(' ', '-')}", f"`{w}` is no negator of the list", drop(w)) for w in ["not", "never", "hardly", "barely", "scarcely", "neither", "without", "cannot", "no longer"]]

def run(m):
    name, desc, (old, new) = m
    d = f"{W}/{name}"
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    for item in ("src", "tests", "pyproject.toml"):
        src = f"{SB}/{item}"
        (shutil.copytree if os.path.isdir(src) else shutil.copy)(src, f"{d}/{item}", **({"ignore": shutil.ignore_patterns("__pycache__")} if os.path.isdir(src) else {}))
    path = f"{d}/{CLAIMS}"
    text = open(path).read()
    assert text.count(old) == 1, (name, text.count(old))
    open(path, "w").write(text.replace(old, new))
    env = {**os.environ, "PYTHONPATH": f"{d}/src:{d}", "PYTEST_ADDOPTS": "-p no:cacheprovider", "PYTHONDONTWRITEBYTECODE": "1"}
    r = subprocess.run([PY, "-m", "pytest", "-q", "--tb=no", "-p", "no:cacheprovider", *TESTS], cwd=d, env=env, capture_output=True, text=True)
    failed = [l[len("FAILED tests/"):].split(" - ")[0] for l in r.stdout.splitlines() if l.startswith("FAILED")]
    summary = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-200:]
    shutil.rmtree(d, ignore_errors=True)
    return {"id": name, "change": desc, "caught": bool(failed), "failed": failed, "summary": summary}

if __name__ == "__main__":
    only = sys.argv[1:]
    todo = [m for m in M if not only or m[0] in only]
    os.makedirs(W, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        out = list(ex.map(run, todo))
    json.dump(out, open(f"{P}/work/fixd-F7/mutants.json", "w"), indent=1)
    for o in out:
        print(("CAUGHT  " if o["caught"] else "SURVIVED"), o["id"], "|", o["summary"], "|", o["failed"][0][:110])
