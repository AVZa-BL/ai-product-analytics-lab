"""R2-01 skeptic probe 3: does ANYTHING else in a broad set of test files catch a sink-local partial escape when the
28 non-block-markers battery rows are deselected? usage: python mut3.py <copydir> sink:kind,sink:kind,..."""
import json, os, re, subprocess, sys
from pathlib import Path
V = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T32/tests-verify")
COPY = V / sys.argv[1]
PY = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/.venv/bin/python"
TABLES = COPY / "src" / "analyst_iv_diagnose" / "tables.py"
ORIG = TABLES.read_text()
WA = '''

import os as _os
import html as _html


def _weak_a(text):
    kind = _os.environ["WEAK_KIND"]
    if kind == "bar":
        return text.replace("|", "\\\\|")
    if kind == "flat_bar":
        return " ".join(text.split()).replace("|", "\\\\|")
    if kind == "controls":
        return _controls(text)
    if kind == "controls_bar":
        return _controls(text).replace("|", "\\\\|")
    if kind == "core_marks":  # a hand-made class that leaves out ~ & @ $ _ :// www.
        t = re.sub(r"([\\\\`*\\[\\]<>|])", lambda m: "\\\\" + m.group(1), text.strip())
        t = _LEAD.sub(lambda f: _protect(f.group()), t)
        return _controls(t)
    if kind == "core_marks_no_amp_dollar_at":
        t = re.sub(r"([\\\\`*~\\[\\]<>|])", lambda m: "\\\\" + m.group(1), text.strip())
        t = _LEAD.sub(lambda f: _protect(f.group()), t)
        return _controls(t)
    if kind == "html_escape":
        return _controls(_html.escape(text))
    if kind == "code_span":
        return code_span(text)
    if kind == "no_gfm_autolinks":  # _MARKS without the colon of :// , the dot of www. , @ and $
        t = re.sub(r"[\\\\`*~\\[\\]<>|&]|(?<![^\\W_])_|_(?![^\\W_])", lambda m: "\\\\" + m.group(), text.strip())
        t = _LEAD.sub(lambda f: _protect(f.group()), t)
        return _controls(t)
    if kind == "no_amp":
        t = re.sub(r"[\\\\`*~\\[\\]<>|@$]|(?<![^\\W_])_|_(?![^\\W_])|:(?=//)|(?<=www)\\.", lambda m: "\\\\" + m.group(), text.strip())
        t = _LEAD.sub(lambda f: _protect(f.group()), t)
        return _controls(t)
    if kind == "no_underscore_tilde":
        t = re.sub(r"[\\\\`*\\[\\]<>|&@$]|:(?=//)|(?<=www)\\.", lambda m: "\\\\" + m.group(), text.strip())
        t = _LEAD.sub(lambda f: _protect(f.group()), t)
        return _controls(t)
    if kind == "no_controls_blank":  # controls handled for ASCII only
        t = _MARKS.sub(lambda m: "\\\\" + m.group(), text.strip())
        t = _LEAD.sub(lambda f: _protect(f.group()), t)
        return "".join(_escape(c) if ord(c) < 0x20 or ord(c) == 0x7f else c for c in t)
    if kind == "ctrl_no_unicode_breaks":  # controls and surrogates only, no Zl/Zp/blank-looking
        t = _MARKS.sub(lambda m: "\\\\" + m.group(), text.strip())
        t = _LEAD.sub(lambda f: _protect(f.group()), t)
        return "".join(_escape(c) if unicodedata.category(c) in ("Cc", "Cs") else c for c in t)
    raise SystemExit(kind)
'''
WB = '''



def _weak_b(text):
    kind = _os.environ["WEAK_KIND"]
    base = escape_prose(text)
    if kind == "double_bar":
        return base.replace("|", "\\\\|")
    table = {
        "unescape_amp": ("\\\\&", "&"),
        "unescape_dollar": ("\\\\$", "$"),
        "unescape_at": ("\\\\@", "@"),
        "unescape_tilde": ("\\\\~", "~"),
        "unescape_underscore": ("\\\\_", "_"),
        "unescape_backtick": ("\\\\`", "`"),
        "unescape_lt": ("\\\\<", "<"),
        "unescape_gt": ("\\\\>", ">"),
        "unescape_star": ("\\\\*", "*"),
        "unescape_lbracket": ("\\\\[", "["),
        "unescape_colon": ("\\\\:", ":"),
        "unescape_bar": ("\\\\|", "|"),
        "unescape_backslash": ("\\\\\\\\", "\\\\"),
    }
    old, new = table[kind]
    return base.replace(old, new)
'''
SINKS = {
    "events_all": ("*(escape_prose(text) for text in (ev, days, kind, scope, name)),", "*(_weak(text) for text in (ev, days, kind, scope, name)),"),
    "gate_name": ('{escape_prose(gate.name)} ({gate.kind}', '{_weak(gate.name)} ({gate.kind}'),
    "gate_scope": ('scope {escape_prose(gate.scope)}', 'scope {_weak(gate.scope)}'),
    "gate_cond": ('first, *rest = (escape_prose(piece) for piece in condition.text.split("\\n"))', 'first, *rest = (_weak(piece) for piece in condition.text.split("\\n"))'),
    "cause_quote": ('"{escape_prose(quote.text)}"; resolved', '"{_weak(quote.text)}"; resolved'),
    "cause_name": ("name = escape_prose(names[resolved.text])", "name = _weak(names[resolved.text])"),
    "cause_fits": ("fits: {escape_prose(fits)}", "fits: {_weak(fits)}"),
}

