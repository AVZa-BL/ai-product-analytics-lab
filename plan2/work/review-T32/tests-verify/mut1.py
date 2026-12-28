"""R2-01 skeptic probe: sink-local weaker escapes in a COPY of the project; which HOSTILE rows catch them.
usage: python mut1.py  (runs all variants x sinks, prints which rows fail)"""
import json, os, re, subprocess, sys
from pathlib import Path

V = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T32/tests-verify")
COPY = V / os.environ.get("COPYDIR", "copy")
PY = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/.venv/bin/python"
TABLES = COPY / "src" / "analyst_iv_diagnose" / "tables.py"
ORIG = TABLES.read_text()

WEAK = '''

import os as _os
import html as _html


def _weak(text):
    kind = _os.environ["WEAK_KIND"]
    if kind == "raw":
        return text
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

SINKS = {
    "events_all": ("*(escape_prose(text) for text in (ev, days, kind, scope, name)),", "*(_weak(text) for text in (ev, days, kind, scope, name)),"),
    "gate_name": ('{escape_prose(gate.name)} ({gate.kind}', '{_weak(gate.name)} ({gate.kind}'),
    "gate_scope": ('scope {escape_prose(gate.scope)}', 'scope {_weak(gate.scope)}'),
    "gate_cond": ('first, *rest = (escape_prose(piece) for piece in condition.text.split("\\n"))', 'first, *rest = (_weak(piece) for piece in condition.text.split("\\n"))'),
    "cause_quote": ('"{escape_prose(quote.text)}"; resolved', '"{_weak(quote.text)}"; resolved'),
    "cause_name": ("name = escape_prose(names[resolved.text])", "name = _weak(names[resolved.text])"),
    "cause_fits": ("fits: {escape_prose(fits)}", "fits: {_weak(fits)}"),
}
TESTS = {
    "events_all": ["tests/test_log_pipeline.py::test_text_from_the_log_cannot_make_structure_in_the_events_table"],
}
GATE_TEST = "tests/test_gate_states.py::test_the_words_of_the_log_and_the_brief_reach_the_report_escaped_and_never_the_statement"

def run(sink, kind):
    old, new = SINKS[sink]
    assert ORIG.count(old) == 1, (sink, ORIG.count(old))
    TABLES.write_text(ORIG.replace(old, new) + WEAK)
    try:
        env = dict(os.environ, PYTHONPATH=str(COPY / "src"), PYTHONDONTWRITEBYTECODE="1", PYTEST_ADDOPTS="-p no:cacheprovider", WEAK_KIND=kind)
        args = TESTS.get(sink, [GATE_TEST])
        done = subprocess.run([PY, "-m", "pytest", "-q", "--tb=no", "-rf", "-p", "no:randomly", *args], cwd=COPY, env=env, capture_output=True, text=True, timeout=900)
        failed = re.findall(r"^FAILED \S+\[(.+?)\]", done.stdout, re.M)
        last = done.stdout.strip().splitlines()[-1]
        return failed, last
    finally:
        TABLES.write_text(ORIG)

if __name__ == "__main__":
    sinks = sys.argv[1].split(",") if len(sys.argv) > 1 else list(SINKS)
    kinds = sys.argv[2].split(",") if len(sys.argv) > 2 else ["bar","flat_bar","controls","controls_bar","core_marks","core_marks_no_amp_dollar_at","html_escape","code_span","no_gfm_autolinks","no_amp","no_underscore_tilde","no_controls_blank","ctrl_no_unicode_breaks"]
    for sink in sinks:
        for kind in kinds:
            failed, last = run(sink, kind)
            bm = "block-markers" in failed
            others = [f for f in failed if f != "block-markers"]
            flag = "  <<< MISSED BY block-markers" if (others and not bm) else ""
            print(f"{sink:11} {kind:28} fails={len(failed):2} bm={'Y' if bm else 'n'} others_only={others if not bm else '-'}{flag}", flush=True)
