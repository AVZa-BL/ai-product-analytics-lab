"""The T30 quote of verify_claims.py without the lifecycle block: the T32 body (the old T30 body, byte-identical) minus
the lines that D19 adds, so that the T21 -> T30 diff holds the lifecycle lines no more and T21 -> T32 ... holds them."""
import sys
from pathlib import Path
src = Path(sys.argv[1]).read_text(encoding="utf-8")
s = src

def sub(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:70])
    s = s.replace(old, new)

sub("# _FRAME_PHRASES, _about_an_event, _singling, _absence, _lifecycle.\n",
    "# _FRAME_PHRASES, _about_an_event, _singling, _absence.\n")
sub('''    "retention_lifecycle": WordClass(
        rules=("D19",),
        forms=(
            "hazard", "survival", "churn faster", "lifetime", "left the game", "players left",
            "quit", "lost for good", "gone for good", "abandoned", "individual players",
            "individual users", "final", "settled", "locked",
        ),
    ),
''', '''    "retention_lifecycle": _empty("D19"),
''')
sub('''    "lifecycle": (
        "retention word",
        "is refused in a sentence about the flows of the players: the entries count players "
        "active on two days, so write the flow as they label it (churned: inactive this "
        "period, not gone for good)",
    ),
    "churn": (
        "churn without the check",
        "is refused unless the sentence cites the late-arriving data check: the last days of the "
        "export may not be complete, so write the flow as the entry labels it (churned: "
        "inactive this period)",
    ),
''', '')
sub('''    "lifecycle": _pattern(WORD_CLASSES["retention_lifecycle"].forms),
    "churn": _pattern(("churn", "churned")),
''', '')
sub('''def _lifecycle(plain: str, entries: list[Entry], own: str) -> list[_Line]:
    """D19. A sentence that cites a `lifecycle` entry is refused the words of a retention table,
    and `churn` and `churned` unless it also cites the late-arriving data check: a flow is a
    statement about two sets of days, not about what became of the players."""
    if not any(family_of(entry.location) == "lifecycle" for entry in entries):
        return []
    lines = _said("lifecycle", "D19", _words("lifecycle", plain, own))
    if SHORT_NAMES["late_arriving_data"] not in _named_checks(entries):
        lines += _said("churn", "D19", _words("churn", plain, own))
    return lines


''', '')
sub("    lines += _lifecycle(plain, entries, own)\n", "")
Path(sys.argv[2]).write_text(s, encoding="utf-8")
