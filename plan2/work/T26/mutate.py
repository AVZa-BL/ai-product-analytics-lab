"""Hand-made mutations of the T26 sources: apply one, run my two test files, restore, record."""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

P = Path(__file__).resolve().parents[2]
PROJ = P / "sandbox2" / "analyst-iv-diagnose"
EV = "src/analyst_iv_diagnose/events.py"
CL = "src/analyst_iv_diagnose/readers/changelog.py"

MUTATIONS = [
    (CL, "return all(mine.get(name, value) == value for name, value in other.pairs)",
     "return all(mine.get(name, value) != value for name, value in other.pairs)",
     "two scopes intersect only when they hold different values of one dimension (inverted)"),
    (CL, 'return ";".join(f"{name}={value}" for name, value in self.pairs) or "all"',
     'return ",".join(f"{name}={value}" for name, value in self.pairs) or "all"',
     "a scope is written with a comma between its pairs"),
    (CL, '_REQUIRED: Final = ("start", "kind", "scope", "text")',
     '_REQUIRED: Final = ("start", "kind", "scope")',
     "a log with no text column is read"),
    (CL, "        if name not in _COLUMNS:", "        if False:",
     "a column that is not read is accepted"),
    (CL, "if len(table.rows) > CHANGE_LOG_MAX:", "if len(table.rows) >= CHANGE_LOG_MAX:",
     "the cap refuses 30 events instead of 31"),
    (CL, "enumerate(table.rows, start=2)", "enumerate(table.rows, start=1)",
     "rows are numbered from 1"),
    (CL, "if start and end and end < start:", "if start and end and end <= start:",
     "an end on the start day is refused"),
    (CL, "end_given=end is not None,", "end_given=True,", "end_given always true"),
    (CL, "end=end or start,", "end=start,", "an end that is given is dropped"),
    (CL, 'kind = _KINDS.get(record["kind"])', 'kind = record["kind"]',
     "any kind is accepted"),
    (CL, "    if len({name for name, _ in pairs}) < len(pairs):\n        return None\n", "",
     "a dimension may be repeated in a scope"),
    (CL, "if not (equals and name and value):", "if not (equals and name):",
     "a scope pair with no value is accepted"),
    (CL, "if not (equals and name and value):", "if not (equals and value):",
     "a scope pair with no dimension is accepted"),
    (CL, 'name = record["text"].partition(":")[0].strip()', 'name = record["text"].partition(":")[0]',
     "the name keeps the blanks before its colon"),
    (CL, "if found <= _MAX_PROBLEMS:", "if found < _MAX_PROBLEMS:",
     "a refusal keeps 19 problems"),
    (CL, "message = first if found == 1 else", "message = first if found == 0 else",
     "one problem is worded as several"),
    (CL, 'id=f"ev{len(events) + 1}"', 'id=f"ev{line}"', "ids follow the row number"),
    (CL, 'rollout_share=record.get("rollout_share") or None,', 'rollout_share=record.get("rollout_share"),',
     "an empty rollout share is kept as an empty text"),
    (EV, 'if windows.basis != "week_over_week" or not splits:', "if not splits:",
     "a day pair has relations"),
    (EV, "splits[-1].rows", "splits[0].rows", "the first split is read instead of the finest"),
    (EV, "if delta == 0 or abs(delta) < GROSS_FLOOR * gross:",
     "if delta == 0 or abs(delta) <= GROSS_FLOOR * gross:",
     "the gross floor is inclusive"),
    (EV, 'moved = "yes" if delta_in / delta >= SHARE_FLOOR else "no"',
     'moved = "yes" if delta_in / delta > SHARE_FLOOR else "no"',
     "the share floor is exclusive for moved"),
    (EV, 'moved = "yes" if delta_in / delta >= SHARE_FLOOR else "no"',
     'moved = "yes" if abs(delta_in / delta) >= SHARE_FLOOR else "no"',
     "a scope that moved against the net change is moved"),
    (EV, "withheld = delta == 0 or abs(delta_in) < SHARE_FLOOR * abs(delta)",
     "withheld = delta == 0 or abs(delta_in) <= SHARE_FLOOR * abs(delta)",
     "a share at exactly the floor is withheld"),
    (EV, "withheld = delta == 0 or abs(delta_in) < SHARE_FLOOR * abs(delta)",
     "withheld = delta == 0",
     "no share is withheld under the floor"),
    (EV, "if delta == 0 or abs(delta) < GROSS_FLOOR * gross:", "if abs(delta) < GROSS_FLOOR * gross:",
     "a net change of 0 is not cannot_say"),
    (EV, "gross = abs(delta_in) + abs(delta - delta_in)", "gross = abs(delta_in)",
     "the gross movement is the scope's alone"),
    (EV, "scope_share_base=sum((base for base, _ in inside), start=Fraction(0)) / base_total,",
     "scope_share_base=sum((change for _, change in inside), start=Fraction(0)) / base_total,",
     "the base share is read from the changes"),
    (EV, "if all(pairs[name] == value for name, value in event.scope.pairs)",
     "if all(pairs[name] != value for name, value in event.scope.pairs)",
     "the cells outside the scope are read as inside"),
    (EV, "        if any(name not in columns for name, _ in event.scope.pairs):\n            continue\n", "",
     "an event whose scope names no column is related"),
    (EV, "    if len(scope.pairs) == 1:", "    if scope.pairs:",
     "a scope of two dimensions is read on a series of its own"),
    (EV, '"yes" if _meets(event, day - _L, day) else "no",', '"yes" if _meets(event, day - _L, day + _L) else "no",',
     "the candidate window runs on after the onset"),
    (EV, "(day - event.start).days,", "(event.start - day).days,", "the lag from the start has the other sign"),
    (EV, "(day - event.end).days,", "(day - event.start).days,", "the lag from the end is read from the start"),
    (EV, "return event.start <= last and event.end >= first", "return event.start < last and event.end >= first",
     "an event that starts on the last day is not in the window"),
    (EV, "return event.start <= last and event.end >= first", "return event.start <= last and event.end > first",
     "an event that ends on the first day is not in the window"),
    (EV, "e.id != event.id and _meets(e, day - _L, day + _L)", "e.id != event.id and _meets(e, day - _L, day)",
     "the overlap window stops at the onset"),
    (EV, "e.id != event.id and _meets(e, day - _L, day + _L)", "e.id != event.id and _meets(e, day, day + _L)",
     "the overlap window starts at the onset"),
    (EV, "e.id != event.id and _meets(e, day - _L, day + _L)", "_meets(e, day - _L, day + _L)",
     "an event overlaps itself"),
    (EV, "sum(e.scope.intersects(event.scope) for e in around),", "len(around),",
     "every overlap is in scope"),
    (EV, "(day - installs_onset).days if isinstance(installs_onset, date) else None,",
     "(installs_onset - day).days if isinstance(installs_onset, date) else None,",
     "the installs lag has the other sign"),
    (EV, "installs_onset = (installs or {}).get(series, _NO_ONSET).onset",
     "installs_onset = (installs or {}).get(\"all\", _NO_ONSET).onset",
     "the installs are read on the total"),
    (EV, 'moved = {relation.ev for relation in found if relation.scope_moved == "yes"}',
     'moved = {relation.ev for relation in found}',
     "every event with a relation counts as moved"),
    (EV, "        if not isinstance(day, date):\n            continue\n", "",
     "a series with no onset date has candidates"),
    (EV, "listed = [event for event in events if _meets(event, day - _L, day)]",
     "listed = [event for event in events if _meets(event, day - _L, day + _L)]",
     "the candidates are the events of the overlap window"),
    (EV, "n_on_onset_day=sum(_meets(event, day, day) for event in events),",
     "n_on_onset_day=len(listed),",
     "the events on the onset day are all of the window"),
    (EV, "sum(_meets(event, d - _L, d) for event in events) >= len(listed) for d in days",
     "sum(_meets(event, d - _L, d) for event in events) > len(listed) for d in days",
     "the chance count needs more events than observed"),
    (EV, "days = DateRange(first=windows.base.first, last=windows.current.last).dates()",
     "days = windows.current.dates()",
     "the chance count runs over the current window only"),
    (EV, "last = max(event.end for event in events)", "last = max(event.start for event in events)",
     "the log ends at its latest start"),
    (EV, "first = min(event.start for event in events)", "first = min(event.end for event in events)",
     "the log begins at its earliest end"),
    (EV, '"is not logged cannot be found, and an event that precedes the movement is a filter "',
     '"is not logged can not be found, and an event that precedes the movement is a filter "',
     "the caveat words differ from the standing blocker's"),
    (EV, 'return 1 if relation.in_window == "yes" and relation.scope_moved == "yes" else 0',
     'return 1 if relation.in_window == "yes" or relation.scope_moved == "yes" else 0',
     "level 1 needs only one of the two"),
    (EV, '_NO_ONSET: Final = OnsetResult(onset="none", onset_days=None, days_checked=0)',
     '_NO_ONSET: Final = OnsetResult(onset="not_located", onset_days=None, days_checked=0)',
     "a series with no onset entry reads as not located"),
    (EV, '_FLAGGED: Final = "all (the scope names more than one dimension, so the total is read)"',
     '_FLAGGED: Final = "all"',
     "the total read for a scope of two dimensions is not flagged"),
    (EV, '.replace("<N>", str(len(events)))', '.replace("<N>", str(len(events) + 1))',
     "the caveat counts one event too many"),
    (EV, 'if windows.basis != "week_over_week" or not splits:', 'if windows.basis != "week_over_week":',
     "a table with no dimension has relations"),
    (CL, "{kind: kind for kind in EVENT_KINDS}", "{kind: kind for kind in EVENT_KINDS[:-1]}",
     "the last kind of the closed list is not read"),
]


