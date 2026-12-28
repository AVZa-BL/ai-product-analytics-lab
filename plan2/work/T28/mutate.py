"""Hand-made changes of T28's source, each run against the tests in a private copy of the project."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIVE = HERE.parent.parent / "sandbox2" / "analyst-iv-diagnose"
COPY = HERE / "mut"
PY = LIVE / ".venv" / "bin" / "python"
SRC = "src/analyst_iv_diagnose/"
GS = ["tests/test_gate_states.py"]
GSE = ["tests/test_gate_states.py", "tests/test_end_to_end.py"]
GSH = ["tests/test_gate_states.py", "tests/test_hypotheses.py"]

# (change, file, old, new, count, tests)
M = [
    ("n at n_min is no longer enough (>= N_MIN becomes > N_MIN)", "gates.py", "view.n >= N_MIN", "view.n > N_MIN", 1, GS),
    ("p_min at p_min_act is no longer enough (<= becomes <)", "gates.py", "view.p_min <= P_MIN_ACT", "view.p_min < P_MIN_ACT", 1, GS),
    ("the product test is read before the relations rule", "gates.py",
     '    if kind != "additive":\n        return STATE_RELATIONS\n    if (closed := product_test_state(event, fits)) is not None:\n        return closed\n',
     '    if (closed := product_test_state(event, fits)) is not None:\n        return closed\n    if kind != "additive":\n        return STATE_RELATIONS\n', 1, GS),
    ("a day pair closes the event before the product test is read", "gates.py",
     '    if (closed := product_test_state(event, fits)) is not None:\n        return closed\n    if day_pair:\n        return STATE_DAY_PAIR\n',
     '    if day_pair:\n        return STATE_DAY_PAIR\n    if (closed := product_test_state(event, fits)) is not None:\n        return closed\n', 1, GS),
    ("the last failing condition names the state instead of the first", "gates.py",
     "for number, (ok, reason, _) in sorted(decided.items()):", "for number, (ok, reason, _) in sorted(decided.items(), reverse=True):", 1, GS),
    ("scope_moved passes for anything but no (== yes becomes != no)", "gates.py",
     'return moved.text == "yes", _REASONS[3], reading', 'return moved.text != "no", _REASONS[3], reading', 1, GS),
    ("every cause kind has a product test", "gates.py", "if not CAUSE_TABLE[cause].product_checks:", "if False:", 1, GS),
    ("a pause word no longer closes a campaign", "gates.py",
     'hypotheses.pauses(event) or any(fit.state == "fits" for fit in own)', 'any(fit.state == "fits" for fit in own)', 1, GS),
    ("a campaign whose own prediction fits is still offered", "gates.py",
     'hypotheses.pauses(event) or any(fit.state == "fits" for fit in own)', 'hypotheses.pauses(event)', 1, GS),
    ("a retention headline is read as additive", "gates.py", 'return "retention"', 'return "additive"', 1, GS),
    ("a rate headline is read by the change in a count (change_pp becomes change)", "gates.py",
     'keys["stat"] == "change_pp"', 'keys["stat"] == "change"', 1, GS),
    ("a failed check no longer leaves the rival not read", "gates.py", "    elif failed:\n", "    elif False:\n", 1, GS),
    ("a day pair no longer leaves the rival not computed", "gates.py", "if kind != \"additive\" or day_pair:\n        rivals, rival", "if kind != \"additive\":\n        rivals, rival", 1, GS),
    ("unread is listed for a headline with no relations (the guard is dropped)", "gates.py", "unread=_unread(checks, fits) if rivals else (),", "unread=_unread(checks, fits),", 1, GS),
    ("not_checkable checks count as failed in condition 1", "gates.py",
     'failed = [check for check in checks if check.state == "failed"]', 'failed = [check for check in checks if check.state != "passed"]', 1, GS),
    ("the base-window words of condition 2 are swapped", "gates.py",
     'base = "base_window_unusual" if view.base_window_unusual else "no base_window_unusual"',
     'base = "no base_window_unusual" if view.base_window_unusual else "base_window_unusual"', 1, GS),
    ("gate.unread says nothing as an empty text", "gates.py", 'or "nothing"', 'or ""', 1, GS),
    ("the unread phrases are not deduplicated", "gates.py", "*dict.fromkeys(phrases)", "*phrases", 1, GS),
    ("unread phrases come before the checks", "gates.py", "return (*unseen, *dict.fromkeys(phrases))", "return (*dict.fromkeys(phrases), *unseen)", 1, GS),
    ("new_players_not_read is a blocker when the prediction is read", "gates.py", 'rival.fit.state == "cannot_say"\n        for gate', 'rival.fit.state != "cannot_say"\n        for gate', 1, GS),
    ("the blocker counts any rival, not acquisition alone", "gates.py", 'rival.ev == "acquisition" and rival.fit.state', 'rival.fit.state', 1, GS),
    ("the open tail is printed on every line of the prompt", "gates.py", '+ (STATE_OPEN_TAIL if state == "open" else ""),\n        kind=event.kind', '+ STATE_OPEN_TAIL,\n        kind=event.kind', 1, GS),
    ("sources are joined by commas alone", "gates.py", '" or " + sources[-1]', '", " + sources[-1]', 1, GS),
    ("rival clauses are joined by a semicolon", "gates.py", '" / ".join(', '"; ".join(', 1, GS),
    ("condition 5 is written before condition 4", "gates.py", "    conditions.insert(\n        4,", "    conditions.insert(\n        3,", 1, GS),
    ("a rival event is kept when it ends 15 days before the onset (L_DAYS + 1)", "hypotheses.py", "onset - timedelta(days=L_DAYS)", "onset - timedelta(days=L_DAYS + 1)", 1, GSH),
    ("a rival event that starts the day after the onset is kept (<= becomes <=+1)", "hypotheses.py", "other.start <= onset", "other.start <= onset + timedelta(days=1)", 1, GSH),
    ("a rival of the same cause kind is kept", "hypotheses.py", "if other.id == event.id or kind == own or not near:", "if other.id == event.id or not near:", 1, GSH),
    ("the share of the segment counts as distinguishing", "hypotheses.py", 'if predicts not in ("segment_holds_movement", "none")', 'if predicts != "none"', 1, GSH),
    ("rivals are listed last-first", "hypotheses.py", "return tuple(found)", "return tuple(reversed(found))", 2, GSH),
    ("a share at minus the floor does not refute (<= becomes <)", "hypotheses.py", "if percent <= -SHARE_FLOOR * 100:", "if percent < -SHARE_FLOOR * 100:", 1, GSH),
    ("a share equal to its base share reads as the same sign (> becomes >=)", "hypotheses.py", "percent > Fraction(base.text)", "percent >= Fraction(base.text)", 1, GSH),
    ("a withheld share is read as a figure", "hypotheses.py", "return entry if entry is not None and entry.text else None", "return entry", 1, GSH),
    ("an event with no relation reads every prediction by its own phrase", "hypotheses.py", "if not rival and (moved is None or moved.withheld):", "if False:", 1, GSH),
    ("a non-additive headline reads the relation of an event", "hypotheses.py", 'if event is not None and headline_kind != "additive":', "if False:", 1, GSH),
    ("the gate line shows the continued line at 8 spaces", "tables.py", '_GATE_CONTINUED: Final[str] = " " * 10', '_GATE_CONTINUED: Final[str] = " " * 8', 1, GS),
    ("the event name is not escaped in the gate line", "tables.py", "f\"{ev} {escape_prose(gate.name)} (", "f\"{ev} {gate.name} (", 1, GS),
    ("the scope is not escaped in the gate line", "tables.py", "scope {escape_prose(gate.scope)}", "scope {gate.scope}", 1, GS),
    ("the readings of a condition are not escaped", "tables.py", "(escape_prose(piece) for piece in condition.text.split", "(piece for piece in condition.text.split", 1, GS),
    ("line 7 of the final form is the order line", "tables.py", "if final and condition.number == 7:", "if False and condition.number == 7:", 1, GS),
    ("a rival that fits is not said to still fit", "tables.py", "{'still ' * (rival.fit.state == 'fits')}", "", 1, GS),
    ("the named cause row is printed when no cause is stated", "tables.py", "or quote.text == NOT_STATED:", ":", 1, GS),
    ("the matches of an unresolved cause are left out", "tables.py", "(f\" (matches: {', '.join(matches)})\" if matches else \"\")", "\"\"", 1, GS),
    ("the event name is the whole text of the row", "tables.py", 'text.partition(":")[0].strip()', "text", 1, GS),
    ("the notice is worded another way", "tables.py", "Read it before it is used.", "Read it before use.", 1, GS),
    ("the open tail is printed on every gate line of the report", "tables.py", "lines = [head + (STATE_OPEN_TAIL if gate.open else \"\")]", "lines = [head + STATE_OPEN_TAIL]", 1, GS),
    ("a run_check is followed by the notice too", "report.py", 'if sentence.action == "product_action":\n            lines.append', 'if sentence.action in ("product_action", "run_check"):\n            lines.append', 1, GS),
    ("the gate line after an action is the one before the draft", "report.py", "gate_line(gates, sentence.event, final=True)", "gate_line(gates, sentence.event, final=False)", 1, GS),
    ("a sentence with no event gets a gate line (the guard is dropped)", "report.py", "if any(held.ev == sentence.event for held in gates.events):", "if True:", 1, GS),
    ("a run_check no longer gets the gate line", "report.py", 'sentence.action in ("run_check", "product_action")', 'sentence.action in ("product_action",)', 1, GS),
    ("the gate lines are left out of What coincides", "report.py", "*_gate_blocks(diagnosis), ", "", 1, GS),
    ("the named cause row comes after the premise sentences", "report.py",
     '                [] if diagnosis.gates is None else named_cause_row(ledger, diagnosis.gates),\n                _sentences(diagnosis, "premise"),\n',
     '                _sentences(diagnosis, "premise"),\n                [] if diagnosis.gates is None else named_cause_row(ledger, diagnosis.gates),\n', 1, ["tests/test_report_sections.py"]),
    ("the run does not require the notice in the final text", "diagnose.py", "if kept is not None and any(", "if False and any(", 1, GSE),
    ("the notice is required for every acts sentence, not the free-text action", "diagnose.py", 's.action == "product_action"', 's.kind == "acts"', 1, GSE),
    ("the quote of the named cause row is not escaped", "tables.py", '"{escape_prose(quote.text)}"; resolved', '"{quote.text}"; resolved', 1, GS),
    ("the fits of the named cause row are not escaped", "tables.py", "{escape_prose(fits)}", "{fits}", 1, GS),
    ("the event name of the named cause row is not escaped", "tables.py", "name = escape_prose(names[resolved.text])", "name = names[resolved.text]", 1, GS),
    ("an instrumentation event has a distinguishing prediction", "hypotheses.py",
     "    return tuple(\n        predicts\n        for predicts in CAUSE_TABLE[kind].predicts\n        if predicts not in",
     "    if kind == \"instrumentation\":\n        return (\"new_players_move_with_movement\",)\n    return tuple(\n        predicts\n        for predicts in CAUSE_TABLE[kind].predicts\n        if predicts not in", 1, GSH),
    ("an other_external event has a distinguishing prediction", "hypotheses.py",
     "    return tuple(\n        predicts\n        for predicts in CAUSE_TABLE[kind].predicts\n        if predicts not in",
     "    if kind == \"other_external\":\n        return (\"rate_moves_with_movement\",)\n    return tuple(\n        predicts\n        for predicts in CAUSE_TABLE[kind].predicts\n        if predicts not in", 1, GSH),
    ("a campaign has the release's distinguishing prediction", "hypotheses.py",
     "    return tuple(\n        predicts\n        for predicts in CAUSE_TABLE[kind].predicts\n        if predicts not in",
     "    if kind == \"campaign\":\n        return (\"rate_moves_with_movement\",)\n    return tuple(\n        predicts\n        for predicts in CAUSE_TABLE[kind].predicts\n        if predicts not in", 1, GSH),
    ("the notice is worded another way", "tables.py", "Read it before it is used.", "Read it before use.", 1, GSE),
    ("the rival and unread entries of an event are written in the other order ", "gates.py",
     '            ("rival", gate.rival),\n            ("unread", ", ".join(gate.unread) or "nothing"),',
     '            ("unread", ", ".join(gate.unread) or "nothing"),\n            ("rival", gate.rival),', 1, GS),
    ("the gate entries are written for the events in reverse ", "gates.py", "        for gate in gates.events\n        for stat, text in (", "        for gate in reversed(gates.events)\n        for stat, text in (", 1, GS),
    ("a ratio headline is read as additive", "gates.py", '            return "ratio"\n', '            return "additive"\n', 1, GS),
    ("the prediction none is read as a fit too", "hypotheses.py", '        if predicts != "none"\n    )\n\n\ndef rivals', '        if True\n    )\n\n\ndef rivals', 1, GS),
    ("the fits of an event are read in the opposite order", "hypotheses.py", "        for predicts in CAUSE_TABLE[cause_kind_of(event)].predicts\n        if predicts != \"none\"", "        for predicts in reversed(CAUSE_TABLE[cause_kind_of(event)].predicts)\n        if predicts != \"none\"", 1, GS),
]

out = []
only = set(sys.argv[1:])
for n, (change, file, old, new, count, tests) in enumerate(M, 1):
    if only and str(n) not in only:
        continue
    target = COPY / SRC / file
    live = (LIVE / SRC / file).read_text()
    assert live.count(old) == count, (n, change, live.count(old))
    target.write_text(live.replace(old, new))
    try:
        run = subprocess.run(
            [str(PY), "-m", "pytest", *tests, "-q", "-x", "--tb=no", "-p", "no:cacheprovider"],
            cwd=COPY, capture_output=True, text=True, timeout=300,
            env={"PYTHONPATH": f"{COPY}/src:{COPY}", "PYTHONDONTWRITEBYTECODE": "1", "PATH": "/usr/bin:/bin"},
        )
        text = run.stdout + run.stderr
        failed = re.findall(r"^(?:FAILED|ERROR) (\S+)", text, re.M)
        caught = run.returncode != 0
        by = failed[0].replace("tests/", "") if failed else ("(no test failed)" if not caught else "(error: " + text.strip().splitlines()[-1] + ")")
    except subprocess.TimeoutExpired:
        caught, by = True, "(timeout: the run hung)"
    finally:
        target.write_text(live)
    out.append({"n": n, "change": change, "caught_by": by, "caught": caught})
    print(n, "CAUGHT" if caught else "NOT CAUGHT", change, "->", by, flush=True)
(HERE / ("mutations.part.json" if only else "mutations.raw.json")).write_text(json.dumps(out, indent=1) + "\n")
