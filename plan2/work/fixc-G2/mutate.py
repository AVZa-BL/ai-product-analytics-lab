import json, subprocess, sys
from pathlib import Path

PROJ = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
SRC = PROJ / "src/analyst_iv_diagnose"
OUT = Path(__file__).parent / "mutation_results.json"
C, B = "verify_claims.py", "verify_binding.py"

MUTS = [
    ("the cell state is not read (provisional cells pass)", C,
     "if state is not None and state.text in _UNOBSERVED:", "if False:"),
    ("the cell state is read for the wording only, not for its negation", C,
     "if state is not None and state.text in _UNOBSERVED:",
     "if not denied and state is not None and state.text in _UNOBSERVED:"),
    ("the sign test is turned round (wording needs an interval that holds 0)", C,
     ") == denied:", ") != denied:"),
    ("only the upper end is read for the sign", C,
     "(Fraction(low.text) > 0 or Fraction(high.text) < 0) == denied",
     "(Fraction(high.text) < 0) == denied"),
    ("only the lower end is read for the sign", C,
     "(Fraction(low.text) > 0 or Fraction(high.text) < 0) == denied",
     "(Fraction(low.text) > 0) == denied"),
    ("the interval entries of any segment stand for the declared one", C,
     '        and parse(e.location).keys["seg"] == segment\n', ""),
    ("not-hyphen-distinguishable is read as the positive wording", C,
     "(?:not[\\s-]+)?distinguishable", "(?:not\\s+)?distinguishable"),
    ("the first number of a looks phrase is not compared", C,
     '(("K", "k"), ("M", "m"))', '(("M", "m"),)'),
    ("the second number of a looks phrase is not compared", C,
     '(("K", "k"), ("M", "m"))', '(("K", "k"),)'),
    ("the two numbers are compared the wrong way round", C,
     "entry = looks.get(stat)", 'entry = looks.get("m" if stat == "k" else "k")'),
    ("a phrase that cites both looks entries is not compared with them", C,
     '        if kind == "looks":\n            for slot',
     '        if kind == "looks" and counted:\n            continue\n        if kind == "looks":\n            for slot'),
    ("the written effect words do not trigger D10 in the word classes", C,
     "about = _effect_cited(entries) or _EFFECT_WORDS.search(plain) is not None",
     "about = _effect_cited(entries)"),
    ("the written effect words are only the mix ones in the word classes", C,
     '_EFFECT_WORDS: Final = _pattern(("mix effect", "mix effects", "rate effect", "rate effects"))',
     '_EFFECT_WORDS: Final = _pattern(("mix effect", "mix effects"))'),
    ("the written effect words are only singular in the word classes", C,
     '_EFFECT_WORDS: Final = _pattern(("mix effect", "mix effects", "rate effect", "rate effects"))',
     '_EFFECT_WORDS: Final = _pattern(("mix effect", "rate effect"))'),
    ("the written effect words do not trigger the D10 binding rules", B,
     "if effects or _EFFECT_WORDS.search(_without_quotations(text, brief)):", "if effects:"),
    ("the binding trigger reads only the singular", B,
     'r"\\b(?:mix|rate)\\s+effects?\\b"', 'r"\\b(?:mix|rate)\\s+effect\\b"'),
    ("the binding trigger is case sensitive", B,
     'r"\\b(?:mix|rate)\\s+effects?\\b", re.IGNORECASE', 'r"\\b(?:mix|rate)\\s+effects?\\b"'),
    ("the binding trigger reads only the mix effect", B,
     'r"\\b(?:mix|rate)\\s+effects?\\b"', 'r"\\bmix\\s+effects?\\b"'),
    ("the binding trigger reads the words of the brief that the sentence quotes", B,
     "_EFFECT_WORDS.search(_without_quotations(text, brief))", "_EFFECT_WORDS.search(text)"),
    ("a withheld end of the interval is read for its sign", C,
     "if low.value is not None and high.value is not None:  # a withheld end says nothing", "if True:"),
]
only = sys.argv[1:] 
results = json.loads(OUT.read_text()) if OUT.exists() else {}
for i, (label, name, old, new) in enumerate(MUTS):
    if only and str(i) not in only:
        continue
    path = SRC / name
    original = path.read_bytes()
    text = original.decode()
    assert text.count(old) == 1, (i, label, text.count(old))
    path.write_bytes(text.replace(old, new).encode())
    try:
        run = subprocess.run(
            [str(PROJ / ".venv/bin/python"), "-m", "pytest", "-p", "no:cacheprovider", "-q", "-x",
             "--tb=no", "-rf", "tests/test_retention_words.py", "tests/test_verify_claims.py",
             "tests/test_rules.py", "tests/test_verify_binding.py"],
            cwd=PROJ, capture_output=True, text=True,
        )
    finally:
        path.write_bytes(original)
    failed = [l for l in run.stdout.splitlines() if l.startswith("FAILED")]
    results[str(i)] = {"label": label, "caught": bool(failed) and run.returncode == 1,
                       "by": failed[0][7:].split(" - ")[0] if failed else None,
                       "tail": run.stdout.strip().splitlines()[-1]}
    print(i, results[str(i)]["caught"], results[str(i)]["by"] or results[str(i)]["tail"], flush=True)
    OUT.write_text(json.dumps(results, indent=1))
