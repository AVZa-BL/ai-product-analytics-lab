import re, subprocess, sys
from pathlib import Path
B = Path(__file__).parent
BREAKS = [
 ("drop the Hangul filler range", "figures.py", "        (0x115F, 0x1160),  # Hangul choseong and jungseong fillers\n", ""),
 ("readings returns only ('',)", "figures.py", '    return ("", " ") if any(map(is_blank, _folded(text))) else ("",)', '    return ("",)'),
 ("verify_figures reads readings(text)[:1]", "verify_figures.py", "for blank in readings(text):", "for blank in readings(text)[:1]:"),
 ("readings returns only (' ',) when blank", "figures.py", '    return ("", " ") if any(map(is_blank, _folded(text))) else ("",)', '    return (" ",) if any(map(is_blank, _folded(text))) else ("",)'),
 ("Braille read as nothing by default", "figures.py", 'read_as = " " if char == _BRAILLE_BLANK else ""', 'read_as = ""'),
]
for copy in sys.argv[1:]:
    root = B/copy/"analyst-iv-diagnose/src/analyst_iv_diagnose"
    for label, f, old, new in BREAKS:
        p = root/f; cur = p.read_text(); assert cur.count(old) == 1, (label, cur.count(old))
        p.write_text(cur.replace(old, new))
        try:
            out = subprocess.run([str(B/"rv.sh"), copy, "tests/test_figures.py", "tests/test_verify_figures.py", "-q", "--tb=no", "-rf"], capture_output=True, text=True).stdout
        finally:
            p.write_text(cur)
        failed = re.findall(r"^FAILED (\S+)", out, re.M)
        fig = sum(f.startswith("tests/test_figures.py") for f in failed); grid = sum("draws_as_nothing_is_read" in f for f in failed)
        print(f"{copy} | {label}: {len(failed)} failed (test_figures {fig}, grid {grid}, other {len(failed)-fig-grid})", flush=True)
