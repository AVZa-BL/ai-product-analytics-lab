"""Hand-made changes of T32, each tried on a private copy of the package; usage: mutate.py [--only TEXT]."""
import json, os, re, shutil, subprocess, sys
from pathlib import Path

WORK = Path(__file__).parent
PROJECT = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
SRC = PROJECT / "src" / "analyst_iv_diagnose"
PRIV = WORK / "priv"
Q, C, D, G, H, T, R, L, V = ("quality.py", "computed_table.py", "diagnose.py", "gates.py", "hypotheses.py",
                              "tables.py", "report.py", "cli.py", "verify_claims.py")

# (description, file, [(old, new), ...])
M = [
 ("tie-out: a day that differs passes and one that agrees fails", Q, [("        if cell != counted:", "        if cell == counted:")]),
 ("tie-out: a week is compared by its first day only", Q, [("else parse_period(period).dates()\n", "else parse_period(period).dates()[:1]\n")]),
 ("tie-out: a week counts the sum of its days, not the union", Q, [("counted = len(frozenset().union(*(players[day] for day in days)))", "counted = sum(len(players[day]) for day in days)")]),
 ("tie-out: a day that the file lacks is read as no players", Q, [("        if not all(day in players for day in days):\n            continue\n", ""), ("players[day] for day in days)))", "players.get(day, frozenset()) for day in days)))")]),
 ("tie-out: no period in both files passes", Q, [("    if not compared:\n", "    if False:\n")]),
 ("tie-out: many periods are told as the first alone", Q, [('    reason = f"{len(differing)} periods differ; first: {differing[0]}"', "    reason = differing[0]")]),
 ("tie-out: the periods are not sorted before the first is named", Q, [("    for period, cell in sorted(cells.items()):", "    for period, cell in cells.items():")]),
 ("tie-out: a rate breakdown is compared", Q, [('    if data.kind != "additive":', "    if False:")]),
 ("tie-out: a breakdown with no total row is not refused", Q, [('    if not data.has_total_row():\n        return _check("players_tie_out"', '    if False:\n        return _check("players_tie_out"')]),
 ("tie-out: every row is compared, not the total row", Q, [("        if row.dims == total_dims and row.value is not None:", "        if row.value is not None:")]),
 ("tie-out: a cell that is not whole is written as a fraction", Q, [('        shown = f"{cell}" if cell.denominator == 1 else f"{float(cell)}"', '        shown = f"{cell}"')]),
 ("tie-out: a single difference carries the count too", Q, [('    if len(differing) == 1:\n        return _check("players_tie_out", "failed", differing[0])\n', "")]),
 ("tie-out: the two counts of a difference are swapped", Q, [("the players file counts {counted} and the breakdown {shown}", "the players file counts {shown} and the breakdown {counted}")]),
 ("pipeline: the players file is not given to the checks", D, [("        players=None if players is None else players[0],", "        players=None,")]),
 ("pipeline: the transitions are not given to the run", D, [("        lifecycle=None if players is None else transitions(*players, windows),\n", "")]),
 ("writer: the entries are written on a basis that offers no lifecycle", C, [("    if found is None or not lifecycle_offered(", "    if found is None or False and not lifecycle_offered(")]),
 ("writer: the base transition has the previous figures of the current one", C, [("((current, base), (base, None))", "((current, base), (base, current))")]),
 ("writer: the two transitions are read the other way round", C, [("    current, base = found\n", "    base, current = found\n")]),
 ("writer: the change is before less after", C, [('"change": transition.active_after - transition.active_before,', '"change": transition.active_before - transition.active_after,')]),
 ("writer: the change in new players is over the new players now", C, [("Fraction(transition.new - previous.new, previous.new) if previous.new else _BLANK", "Fraction(transition.new - previous.new, transition.new) if previous.new else _BLANK")]),
 ("writer: a change from no new players is no entry", C, [("if previous.new else _BLANK", "if previous.new else None")]),
 ("writer: the change from no new players is not guarded", C, [("Fraction(transition.new - previous.new, previous.new) if previous.new else _BLANK", "Fraction(transition.new - previous.new, previous.new)")]),
 ("writer: the previous quick ratio is the current one", C, [('values["quick_ratio_previous"] = previous.quick_ratio', 'values["quick_ratio_previous"] = transition.quick_ratio')]),
 ("writer: the identities read yes when they fail", C, [('"identities": "yes" if transition.identities else "no",', '"identities": "no" if transition.identities else "yes",')]),
 ("writer: a flow is told against the previous one the other way round", C, [('values[f"{flow}_vs_previous"] = getattr(transition, flow) - getattr(previous, flow)', 'values[f"{flow}_vs_previous"] = getattr(previous, flow) - getattr(transition, flow)')]),
 ("gates: a basis with no lifecycle is never said", G, [("    if read and not offered:", "    if False:")]),
 ("gates: a basis with no lifecycle is said without a players file", G, [("    if read and not offered:", "    if not offered:")]),
 ("gates: a file is read only when its tie-out passed", G, [('    read = tie_out is not None and (tie_out.state, tie_out.reason) != (\n        "not_checkable",\n        NO_PLAYERS_FILE,\n    )', '    read = tie_out is not None and tie_out.state == "passed"')]),
 ("gates: a failed identity is never said", G, [('        found.append(_blocker("identities_failed"))', "        pass")]),
 ("gates: an identity that holds is said to fail", G, [('        and entry.text == "no"', '        and entry.text == "yes"')]),
 ("gates: the blockers of the lifecycle are not asked for", G, [("        *_lifecycle_blockers(ledger, header, checks),\n", "")]),
 ("fit: the sign is read the other way round", H, [('state="fits" if difference * Fraction(moved.text) > 0 else "does_not_fit",', 'state="fits" if difference * Fraction(moved.text) < 0 else "does_not_fit",')]),
 ("fit: a change at the move floor is not read", H, [("    if abs(difference) < MOVE_FLOOR * Fraction(previous.text):", "    if abs(difference) <= MOVE_FLOOR * Fraction(previous.text):")]),
 ("fit: the move floor is read as percent", H, [("    if abs(difference) < MOVE_FLOOR * Fraction(previous.text):", "    if abs(difference) < MOVE_FLOOR * Fraction(previous.text) / 100:")]),
 ("fit: a segment is read from the whole", H, [('    for entry in ledger if scope == "all" else ():', "    for entry in ledger:")]),
 ("fit: the entries read are the new players only", H, [("    reads = (change.id, new.id, previous.id, moved.id)", "    reads = (change.id, moved.id)")]),
 ("fit: a headline that did not move is a move with the new players", H, [('state="fits" if difference * Fraction(moved.text) > 0 else "does_not_fit",', 'state="fits" if difference * Fraction(moved.text) >= 0 else "does_not_fit",')]),
 ("fit: the base transition is read", H, [('keys["win"] != "W1" or keys["seg"] != "all"', 'keys["win"] != "W0" or keys["seg"] != "all"')]),
 ("table: the two windows are in the other order", T, [("                for win in _WINDOW_WORDS\n            ),\n        ]\n        for stat in FAMILIES", "                for win in reversed(_WINDOW_WORDS)\n            ),\n        ]\n        for stat in FAMILIES")]),
 ("table: a withheld cell does not say which check", T, [('                    _held_by(found, "lifecycle", win),', '                    "",')]),
 ("table: the statistic is written with its underscores", T, [('            stat.replace("_", " "),', "            stat,")]),
 ("report: the lifecycle is not printed", R, [('        ("Lifecycle", lifecycle_table(ledger)),\n', "")]),
 ("report: the lifecycle comes after the events", R, [('        ("Lifecycle", lifecycle_table(ledger)),\n', ""), ('        ("Reasons", _sentences(diagnosis, "reasons")),', '        ("Lifecycle", lifecycle_table(ledger)),\n        ("Reasons", _sentences(diagnosis, "reasons")),')]),
 ("command: the players file has no flag", L, [('    "players": "CSV: player_id,date,first_seen, one row for each player and active day; read for"\n    " the lifecycle of the players (new, retained, resurrected, churned) and the players tie-out",\n', "")]),
 ("words: one form of the list is not refused", V, [('"individual users", "final", "settled", "locked",', '"individual users", "final", "locked",')]),
 ("words: churn is refused with the check cited", V, [('    if SHORT_NAMES["late_arriving_data"] not in _named_checks(entries):', "    if True:")]),
 ("words: churn is never refused", V, [('    if SHORT_NAMES["late_arriving_data"] not in _named_checks(entries):', "    if False:")]),
 ("words: churned is not a form of churn", V, [('_pattern(("churn", "churned"))', '_pattern(("churn",))')]),
 ("words: the words are refused in a sentence that cites no flow", V, [('    if not any(family_of(entry.location) == "lifecycle" for entry in entries):\n        return []\n', "")]),
 ("words: the check of the lifecycle is not run", V, [("    lines += _lifecycle(plain, entries, own)\n", "")]),
 ("words: the problem carries another rule", V, [('lines = _said("lifecycle", "D19",', 'lines = _said("lifecycle", "D18",')]),
 ("tie-out: no day of the windows is read", Q, [("    read = {\n        day for window in (windows.before, windows.base, windows.current) for day in window.dates()\n    }\n", "    read: set[date] = set()\n")]),
 ("tie-out: the day before the base is not read", Q, [("(windows.before, windows.base, windows.current)", "(windows.base, windows.current)")]),
 ("tie-out: the base day is not read", Q, [("(windows.before, windows.base, windows.current)", "(windows.before, windows.current)")]),
 ("tie-out: the current day is not read", Q, [("(windows.before, windows.base, windows.current)", "(windows.before, windows.base)")]),
 ("tie-out: a day that the file lacks fails wherever it is", Q, [("for day in days if day in read and day not in players), None)", "for day in days if day not in players), None)")]),
 ("tie-out: the last day that the file lacks is named, not the first", Q, [("next((day for day in days if day in read", "next((day for day in reversed(days) if day in read")]),
 ("tie-out: a day of no players needs a row", Q, [("        if absent is not None and cell:", "        if absent is not None:")]),
 ("tie-out: a lacking day is named in place of its period", Q, [('f"{_label_of(period)}: the players file has no row of {where}"', 'f"{absent.isoformat()}: the players file has no row of {where}"')]),
 ("tie-out: the check is handed the base window for the one before it", Q, [("        _players_tie_out(players, breakdown, windows),\n", "        _players_tie_out(players, breakdown, Windows(current=windows.current, base=windows.base, before=windows.base, basis=windows.basis)),\n")]),
 ("writer: a change from no new players is not withheld", C, [('{("split", "share_of_change"), ("relation", "scope_share"), ("lifecycle", "new_change_pct")}', '{("split", "share_of_change"), ("relation", "scope_share")}')]),
 ("fit: the move floor is read from the printed percent", H, [("    if abs(difference) < MOVE_FLOOR * Fraction(previous.text):", "    if abs(Fraction(change.text)) < MOVE_FLOOR * 100:")]),
 ("fit: the move floor is taken of the new players, not of the previous ones", H, [("    if abs(difference) < MOVE_FLOOR * Fraction(previous.text):", "    if abs(difference) < MOVE_FLOOR * Fraction(new.text):")]),
]

