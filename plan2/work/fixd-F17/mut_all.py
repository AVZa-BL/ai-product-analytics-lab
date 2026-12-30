import json, shutil, sys
sys.path.insert(0, ".")
from mutate import *
ORIGF = str(W / "test_figures.sandbox.orig")
ORIGC = str(W / "test_verify_claims.sandbox.orig")
ORIGE = str(W / "test_verify_evidence.sandbox.orig")
F = "src/analyst_iv_diagnose/figures.py"
C = "src/analyst_iv_diagnose/verify_claims.py"
E = "src/analyst_iv_diagnose/verify_evidence.py"
LIST = [
 ("T19", F, "return max(-exponent, 0) if isinstance(exponent, int) else 0", "return abs(exponent) if isinstance(exponent, int) else 0", "tests/test_figures.py", ORIGF, "figures.py: `_decimals_of` counts an exponent above 0 as decimals (`abs(exponent)` for `max(-exponent, 0)`)"),
 ("T19", F, "f\"&#{digits or '0'};\"", "f\"&#{digits};\"", "tests/test_figures.py", ORIGF, "figures.py: `_within_the_limit` writes a reference of zeros only with no digit (`digits` for `digits or '0'`)"),
 ("T19", F, "if len(digits) > 7 else", "if len(digits) > 6 else", "tests/test_figures.py", ORIGF, "figures.py: `_within_the_limit` writes U+FFFD for a reference of 7 digits (`> 6` for `> 7`)"),
 ("T19", F, "value = math.nan if \"e\" in written.lower() else float(f\"{written}e{power}\")", "value = float(f\"{written}e{power}\")", "tests/test_figures.py", ORIGF, "figures.py: a number with an exponent and a size word (`1.5e3 million`) is read as a figure (the nan guard of the size is dropped)"),
 ("T19", F, "decimals=points.decimals + 2)", "decimals=points.decimals + 3)", "tests/test_figures.py", ORIGF, "figures.py: `_as_fraction` writes one decimal more than the percentage (`+ 3` for `+ 2`)"),
 ("T19", F, 'if number["sign"] in ("-", _MINUS):', 'if number["sign"] == _MINUS:', "tests/test_figures.py", ORIGF, "figures.py: a cell with a hyphen-minus (`-5`) is no negative number (the sign is read only when it is U+2212)"),
 ("T19", F, "if len(text) <= _LONGEST_NUMBER:", "if len(text) < _LONGEST_NUMBER:", "tests/test_figures.py", ORIGF, "figures.py: a cell of 80 digits is text (`<` for `<=` the longest number)"),
 ("T19", F, "[0-9][0-9,.{_APOSTROPHES}\\s]*[0-9]", "[0-9][0-9A-Z,.{_APOSTROPHES}\\s]*[0-9]", "tests/test_figures.py", ORIGF, "figures.py: a letter between digits (`24X7`) is read as a number format"),
 ("T36", C, "if rest > 0", "if rest >= 0", "tests/test_verify_claims.py", ORIGC, "verify_claims.py: `_quoted` counts the rest of the words when it is 0 (`>= 0` for `> 0`)"),
 ("T36", C, "if rest > 0", "if rest > 1", "tests/test_verify_claims.py", ORIGC, "verify_claims.py: `_quoted` counts the rest of the words only when it is above 1 (`> 1` for `> 0`)"),
 ("T36", C, 'return run[0] if before.isalnum() and after.isalnum() else " " * len(run[0])', 'return "" if before.isalnum() and after.isalnum() else " " * len(run[0])', "tests/test_verify_claims.py", ORIGC, "verify_claims.py: `_unmarked` joins the parts of a name with underscores (`ca_used` is read as `caused`)"),
 ("T36", C, "(?!(?:to|out)(?!\\w))\\w+){{0,3}}?", "(?!(?:to|out)(?!\\w))[^\\W_]+){{0,3}}?", "tests/test_verify_claims.py", ORIGC, "verify_claims.py: a name with an underscore is no word of a gap (`a_b` is two words, so `largest a_b test rise` is no phrase; `[^\\W_]+` for `\\w+`)"),
 ("T18", E, "if rest > 0", "if rest >= 0", "tests/test_verify_evidence.py", ORIGE, "verify_evidence.py: `_ids` counts the rest of the ids when it is 0 (`>= 0` for `> 0`)"),
 ("T18", E, "if rest > 0", "if rest > 1", "tests/test_verify_evidence.py", ORIGE, "verify_evidence.py: `_ids` counts the rest of the ids only when it is above 1 (`> 1` for `> 0`)"),
]
which = sys.argv[1:]
out = []
for i, (task, rel, old, new, test, orig, change) in enumerate(LIST):
    if which and str(i) not in which: continue
    fresh()
    f = M / rel
    t = f.read_text(encoding="utf-8")
    if t.count(old) != 1:
        print(i, "COUNT", t.count(old), old); continue
    f.write_text(t.replace(old, new), encoding="utf-8")
    last, failed = run([test])
    shutil.copy(orig, M / test)
    olast, ofailed = run([test])
    rec = dict(i=i, task=task, change=change, new=last, failed=[l.split(" ")[1] for l in failed], old=olast)
    print(json.dumps(rec)[:700], flush=True)
    out.append(rec)
json.dump(out, open(W / f"mut_all{'_' + '_'.join(which) if which else ''}.json", "w"), indent=1)
