"""A private copy of the package as it stood before the task's source changes (for the red run)."""
import re, shutil, sys
from pathlib import Path

P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
SRC = P / "sandbox2/analyst-iv-diagnose/src/analyst_iv_diagnose"
PRE = P / "work/T32/pre/analyst_iv_diagnose"
if PRE.parent.exists():
    shutil.rmtree(PRE.parent)
PRE.parent.mkdir(parents=True)
shutil.copytree(SRC, PRE, ignore=shutil.ignore_patterns("__pycache__"))

def edit(name, *pairs):
    path = PRE / name
    s = path.read_text()
    for old, new in pairs:
        assert s.count(old) == 1, (name, old[:60], s.count(old))
        s = s.replace(old, new)
    path.write_text(s)

def cut(name, start, end=None):
    """Remove the text from `start` up to (not including) `end`, or to the end of the file."""
    path = PRE / name
    s = path.read_text()
    i = s.index(start)
    j = len(s) if end is None else s.index(end, i)
    path.write_text(s[:i] + s[j:])

edit("quality.py",
 ("from analyst_iv_diagnose.readers.players import Players\n", ""),
 ('NO_PLAYERS_FILE: Final = "no players file was given"  # why `players_tie_out` cannot run\n', ""),
 ("    players: Players | None = None,\n", "    players: object | None = None,\n"),
 ("""    The windows are built before the checks run, so `window_shape` has passed by then; the
    retention table is not read by any check yet. `changelog` is the rows of the change log,
    `None` when no log was given, and `players` the players file as read, `None` when none was.
""", """    The windows are built before the checks run, so `window_shape` has passed by then; the
    retention table and the players file are not read by any check yet. `changelog` is the rows of
    the change log, `None` when no log was given.
"""),
 ("        _players_tie_out(players, breakdown, windows),\n", '        _check("players_tie_out", "not_checkable", "no players file was given"),\n'))
cut("quality.py", "\n\ndef _players_tie_out(")
edit("computed_table.py",
 ('# a value written as an entry with no text: a share under its floor, a change from no one\n_BLANK: Final[str] = ""\n', '_BLANK: Final[str] = ""  # a value written as an entry with no text: a share under its floor\n'),
 ('{("split", "share_of_change"), ("relation", "scope_share"), ("lifecycle", "new_change_pct")}', '{("split", "share_of_change"), ("relation", "scope_share")}'),
 ('"""The ids of the entries a failed check withholds and of those written with no text."""', '"""The ids of the entries a failed check or a share floor withholds."""'),
 ("from analyst_iv_diagnose.lifecycle import METRIC, Transition, lifecycle_offered\n", ""),
 ("    lifecycle: tuple[Transition, Transition] | None = None  # the current window's, then the base's\n", "    lifecycle: tuple[object, ...] | None = None\n"),
 ('NOT_YET: Final[Mapping[str, str]] = {\n', 'NOT_YET: Final[Mapping[str, str]] = {\n    "lifecycle": "lifecycle",\n'),
 ('    "lifecycle": _lifecycle,\n', ""))
cut("computed_table.py", "def _lifecycle(computed", "_WRITERS: Final")
edit("diagnose.py",
 ("from analyst_iv_diagnose.lifecycle import transitions\n", ""),
 ("from analyst_iv_diagnose.readers.players import read_players\n", ""),
 ("        lifecycle=None if players is None else transitions(*players, windows),\n", ""))
s = (PRE / "diagnose.py").read_text()
i = s.index('    players = read_players(')
j = s.index("    stopped = replace(stopped, checks=checks)")
s = s[:i] + "    checks = run_checks(header, windows, breakdown, changelog=events)\n" + s[j:]
(PRE / "diagnose.py").write_text(s)
edit("cli.py", ('''    "players": "CSV: player_id,date,first_seen, one row for each player and active day; read for"
    " the lifecycle of the players (new, retained, resurrected, churned) and the players tie-out",
''', ""))
edit("gates.py",
 ("from analyst_iv_diagnose.lifecycle import lifecycle_offered\n", ""),
 ("    CHECK_NAMES,\n    NO_PLAYERS_FILE,\n", "    CHECK_NAMES,\n"),
 ("        *_lifecycle_blockers(ledger, header, checks),\n", ""))
cut("gates.py", "def _lifecycle_blockers(", "def _new_players_blocker(")
edit("hypotheses.py",
 ("L_DAYS, MOVE_FLOOR, SHARE_FLOOR", "L_DAYS, SHARE_FLOOR"),
 ('UNDER_MOVE_FLOOR: Final = "installs changed by less than the move floor"\n', ""),
 ("    UNDER_MOVE_FLOOR,\n)", '    "installs changed by less than the move floor",\n)'),
 ('    if predicts == "new_players_move_with_movement":\n        return _read_new_players(ledger, scope)\n', ""))
cut("hypotheses.py", "# The entries the fit of the new players reads", "def _split_of(")
edit("tables.py",
 ("# named_cause_row, free_text_notice, lifecycle_table.", "# named_cause_row, free_text_notice."),
 ("from analyst_iv_diagnose.lifecycle import METRIC\n", ""),
 ("from analyst_iv_diagnose.locations import FAMILIES, family_of", "from analyst_iv_diagnose.locations import family_of"))
cut("tables.py", "def lifecycle_table(", "def looks_line(")
edit("report.py",
 ("    lifecycle_table,\n", ""),
 ('        ("Lifecycle", lifecycle_table(ledger)),\n', ""))
edit("verify_claims.py",
 ("_singling, _absence, _lifecycle.", "_singling, _absence."),
 ("    lines += _lifecycle(plain, entries, own)\n", ""),
 ('    "lifecycle": _pattern(WORD_CLASSES["retention_lifecycle"].forms),\n    "churn": _pattern(("churn", "churned")),\n', ""))
cut("verify_claims.py", "def _lifecycle(", "def _event_lemmas(")
s = (PRE / "verify_claims.py").read_text()
i = s.index('    "retention_lifecycle": WordClass(')
j = s.index('    "premise_agreement"')
s = s[:i] + '    "retention_lifecycle": _empty("D19"),\n' + s[j:]
i = s.index('    "lifecycle": (\n        "retention word",')
j = s.index('    "absence": (\n        "absence form",')
s = s[:i] + s[j:]
(PRE / "verify_claims.py").write_text(s)
print("pre copy written")