def run(only=None):
    cases = [m for m in M if only is None or any(o in m[0] for o in only.split("|"))]
    results = []
    env = dict(os.environ, CASE_FOLDER=str(WORK / "casefolder"), PYTEST_ADDOPTS="-p no:cacheprovider",
               PYTHONPATH=f"{PRIV.parent}:{PRIV}:{PROJECT}")
    mine = ["tests/test_lifecycle_pipeline.py", "tests/test_rules.py", "tests/test_each_form.py"]
    for description, name, pairs in cases:
        if PRIV.exists():
            shutil.rmtree(PRIV)
        PRIV.mkdir()
        shutil.copytree(SRC, PRIV / "analyst_iv_diagnose", ignore=shutil.ignore_patterns("__pycache__"))
        path = PRIV / "analyst_iv_diagnose" / name
        text = path.read_text()
        for old, new in pairs:
            assert text.count(old) == 1, (description, old[:50], text.count(old))
            text = text.replace(old, new)
        path.write_text(text)
        def go(targets):
            done = subprocess.run(
                [str(PROJECT / ".venv/bin/python"), "-m", "pytest", "-x", "-q", "--tb=no", "-p", "mut_plugin", *targets],
                cwd=PROJECT, env=env, capture_output=True, text=True)
            failed = re.findall(r"^FAILED (\S+)", done.stdout, re.M)
            return done.returncode != 0 and bool(failed), (failed[0] if failed else ""), done
        caught, by, done = go(mine)
        where = "mine"
        if not caught:
            caught, by, done = go(["tests", "--ignore=tests/test_case_files.py"])
            where = "whole suite"
        results.append({"change": description, "caught_by": by.replace("tests/", "") if caught else "", "caught": caught, "run": where})
        print(("CAUGHT  " if caught else "MISSED  ") + f"[{where}] " + description + ("  <- " + by if caught else ""), flush=True)
    shutil.rmtree(PRIV, ignore_errors=True)
    return results

if __name__ == "__main__":
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    out = run(only)
    dest = WORK / ("mutations.run.json" if only is None else "mutations.only.json")
    dest.write_text(json.dumps(out, indent=1) + "\n")
