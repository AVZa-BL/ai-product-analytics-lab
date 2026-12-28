"""Apply each hand-made change to a copy of the project, run the selected tests, record the first
test that fails. Usage: python mutate.py [name-prefix]  (writes mutations.json beside it)."""
import json
import os
import subprocess
import sys
from pathlib import Path

P = Path(os.environ["P"])
W = P / "work" / "T30"
TREE = W / "mutree"
SRC = TREE / "src" / "analyst_iv_diagnose"
B, C, F = "verify_binding.py", "verify_claims.py", "verify_figures.py"
SELECT = ["tests/test_event_frames.py", "tests/test_rules.py", "tests/test_each_form.py",
          "tests/test_claims_b.py"]
K = "frames or singling_out or absence_forms or classes"

M = [
 # --- verify_binding: the shape of a sentence about an event
 ("F1 frame never read", B, 'rf"is dated (?P<date>{_DATE})(?!\\w)"', 'rf"is dated! (?P<date>{_DATE})(?!\\w)"', "the frame `is dated <date>` is no longer recognised"),
 ("F6 reads before", B, 'after the onset of "\n        rf"(?P<series>', 'before the onset of "\n        rf"(?P<series>', "F6 reads `before the onset of` where it read `after the onset of`"),
 ("lag 0 is read as F3", B, "right = lag is not None and lag >= 1", "right = lag is not None and lag >= 0", "F3 with `precedes` is allowed at a lag of 0"),
 ("zero form at a negative lag", B, "right = lag == 0", "right = lag is not None and lag <= 0", "the onset-day form is allowed at a negative lag"),
 ("F6 at a lag of 0", B, "right = lag is not None and lag < 0", "right = lag is not None and lag <= 0", "F6 is allowed at a lag of 0"),
 ("F6 figure not the magnitude", B, 'form, need, sign = "F6", "a lag below 0", -1', 'form, need, sign = "F6", "a lag below 0", 1', "F6 compares its figure with the signed lag, not its magnitude"),
 ("day after the figure 1", B, 'right = "day" if int(figure) == 1 else "days"', 'right = "days"', "`days` is right after every figure, 1 included"),
 ("days of the window not read", B, '    lines += _day("the window of L days", str(given["l"]), str(given["ld"]))\n', "", "the `day` or `days` after L is not read"),
 ("days checked not read", B, '    lines += _day("the days checked", str(given["b"]), str(given["bd"]))\n', "", "the `day` or `days` after the days checked is not read"),
 ("date not read", B, "def _date(reading: _Reading, written: str) -> list[_Line]:\n", "def _date(reading: _Reading, written: str) -> list[_Line]:\n    return []\n", "the date of a frame is not read against the event's"),
 ("scope not read", B, 'if given["scope"] == event.scope:', "if True:", "the scope of F2 is not read against the event's"),
 ("series not read", B, 'if given["series"] != wanted:', "if False:", "the series of a lag frame is not read against the relation's"),
 ("series of the total", B, "next((s for s in (sentence.segment, \"all\") if s in segs)", "next((s for s in (\"all\",) if s in segs)", "the series is the total whatever segment the sentence declares"),
 ("no lag entry is no problem", B, 'if entry is None or entry.withheld or entry.value is None:\n        return [("D13", f"frame slot: {what} has no entry in the ledger to be read against")]', "if entry is None or entry.withheld or entry.value is None:\n        return []", "a figure with no entry to read against passes"),
 ("events listed not read", B, '("the number of listed events", "n", reading.entry("coverage", stat="events_listed")),', '', "the number of listed events (N) is not read"),
 ("K1 not read", B, '("the events within L days before the onset", "k1", reading.count("n_in_L")),', '', "the events within L days (K1) are not read"),
 ("L not read", B, '("L", "l", reading.entry("parameters", name="L", stat="value")),', '', "L is not read"),
 ("K2 not read", B, '("the events in a scope that moved", "k2", reading.count("n_window_scope")),', '', "the events in a scope that moved (K2) are not read"),
 ("at least K1 not read", B, '("the events that `at least` repeats", "k1b", reading.count("n_in_L")),', '', "the figure after `at least` is not read"),
 ("A read from the days checked", B, 'reading.count("n_days_at_least")', 'reading.count("n_days_checked")', "A is read from the days checked"),
 ("B not read", B, '("the days checked", "b", reading.count("n_days_checked")),', '', "the days checked (B) are not read"),
 ("level of F3 not needed", B, 'if used & {"F3", "F4"}:', 'if used & {"F4"}:', "F3 does not need the evidence level 1"),
 ("level of F4 not needed", B, 'if used & {"F3", "F4"}:', 'if used & {"F3"}:', "F4 does not need the evidence level 1"),
 ("level of F6 needed", B, 'if used & {"F3", "F4"}:', 'if used & {"F3", "F4", "F6"}:', "F6 needs the evidence level 1"),
 ("scope moved not needed", B, 'for stat in ("in_window", "scope_moved"):', 'for stat in ("in_window",):', "the evidence level does not read scope_moved"),
 ("in window not needed", B, 'for stat in ("in_window", "scope_moved"):', 'for stat in ("scope_moved",):', "the evidence level does not read in_window"),
 ("kind noun not allowed", B, 'noun = f"(?i:the {re.escape(event.kind)}) " if event.kind else ""', 'noun = ""', "`The release` may no longer stand before the name"),
 ("an article may stand", B, 'noun = f"(?i:the {re.escape(event.kind)}) " if event.kind else ""', 'noun = f"(?i:an?|the) {re.escape(event.kind)} "', "`A release` may stand before the name"),
 ("any noun may stand", B, 'noun = f"(?i:the {re.escape(event.kind)}) " if event.kind else ""', 'noun = r"(?i:the \\w+) "', "`The` and any noun may stand before the name"),
 ("apposition of any words", B, "if foreign := [w for w in words if w not in event.words | _SMALL]:", "if foreign := []:", "an apposition may hold any words"),
 ("apposition small words", B, '_SMALL: Final = frozenset({"a", "an", "the", "with", "and", "of", "for", "in", "on", "to"})', '_SMALL: Final = frozenset()', "an apposition may hold no small words"),
 ("apposition kind words", B, 'words = frozenset(_WORD.findall(f"{kind} {fields[-1]}".casefold()))', 'words = frozenset(_WORD.findall(f"{fields[-1]}".casefold()))', "the kind of the event is no word of its apposition"),
 ("but joins", B, '_JOIN: Final = re.compile(r"\\s*[,;]\\s*|\\s+and\\s+")', '_JOIN: Final = re.compile(r"\\s*[,;]\\s*|\\s+(?:and|but)\\s+")', "`but` joins two frames"),
 ("semicolon does not join", B, '_JOIN: Final = re.compile(r"\\s*[,;]\\s*|\\s+and\\s+")', '_JOIN: Final = re.compile(r"\\s*,\\s*|\\s+and\\s+")', "a semicolon does not join two frames"),
 ("comma does not join", B, '_JOIN: Final = re.compile(r"\\s*[,;]\\s*|\\s+and\\s+")', '_JOIN: Final = re.compile(r"\\s*;\\s*|\\s+and\\s+")', "a comma does not join two frames"),
 ("level of F1 needed", B, 'if used & {"F3", "F4"}:', 'if used & {"F1", "F3", "F4"}:', "F1 needs the evidence level 1"),
 ("last full stop kept", B, '.removesuffix(".")', '', "the full stop at the end is not taken off before the frames are read"),
 ("installs clause not read", B, "if clause is None or not (_NOT_READ.fullmatch(clause) or _INSTALLS.fullmatch(clause)):", "if False:", "the clause for the installs is not read"),
 ("installs clause optional", B, "if clause is None or not (", "if clause is not None and not (", "the clause for the installs may be left out"),
 ("installs fall and above", B, "(?:fell [0-9][0-9.,]*\\s*% and were below|rose [0-9][0-9.,]*\\s*% and were \"\n    rf\"above)", "(?:fell|rose) [0-9][0-9.,]*\\s*% and were (?:below|\"\n    rf\"above)", "an installs statement may fall and be above"),
 ("tail of F4 any words", B, 'r"(?:(?P<installs>.+?); )?a cause that is not logged cannot be found(?!\\w)",', 'r"(?:(?P<installs>.+?); )?.*(?!\\w)",', "the last words of F4 may be any words"),
 ("only declared events", B, 'ids = ids or [c.keys["ev"] for c in cited if c.family == "event"]', "pass", "a sentence that cites an event entry and declares none is not read"),
 ("names do not count", B, 'ids = [sentence.event] if sentence.event is not None else sorted(written)', 'ids = [sentence.event] if sentence.event is not None else []', "a sentence that writes an event name and declares none is not read"),
 ("hypothesis read too", B, 'if sentence.kind not in ("describes", "coincides"):\n        return []\n    ids =', 'if sentence.kind not in ("describes", "coincides", "hypothesis"):\n        return []\n    ids =', "a hypothesis is read frame by frame too"),
 ("accounts read too", B, 'if sentence.kind not in ("describes", "coincides"):\n        return []\n    ids =', 'if sentence.kind not in ("describes", "coincides", "accounts"):\n        return []\n    ids =', "a sentence of kind accounts is read frame by frame too"),
 ("only describes read", B, 'if sentence.kind not in ("describes", "coincides"):\n        return []\n    ids =', 'if sentence.kind not in ("describes",):\n        return []\n    ids =', "a sentence of kind coincides is not read frame by frame"),
 # --- verify_claims
 ("precedes not a coincidence word", C, '"coincides with", "coincide with", "is consistent with", "is one of", "precedes",\n        ),\n    ),\n    "singling_out"', '"coincides with", "coincide with", "is consistent with", "is one of",\n        ),\n    ),\n    "singling_out"', "`precedes` is dropped from the coincidence words"),
 ("is one of not a coincidence word", C, '_COINCIDENCE: Final = (\n    "coincides with",\n    "coincide with",\n    "is consistent with",\n    "is one of",\n    "precedes",\n)', '_COINCIDENCE: Final = (\n    "coincides with",\n    "coincide with",\n    "is consistent with",\n    "precedes",\n)', "`is one of` is searched as no coincidence word"),
 ("is consistent with is no coincidence word", C, '_COINCIDENCE: Final = (\n    "coincides with",\n    "coincide with",\n    "is consistent with",\n    "is one of",\n    "precedes",\n)', '_COINCIDENCE: Final = (\n    "coincides with",\n    "coincide with",\n    "is one of",\n    "precedes",\n)', "`is consistent with` is searched as a share word, not a coincidence word"),
 ("coincidence words in any kind", C, 'if sentence.kind != "accounts":\n            lead = f"{what} in kind {sentence.kind}"', 'if sentence.kind not in ("accounts", "describes"):\n            lead = f"{what} in kind {sentence.kind}"', "a coincidence or share word is allowed in kind describes"),
 ("F3 head not registered", C, 'r"(?<!\\w)(?:precedes\\s+the\\s+onset\\s+of|', 'r"(?<!\\w)(?:', "`precedes the onset of` is no registered phrase"),
 ("F4 head not registered", C, '|is\\s+one\\s+of\\s+[0-9]+\\s+listed\\s+events"', '"', "`is one of N listed events` is no registered phrase"),
 ("F6 not registered", C, '|[0-9]+\\s+days?\\s+after\\s+the\\s+onset\\s+of"', '"', "`N days after the onset of` is no registered phrase"),
 ("frames registered everywhere", C, "    if _about_an_event(sentence, entries):\n        plain = _FRAME_PHRASES.sub(\" \", plain)", "    plain = _FRAME_PHRASES.sub(\" \", plain)", "the frame phrases are registered in every sentence"),
 ("event is declared only", C, 'return sentence.event is not None or any(family_of(e.location) == "event" for e in entries)', 'return sentence.event is not None', "a sentence is about an event only when it declares one"),
 ("event is cited only", C, 'return sentence.event is not None or any(family_of(e.location) == "event" for e in entries)', 'return any(family_of(e.location) == "event" for e in entries)', "a sentence is about an event only when it cites an event entry"),
 ("singling out only elsewhere", C, '        return _said("singling", "D13", _words("singling", plain, own))', '        return _said("singling", "D13", _words("the only", plain, own))', "an event sentence refuses `the only` and no other singling-out word"),
 ("enumeration not exempt", C, '_words("the only", _ENUMERATION.sub(" ", plain), own)', '_words("the only", plain, own)', "the enumeration of D5 is refused as `the only`"),
 ("the only never refused", C, '    return _said("singling", "D13", _words("the only", _ENUMERATION.sub(" ", plain), own))', '    return []', "`the only` is refused in no sentence outside an event"),
 ("own words not exempt", C, '        return _said("singling", "D13", _words("singling", plain, own))', '        return _said("singling", "D13", _words("singling", plain, " "))', "a word the cited event writes itself is a singling-out word"),
 ("lone not listed", C, '"only", "sole", "single", "alone", "no other", "uniquely", "unique", "lone"', '"only", "sole", "single", "alone", "no other", "uniquely", "unique"', "`lone` is dropped from the singling-out words"),
 ("absence of any count", C, "if counts and all(e.value == 0 for e in counts):", "if counts:", "an absence form is allowed when the count of the onset day is cited, whatever it reads"),
 ("absence needs no count", C, "if counts and all(e.value == 0 for e in counts):", "if not counts or all(e.value == 0 for e in counts):", "an absence form is allowed when no count of the onset day is cited"),
 ("no logged not listed", C, '"nothing in the log", "the log has no", "no logged",', '"nothing in the log", "the log has no",', "`no logged` is dropped from the absence forms"),
 # --- verify_figures
 ("at least read as a hedge", F, '(re.compile(r"(?<=\\bfilter names )at least\\s+", re.IGNORECASE), ""),', '', "`names at least 2` of F4 is judged as a hedge"),
 ("after the onset read as positive", F, '    (re.compile(r"(?<![\\w.-])([0-9]+)(?= days? after the onset of\\b)", re.IGNORECASE), r"-\\1"),\n', '', "the days of F6 are compared with the signed lag"),
 ("every day count negative", F, '(?= days? after the onset of\\b)", re.IGNORECASE), r"-\\1")', '(?= days?\\b)", re.IGNORECASE), r"-\\1")', "every count of days is read as negative"),
]