def run() -> tuple[bool, str]:
    done = subprocess.run(
        [".venv/bin/python", "-m", "pytest", "tests/test_changelog.py", "tests/test_events.py",
         "-q", "-x", "--tb=no", "-p", "no:cacheprovider"],
        cwd=PROJ, capture_output=True, text=True, timeout=300, env={**os.environ, "COLUMNS": "400"},
    )
    failed = re.findall(r"^FAILED (.+?)(?: - |$)", done.stdout, re.M) or re.findall(
        r"^ERROR (.+?)(?: - |$)", done.stdout, re.M
    )
    return done.returncode != 0, failed[0] if failed else done.stdout.strip().splitlines()[-1]


def main() -> None:
    results = []
    only = {int(n) for n in sys.argv[1:]}
    for number, (file, old, new, label) in enumerate(MUTATIONS):
        if label is None or (only and number not in only):
            continue
        path = PROJ / file
        original = path.read_text()
        if original.count(old) != 1:
            results.append({"n": number, "change": label, "caught_by": f"NOT APPLIED: {original.count(old)} matches", "caught": False})
            print(number, "NOT APPLIED", label, flush=True)
            continue
        try:
            path.write_text(original.replace(old, new))
            caught, by = run()
        finally:
            path.write_text(original)
        results.append({"n": number, "change": label, "caught_by": by, "caught": caught})
        print(number, "CAUGHT" if caught else "SURVIVED", label, "|", by, flush=True)
    target = Path(__file__).with_name("mutations_raw.json")
    kept = {r["n"]: r for r in json.loads(target.read_text())} if target.exists() else {}
    kept.update({r["n"]: r for r in results})
    target.write_text(json.dumps([kept[n] for n in sorted(kept)], indent=1) + "\n")


main()