WEAK = "\nimport os as _os\nimport html as _html\n" + WA + WB + """

def _weak(text):
    kind = _os.environ["WEAK_KIND"]
    return _weak_b(text) if kind.startswith(("unescape_", "double_")) else _weak_a(text)
"""
HOSTILE = ["block-markers","links-and-images","html","backticks","table-bar","newline","control-zero-width-and-blank-looking","lone-surrogate","emphasis","backslash","bare-url","www-host","email-address","dollar-math","character-references"]
T27 = "tests/test_log_pipeline.py::test_text_from_the_log_cannot_make_structure_in_the_events_table"
T28 = "tests/test_gate_states.py::test_the_words_of_the_log_and_the_brief_reach_the_report_escaped_and_never_the_statement"
DESEL = [f"{t}[{n}]" for t in (T27, T28) for n in HOSTILE if n != "block-markers"]
FILES = ["tests/test_log_pipeline.py", "tests/test_events.py", "tests/test_tables.py", "tests/test_report.py", "tests/test_report_sections.py", "tests/test_gate_states.py", "tests/test_end_to_end.py", "tests/test_diagnose.py", "tests/test_cli.py", "tests/test_gates.py", "tests/test_gate_actions.py", "tests/test_hypotheses.py", "tests/test_quality.py", "tests/test_lifecycle_pipeline.py", "tests/test_verify_reasons.py", "tests/test_draft.py", "tests/test_fence.py"]
def run(sink, kind, deselect):
    old, new = SINKS[sink]
    assert ORIG.count(old) == 1, (sink, ORIG.count(old))
    TABLES.write_text(ORIG.replace(old, new) + WEAK)
    try:
        env = dict(os.environ, PYTHONPATH=str(COPY / "src"), PYTHONDONTWRITEBYTECODE="1", PYTEST_ADDOPTS="-p no:cacheprovider", WEAK_KIND=kind)
        cmd = [PY, "-m", "pytest", "-q", "--tb=no", "-rf", "-p", "no:randomly", *FILES]
        for d in deselect: cmd += ["--deselect", d]
        done = subprocess.run(cmd, cwd=COPY, env=env, capture_output=True, text=True, timeout=3000)
        failed = re.findall(r"^FAILED (\S+)", done.stdout, re.M)
        return failed, done.stdout.strip().splitlines()[-1]
    finally:
        TABLES.write_text(ORIG)
if __name__ == "__main__":
    for pair in sys.argv[2].split(","):
        sink, kind = pair.split(":")
        failed, last = run(sink, kind, DESEL)
        print(f"{sink:11} {kind:24} with the 28 rows deselected: {last} | failing: {[f.split('::')[-1][:60] for f in failed]}", flush=True)
