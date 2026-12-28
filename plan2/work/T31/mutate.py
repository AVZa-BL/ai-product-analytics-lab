"""Hand-made changes of T31, each tried on a private copy of the package; usage: mutate.py [--only TEXT]."""
import json, os, re, shutil, subprocess, sys
from pathlib import Path

WORK = Path(__file__).parent
PROJECT = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
SRC = PROJECT / "src" / "analyst_iv_diagnose"
PRIV = WORK / "priv"
PLAYERS = "readers/players.py"
LIFE = "lifecycle.py"

# (description, file, old, new)
M = [
 ("players: a missing column is not refused", PLAYERS, "        if name not in columns:\n            raise InputError(f\"{file}: has no column named {name}\")", "        if False:\n            raise InputError(f\"{file}: has no column named {name}\")"),
 ("players: the missing columns are named in the reverse order", PLAYERS, "    for name in _COLUMNS:\n        if name not in columns:", "    for name in reversed(_COLUMNS):\n        if name not in columns:"),
 ("players: another column is not refused", PLAYERS, "        if name not in _COLUMNS:\n            raise", "        if False:\n            raise"),
 ("players: the date and the first_seen columns are swapped", PLAYERS, "id_at, date_at, seen_at = (columns.index(name) for name in _COLUMNS)", "id_at, seen_at, date_at = (columns.index(name) for name in _COLUMNS)"),
 ("players: a date cell that is not ISO is not refused", PLAYERS, "        if when is None:\n            note(line, \"date\", cells[date_at], _BAD_DATE)\n", "        if when is None:\n            pass\n"),
 ("players: a first_seen cell that is not ISO is not refused", PLAYERS, "        if seen is None:\n            note(line, \"first_seen\", cells[seen_at], _BAD_DATE)\n", "        if seen is None:\n            pass\n"),
 ("players: an empty cell is shown as nothing", PLAYERS, "{shown or '(empty)'}", "{shown}"),
 ("players: a player twice on one date is not refused", PLAYERS, "        elif player in ids:", "        elif False:"),
 ("players: a player on a second date is read as listed twice", PLAYERS, "        elif player in ids:", "        elif any(player in day_set for day_set in active.values() if day_set is not ids):"),
 ("players: a second first_seen of a player is not refused", PLAYERS, "        if known != seen:", "        if False:"),
 ("players: rows are numbered from 1", PLAYERS, "enumerate(table.rows, start=2)", "enumerate(table.rows, start=1)"),
 ("players: 19 problems are kept", PLAYERS, "_MAX_PROBLEMS = 20", "_MAX_PROBLEMS = 19"),
 ("players: 21 problems are kept", PLAYERS, "_MAX_PROBLEMS = 20", "_MAX_PROBLEMS = 21"),
 ("players: a single problem is told with the count", PLAYERS, "message = first if found == 1 else", "message = first if found == 0 else"),
 ("players: a first_seen that fails after a bad date is not counted", PLAYERS, "        if seen is None:\n            note(line, \"first_seen\"", "        if seen is None and when is not None:\n            note(line, \"first_seen\""),
 ("players: a day is returned as a plain set", PLAYERS, "{when: frozenset(ids) for when, ids in active.items()}", "{when: set(ids) for when, ids in active.items()}"),
 ("players: the set of the day is copied sorted at every row (quadratic)", PLAYERS, "        ids.add(player)\n    if found", "        ids.add(player)\n        sorted(ids)\n    if found"),
 ("players: a first_seen is the date of the row", PLAYERS, "known = first_seen.setdefault(player, seen)", "known = first_seen.setdefault(player, when)"),
 ("lifecycle: the day pair is not offered", LIFE, "    (\"day_vs_week_earlier\", \"sum\"),\n", ""),
 ("lifecycle: a mean on days is not offered", LIFE, "    (\"day_vs_week_earlier\", \"mean\"),\n", ""),
 ("lifecycle: a weekly distinct headline is not offered", LIFE, "    (\"week_over_week\", \"as_given\"),\n", ""),
 ("lifecycle: the mean of a week's daily values is offered", LIFE, "    (\"week_over_week\", \"as_given\"),\n", "    (\"week_over_week\", \"as_given\"),\n    (\"week_over_week\", \"mean\"),\n"),
 ("lifecycle: a weekly distinct headline is offered on days", LIFE, "    (\"week_over_week\", \"as_given\"),\n", "    (\"week_over_week\", \"as_given\"),\n    (\"day_vs_week_earlier\", \"as_given\"),\n"),
 ("lifecycle: any headline kind is offered", LIFE, "return headline == \"additive\" and (basis, aggregation) in _OFFERED", "return (basis, aggregation) in _OFFERED"),
 ("lifecycle: a retention headline is offered", LIFE, "return headline == \"additive\" and", "return headline != \"funnel\" and"),
 ("lifecycle: the transitions come back as W0 then W1", LIFE, "    return (\n        _flows(\"W1\", base, current, windows.current.first, first_seen),\n        _flows(\"W0\", before, base, windows.base.first, first_seen),\n    )", "    return (\n        _flows(\"W0\", before, base, windows.base.first, first_seen),\n        _flows(\"W1\", base, current, windows.current.first, first_seen),\n    )"),
 ("lifecycle: W1 is read from the base window's first day", LIFE, "_flows(\"W1\", base, current, windows.current.first, first_seen)", "_flows(\"W1\", base, current, windows.base.first, first_seen)"),
 ("lifecycle: W0 is read from the current window's first day", LIFE, "_flows(\"W0\", before, base, windows.base.first, first_seen)", "_flows(\"W0\", before, base, windows.current.first, first_seen)"),
 ("lifecycle: W1 starts from the window before the base", LIFE, "_flows(\"W1\", base, current,", "_flows(\"W1\", before, current,"),
 ("lifecycle: a new player is first seen after the day the window opens", LIFE, "first_seen[player] >= first_day)\n    retained", "first_seen[player] > first_day)\n    retained"),
 ("lifecycle: a resurrected player may be first seen on the day the window opens", LIFE, "first_seen[player] < first_day)\n    churned", "first_seen[player] <= first_day)\n    churned"),
 ("lifecycle: a resurrected player counts without the first_seen test", LIFE, "sum(1 for player in later - earlier if first_seen[player] < first_day)", "len(later - earlier)"),
 ("lifecycle: retained players are those active in either window", LIFE, "retained = len(earlier & later)", "retained = len(earlier | later)"),
 ("lifecycle: churned players are those only in the later window", LIFE, "churned = len(earlier - later)", "churned = len(later - earlier)"),
 ("lifecycle: new players are counted among those not active before", LIFE, "new = sum(1 for player in later if first_seen[player] >= first_day)", "new = sum(1 for player in later - earlier if first_seen[player] >= first_day)"),
 ("lifecycle: a window is its first day only", LIFE, "for day in window.dates())", "for day in window.dates()[:1])"),
 ("lifecycle: a window is seven days from its first day", LIFE, "for day in window.dates())", "for day in DateRange(first=window.first, last=window.first + timedelta(days=6)).dates())"),
 ("lifecycle: the players of a window are those of its last day", LIFE, "for day in window.dates())", "for day in window.dates()[-1:])"),
 ("lifecycle: the quick ratio is a float", LIFE, "Fraction(new + resurrected, churned) if churned else None", "(new + resurrected) / churned if churned else None"),
 ("lifecycle: the quick ratio is 0 without churn", LIFE, "Fraction(new + resurrected, churned) if churned else None", "Fraction(new + resurrected, churned or 1)"),
 ("lifecycle: the quick ratio leaves out the resurrected", LIFE, "Fraction(new + resurrected, churned)", "Fraction(new, churned)"),
 ("lifecycle: the quick ratio is none without any inflow", LIFE, "if churned else None", "if churned and new + resurrected else None"),
 ("lifecycle: the first identity is not asserted", LIFE, "identities=len(later) == new + retained + resurrected\n        and len(earlier) == retained + churned,", "identities=len(earlier) == retained + churned,"),
 ("lifecycle: the second identity is not asserted", LIFE, "identities=len(later) == new + retained + resurrected\n        and len(earlier) == retained + churned,", "identities=len(later) == new + retained + resurrected,"),
 ("lifecycle: the identities hold when either does", LIFE, "resurrected\n        and len(earlier)", "resurrected\n        or len(earlier)"),
 ("lifecycle: the identity compares the later set with the earlier one", LIFE, "identities=len(later) == new + retained + resurrected", "identities=len(earlier) == new + retained + resurrected"),
 ("lifecycle: the sizes of the two sets are swapped", LIFE, "active_before=len(earlier),\n        active_after=len(later),", "active_before=len(later),\n        active_after=len(earlier),"),
 ("lifecycle: the label of a transition is always W1", LIFE, "        win=win,", "        win=\"W1\","),
 ("players: the conflicting first_seen names the row's own date", PLAYERS, "is not {known.isoformat()}", "is not {seen.isoformat()}"),
 ("lifecycle: a day with no players is an error", LIFE, "players.get(day, frozenset())", "players[day]"),
 ("lifecycle: no aggregation is offered on days", LIFE, "    (\"day_vs_week_earlier\", \"sum\"),\n", "    (\"day_vs_week_earlier\", \"sum\"),\n    (\"day_vs_week_earlier\", None),\n"),
 ("players: the columns are taken by position", PLAYERS, "id_at, date_at, seen_at = (columns.index(name) for name in _COLUMNS)", "id_at, date_at, seen_at = 0, 1, 2"),
]