from m2 import M2  # noqa: E402

M = M + M2


def run(prefix):
    results = []
    sel = [m for m in M if m[0].startswith(prefix)] if prefix else M
    env = dict(os.environ, PYTHONPATH=f"{TREE}/src:{TREE}", PYTEST_ADDOPTS="-p no:cacheprovider", PYTHONDONTWRITEBYTECODE="1")
    py = str(P / "sandbox2" / "analyst-iv-diagnose" / ".venv" / "bin" / "python")
    for name, fname, old, new, change in sel:
        path = SRC / fname
        original = path.read_text()
        if original.count(old) != 1:
            results.append({"name": name, "change": change, "caught_by": f"NOT APPLIED ({original.count(old)} matches)", "caught": False})
            print("NOT APPLIED", name, original.count(old), flush=True)
            continue
        path.write_text(original.replace(old, new))
        try:
            out = subprocess.run([py, "-m", "pytest", *SELECT, "-q", "-k", K, "--tb=no", "-rfE"], cwd=TREE, env=env, capture_output=True, text=True, timeout=900)
        finally:
            path.write_text(original)
        failed = [line.split(" ", 1)[1].split(" - ")[0] for line in out.stdout.splitlines() if line.startswith("FAILED")]
        errors = [line for line in out.stdout.splitlines() if line.startswith("ERROR")]
        if errors:
            results.append({"name": name, "change": change, "caught_by": "INVALID: " + errors[0], "caught": False, "failed": []})
            print("INVALID", name, errors[0], flush=True)
            continue
        caught = bool(failed)
        by = failed[0] if failed else "none: " + out.stdout.strip().splitlines()[-1]
        results.append({"name": name, "change": change, "caught_by": by, "caught": caught, "failed": failed})
        print("CAUGHT" if caught else "MISSED", name, "|", by, f"({len(failed)} failing)", flush=True)
    return results

if __name__ == "__main__":
    prefix = sys.argv[1] if len(sys.argv) > 1 else ""
    res = run(prefix)
    out = W / ("mutation_runs.json" if not prefix else f"mutation_runs_{prefix.replace(' ', '_')}.json")
    out.write_text(json.dumps(res, indent=2) + "\n")
