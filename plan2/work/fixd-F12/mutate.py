"""Each mutant runs in its own copy of src and tests; prints CAUGHT with the first failing tests."""
import shutil, subprocess, sys, tempfile, os
from concurrent.futures import ThreadPoolExecutor

P = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2"
S = P + "/sandbox2/analyst-iv-diagnose"
W = P + "/work/fixd-F12"
DOCX = "src/analyst_iv_diagnose/readers/docx.py"
TABLE = "src/analyst_iv_diagnose/readers/table.py"
LEDGER = "src/analyst_iv_diagnose/ledger.py"
TEXT = "src/analyst_iv_diagnose/readers/text.py"
TESTS = ["tests/test_reader_docx.py", "tests/test_reader_table.py", "tests/test_ledger.py"]

M = [
 ("M1 hidden: vanish only", DOCX, '_HIDDEN = ("vanish", "specVanish", "webHidden")', '_HIDDEN = ("vanish",)'),
 ("M2 hidden: no webHidden", DOCX, '_HIDDEN = ("vanish", "specVanish", "webHidden")', '_HIDDEN = ("vanish", "specVanish")'),
 ("M3 hidden: no specVanish", DOCX, '_HIDDEN = ("vanish", "specVanish", "webHidden")', '_HIDDEN = ("vanish", "webHidden")'),
 ("M4 new marks refused whatever their value", DOCX,
  '''    if any(
        mark.get(_W + "val") not in ("0", "false", "off")
        for tag in _HIDDEN
        for mark in root.iter(_W + tag)
    ):''',
  '''    if any(
        mark.get(_W + "val") not in ("0", "false", "off") or tag != "vanish"
        for tag in _HIDDEN
        for mark in root.iter(_W + tag)
    ):'''),
 ("M5 hidden: a switched-off mark is hidden (value not read)", DOCX,
  'mark.get(_W + "val") not in ("0", "false", "off")\n        for tag', 'True\n        for tag'),
 ("M6 hidden: only a mark inside a run", DOCX,
  "for mark in root.iter(_W + tag)\n    ):", "for run in root.iter(_W + \"r\") for mark in run.iter(_W + tag)\n    ):"),
 ("M7 no tab", DOCX, '("tab", "ptab", "br", "cr")', '("ptab", "br", "cr")'),
 ("M8 no ptab", DOCX, '("tab", "ptab", "br", "cr")', '("tab", "br", "cr")'),
 ("M9 no br", DOCX, '("tab", "ptab", "br", "cr")', '("tab", "ptab", "cr")'),
 ("M10 no cr", DOCX, '("tab", "ptab", "br", "cr")', '("tab", "ptab", "br")'),
 ("M11 no-break hyphen read as nothing", DOCX, '{f"{_W}noBreakHyphen": "-"}', '{f"{_W}noBreakHyphen": ""}'),
 ("M12 no-break hyphen read as a space", DOCX, '{f"{_W}noBreakHyphen": "-"}', '{f"{_W}noBreakHyphen": " "}'),
 ("M13 a line break is a line feed", DOCX, '{f"{_W}{tag}": " " for tag in ("tab", "ptab", "br", "cr")}',
  '{f"{_W}{tag}": " " for tag in ("tab", "ptab", "cr")} | {f"{_W}br": "\\n"}'),
 ("M14 every element of the paragraph counts (tab stops)", DOCX,
  'for run in node.iter(f"{_W}r")\n            for part in run', 'for part in node.iter()\n            for run in [0]'),
 ("M15 content control not looked through (body)", DOCX, 'for child in _through(body, "p", "tbl") if body is not None else ():',
  'for child in body if body is not None else ():'),
 ("M16 content control not looked through (row)", DOCX, 'enumerate(_through(child, "tr"), start=1)', 'enumerate(child.findall(f"{_W}tr"), start=1)'),
 ("M17 content control not looked through (cell)", DOCX, 'enumerate(_through(row, "tc"), start=1)', 'enumerate(row.findall(f"{_W}tc"), start=1)'),
 ("M18 content controls not looked through inside each other", DOCX, "yield from _through(content, *tags)",
  "yield from (c for c in content if c.tag.removeprefix(_W) in tags)"),
 ("M19 sdt read through its properties, not its content", DOCX, 'child.find(f"{_W}sdtContent")', 'child.find(f"{_W}sdtPr")'),
 ("M20 runs joined with a space (#22)", DOCX, '''    return "".join(
            (part.text or "") if part.tag == f"{_W}t" else _CHARS.get(part.tag, "")
            for run in node.iter(f"{_W}r")
            for part in run
        )''', '''    return " ".join(
            (part.text or "") if part.tag == f"{_W}t" else _CHARS.get(part.tag, "")
            for run in node.iter(f"{_W}r")
            for part in run
        )'''),
 ("M21 cell paragraphs joined without a break (#23)", DOCX, 'text = "\\n".join(words(p) for p in cell.iter(f"{_W}p"))', 'text = "".join(words(p) for p in cell.iter(f"{_W}p"))'),
 ("M22 text not cleaned, only stripped (#21)", DOCX, "if text := clean_text(text):", "if text := text.strip():"),
 ("M23 no body read as a body (#24)", DOCX, 'for child in _through(body, "p", "tbl") if body is not None else ():', 'for child in _through(body, "p", "tbl"):'),
 ("M24 tab is no delimiter (#26)", TABLE, '(";", "semicolon"), ("\\t", "tab"), ("|", "pipe")', '(";", "semicolon"), ("|", "pipe")'),
 ("M25 pipe is no delimiter (#27)", TABLE, '(";", "semicolon"), ("\\t", "tab"), ("|", "pipe")', '(";", "semicolon"), ("\\t", "tab")'),
 ("M26 fact not frozen (#8)", LEDGER, "@dataclass(frozen=True, kw_only=True)\nclass Fact", "@dataclass(kw_only=True)\nclass Fact"),
]

def run(m):
    name, rel, old, new = m
    d = tempfile.mkdtemp(prefix="mut-", dir=W)
    try:
        for part in ("src", "tests", "pyproject.toml"):
            src = os.path.join(S, part)
            (shutil.copytree if os.path.isdir(src) else shutil.copy)(src, os.path.join(d, part), **({"ignore": shutil.ignore_patterns("__pycache__", "*.egg-info")} if os.path.isdir(src) else {}))
        f = os.path.join(d, rel)
        t = open(f).read()
        n = t.count(old)
        if n != 1:
            return name, f"BAD-OLD ({n})", ""
        open(f, "w").write(t.replace(old, new))
        env = dict(os.environ, PYTHONPATH=f"{d}/src:{d}", PYTEST_ADDOPTS="-p no:cacheprovider")
        r = subprocess.run([f"{S}/.venv/bin/python", "-m", "pytest", "-q", "--no-header", "-p", "no:cacheprovider"] + TESTS, cwd=d, env=env, capture_output=True, text=True)
        out = r.stdout.strip().splitlines()
        fails = [l for l in out if l.startswith("FAILED")]
        return name, ("SURVIVED" if r.returncode == 0 else "CAUGHT"), f"{len(fails)} failed; " + " | ".join(x[7:130] for x in fails[:2])
    finally:
        shutil.rmtree(d, ignore_errors=True)

only = sys.argv[1:]
with ThreadPoolExecutor(4) as ex:
    for name, verdict, info in ex.map(run, [m for m in M if not only or m[0].split()[0] in only]):
        print(f"{verdict:9} {name}  [{info}]", flush=True)
