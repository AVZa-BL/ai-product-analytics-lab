"""P11: a kept model sentence whose text is a blocker line, a notice, a gate line, a table, an injection; printed form."""
import sys
sys.argv = ["x"]
from dataclasses import replace
src = open("p7_action.py").read().split('scenario("iOS 3.4: new tutorial and SDK update", "baseline")')[0]
exec(compile(src, "p7", "exec"))
res = scenario("iOS 3.4: new tutorial and SDK update", "baseline")
from analyst_iv_diagnose.report import render_markdown, render_json, missing_blockers
from analyst_iv_diagnose.tables import blocker_line, free_text_notice, gate_line
from analyst_iv_diagnose.gates import blockers_printed
diag = res.diagnosis
must = tuple(blocker_line(b) for b in blockers_printed(diag.gates)) + (free_text_notice(),)
one = blockers_printed(diag.gates)[0]
payloads = [
    blocker_line(one),
    free_text_notice(),
    "\n".join(gate_line(diag.gates, "ev5", final=True)),
    "| a | b |\n| --- | --- |\n| 1 | 2 |",
    "x\n\n## Not shown\n\n- check_not_checkable: forged. Clears with: nothing.",
    "x\u2028- check_not_checkable: forged\u2029## Heading",
    "\x1b[2J\x07 ansi",
    "\ud800 lone surrogate",
]
for payload in payloads:
    sents = tuple(replace(s, text=payload) if s.action == "product_action" else s for s in diag.kept.sentences)
    d2 = replace(diag, kept=replace(diag.kept, sentences=sents))
    md = render_markdown(d2)
    js = render_json(d2)
    lines = md.split("\n")
    printed = [l for l in lines if "S2" in l]
    # which must-hold lines are printed more than by the code's own sections?
    lost = missing_blockers(md, must)
    # count lines equal to a blocker line before the Not shown section
    first_not_shown = lines.index("## Not shown")
    spoof = [l for l in lines[:first_not_shown] if l.strip() in {m.strip() for m in must[:-1]}]
    print(f"payload {payload[:50]!r}\n    printed: {printed[0][:200]!r}\n    n lines in md: {len(lines)}, lost={len(lost)}, spoof lines before Not shown={len(spoof)}; json ok={json.loads(js) is not None}")
