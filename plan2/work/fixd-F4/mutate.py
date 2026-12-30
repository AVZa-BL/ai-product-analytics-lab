import subprocess, sys, json, os
S = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose"
W = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixd-F4"
F = S + "/src/analyst_iv_diagnose/verify_binding.py"
orig = open(W + "/verify_binding.py.new", encoding="utf-8").read()
M = [
 ("squeeze dropped from _reads", "return [squeezed(_decimal(_plain(text, blank))) for blank in readings(text)]", "return [_decimal(_plain(text, blank)) for blank in readings(text)]"),
 ("only the first reading of a blank", "for blank in readings(text)]\n\n\ndef _found", "for blank in ('',)]\n\n\ndef _found"),
 ("_normal instead of _plain in _reads", "squeezed(_decimal(_plain(text, blank)))", "squeezed(_decimal(_normal(text, blank)))"),
 ("_decimal dropped from _reads", "squeezed(_decimal(_plain(text, blank)))", "squeezed(_plain(text, blank))"),
 ("segment names always case-sensitive", "ignore_case=letters >= 4 or any(char.islower() for char in value)", "ignore_case=False"),
 ("segment names always case-insensitive", "ignore_case=letters >= 4 or any(char.islower() for char in value)", "ignore_case=True"),
 ("four letters becomes five", "letters >= 4 or", "letters >= 5 or"),
 ("lower-case letter no longer counts", "ignore_case=letters >= 4 or any(char.islower() for char in value)", "ignore_case=letters >= 4"),
 ("segment scan on the raw text", "reads = [squeezed(_normal(text, blank)) for blank in readings(text)]", "reads = [text]"),
 ("but unguarded", "|(?:all|any\\w*|every\\w*)(?:\\s+\\w+)?\\s+but\\s+)", "|but\\s+)"),
 ("but needs no word between", "(?:all|any\\w*|every\\w*)(?:\\s+\\w+)?\\s+but\\s+", "(?:all|any\\w*|every\\w*)\\s+but\\s+"),
 ("for not allowed after a negator", ")(?:for\\s+)?\"\n)", ")\"\n)"),
 ("non- not a negator", "non[\\s-]*|(?:not|", "(?:not|"),
 ("negator words case-sensitive", 'f"(?i:{_NEGATOR}){name.pattern}"', 'f"(?:{_NEGATOR}){name.pattern}"'),
 ("complement scan dropped", "for value in sorted(own - {\"\"}):", "for value in sorted(set()):"),
 ("ISO week read as an age", "_AGE.findall(_periods(read)[0])", "_AGE.findall(read)"),
 ("Wk not an age", '(d|wk|w)([0-9]+)', '(d|w)([0-9]+)'),
 ("W not an age", '(d|wk|w)([0-9]+)', '(d|wk)([0-9]+)'),
 ("D only", '(d|wk|w)([0-9]+)', '(d)([0-9]+)'),
 ("enumeration noun not compared", 'if said["noun"] != noun:', 'if False:'),
 ("enumeration on the raw text", "said = _found(_ENUMERATION, sentence.text)", "said = _ENUMERATION.search(sentence.text)"),
 ("marginal on the raw text", "if not _found(_MARGINAL, text):", "if not _MARGINAL.search(text):"),
 ("dimension on the raw text", "if not _found(re.compile(rf\"\\b{re.escape(dim)}s?\\b\", re.IGNORECASE), text):", "if not re.search(rf\"\\b{re.escape(dim)}s?\\b\", text, re.IGNORECASE):"),
 ("effect words on the raw text", "_found(_EFFECT_WORDS, _without_quotations(text, brief))", "_EFFECT_WORDS.search(_without_quotations(text, brief))"),
 ("audience on the raw text", "if _found(_AUDIENCE, text) or _found(_SHIFTED, text):", "if _AUDIENCE.search(text) or _found(_SHIFTED, text):"),
 ("shifted toward on the raw text in _mix_rate", "if _found(_AUDIENCE, text) or _found(_SHIFTED, text):", "if _found(_AUDIENCE, text) or _SHIFTED.search(text):"),
 ("shifted toward on the raw text in _shares", "_found(_SHIFTED, sentence.text)\n        and base.value", "_SHIFTED.search(sentence.text)\n        and base.value"),
 ("reversal on the raw text", "said = _found(_REVERSAL, text)", "said = _REVERSAL.search(text)"),
 ("split words on the raw text", "if _found(pattern, text)\n    ]", "if pattern.search(text)\n    ]"),
 ("N-day on the raw text", "if found := _found(_N_DAY, sentence.text):", "if found := _N_DAY.search(sentence.text):"),
 ("lower case only, no look-alikes and no emphasis marks", "squeezed(_decimal(_plain(text, blank)))", "squeezed(_decimal(_normal(text, blank).casefold()))"),
]
only = sys.argv[1:]
results = []
try:
    for i, (name, old, new) in enumerate(M):
        if only and str(i) not in only: continue
        if orig.count(old) != 1:
            print(f"M{i} {name}: PATTERN COUNT {orig.count(old)}", flush=True); results.append((i, name, "bad pattern", None)); continue
        open(F, "w", encoding="utf-8").write(orig.replace(old, new))
        r = subprocess.run([S + "/.venv/bin/python", "-m", "pytest", "tests/test_verify_binding.py", "tests/test_rules.py", "-q", "--no-header", "--tb=no", "-p", "no:cacheprovider", "-x", "-p", "no:randomly"],
                           cwd=S, capture_output=True, text=True, env={**os.environ, "PYTEST_ADDOPTS": "-p no:cacheprovider"})
        failed = [l for l in r.stdout.splitlines() if l.startswith("FAILED")]
        caught = r.returncode != 0
        by = failed[0].split(" - ")[0].replace("FAILED ", "") if failed else None
        print(f"M{i} {name}: {'CAUGHT' if caught else 'NOT CAUGHT'} {by or ''}", flush=True)
        results.append((i, name, "caught" if caught else "not caught", by))
finally:
    open(F, "w", encoding="utf-8").write(orig)
json.dump(results, open(W + "/mutation_results.json", "w"), indent=1)