def run(only=None):
    cases = [m for m in M if only is None or any(o in m[0] for o in only.split("|"))]
    results = []
    env = dict(os.environ, CASE_FOLDER=str(WORK / "casefolder"), PYTEST_ADDOPTS="-p no:cacheprovider",
               PYTHONPATH=f"{PRIV.parent}:{PRIV}:{PROJECT}")
    for description, name, old, new in cases:
        if PRIV.exists():
            shutil.rmtree(PRIV)
        PRIV.mkdir()
        shutil.copytree(SRC, PRIV / "analyst_iv_diagnose", ignore=shutil.ignore_patterns("__pycache__"))
        path = PRIV / "analyst_iv_diagnose" / name
        text = path.read_text()
        assert text.count(old) == 1, (description, text.count(old))
        text = text.replace(old, new)
        if "DateRange(first=window.first" in new:
            text = text.replace("from fractions import Fraction", "from datetime import timedelta\nfrom fractions import Fraction")
        path.write_text(text)
        done = subprocess.run(
            [str(PROJECT / ".venv/bin/python"), "-m", "pytest", "-x", "-q", "--tb=no", "-p", "mut_plugin",
             "tests/test_players.py", "tests/test_lifecycle.py"],
            cwd=PROJECT, env=env, capture_output=True, text=True)
        failed = re.findall(r"^FAILED (\S+)", done.stdout, re.M)
        caught = done.returncode != 0 and bool(failed)
        results.append({"change": description, "caught_by": failed[0] if caught else "", "caught": caught,
                        "returncode": done.returncode})
        print(("CAUGHT  " if caught else "MISSED  ") + description + ("  <- " + failed[0] if caught else ""), flush=True)
    shutil.rmtree(PRIV, ignore_errors=True)
    return results

if __name__ == "__main__":
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    out = run(only)
    dest = WORK / ("mutations.run.json" if only is None else "mutations.only.json")
    dest.write_text(json.dumps(out, indent=1) + "\n")
