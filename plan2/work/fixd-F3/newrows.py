"""Build the new rows of tests/data/rules/reasons.json (F3) from the rows that are there.
Usage: python3 -I newrows.py <reasons.json> <contrast.json>: rewrites reasons.json with the new rows at its end."""
import copy
import json
import sys
from pathlib import Path

path, contrast_path = Path(sys.argv[1]), Path(sys.argv[2])
NEW_IDS = ("D16-investigate", "D16-installs", "D16-clauses", "D16-name")
rows = [r for r in json.loads(path.read_text()) if r["id"] not in NEW_IDS]
contrast = json.loads(contrast_path.read_text())

M = "Daily active players"
EV5 = 'event|ev="ev5"|stat="description"'
INWIN = f'relation|metric="{M}"|win="W1"|seg="platform=iOS"|ev="ev5"|stat="in_window"'
CAVEAT = 'coverage|stat="caveat"'
OWN = f'split|metric="{M}"|win="W1"|dim="platform"|seg="platform=iOS"|stat="own_change_pct"'
SHARE = 'parameters|name="share_percent"|stat="list"'
WEEKS = 'parameters|name="duration_weeks"|stat="list"'
INSTALLS_CHANGE = 'installs|win="W1"|dim="platform"|seg="platform=iOS"|stat="change_pct"'

ORDER_PASS = next(r for r in rows if r["id"] == "D16-order" and r["ok"] and r["fixture"] == "noretention" and r["prior"])
FREE_PASS = next(r for r in rows if r["id"] == "D16-free" and r["ok"] and r["fixture"] == "noretention")
CASE_TYPED = next(r for r in contrast if r["id"] == "D16-order" and r["ok"] and r["fixture"] == "case")
CASE_FREE = next(r for r in contrast if r["id"] == "D16-free" and r["ok"] and r["fixture"] == "case")


def variant(template, **changes):
    row = copy.deepcopy(template)
    row.update(changes)
    return row


def investigate(text, *, fixture, source="release_notes", cause="release_content",
                predicts="segment_holds_movement", cites=(EV5, INWIN, CAVEAT, OWN), event="ev5"):
    return {
        "id": "D16-investigate", "ok": False, "why": "D16 investigation shape", "section": "recommendations",
        "kind": "hypothesis", "text": text, "cites": list(cites), "metric": M, "windows": "W1",
        "segment": "platform=iOS", "event": event, "age": "none", "cause_kind": cause, "predicts": predicts,
        "check": f"read_source {source}", "action": "investigate", "expect": None, "fixture": fixture,
        "others": None, "prior": [],
    }


new = []
OBS = "iOS daily active players fell 12.07%."
# a recommendation typed as an investigation: where the gate of its event is closed, and where it is open
new.append(investigate(f"Roll back iOS 3.4 for iOS players and read the release notes for iOS: {OBS}", fixture="retention6w"))
new.append(investigate(f"Roll back iOS 3.4 for iOS players. Read the release notes for iOS: {OBS}", fixture="retention6w"))
new.append(investigate(
    f"Pause paid acquisition for iOS and read the acquisition calendar for iOS: iOS installs fell 49.40% while {OBS}",
    fixture="case", source="acquisition_calendar", cause="acquisition", predicts="new_players_move_with_movement",
    cites=(INSTALLS_CHANGE, OWN), event="none"))
# the slots of the frame: the source of its own check, its own segment and an observation after the colon
new.append(investigate(f"Read the sdk changelog for iOS: {OBS}", fixture="case"))
new.append(investigate(f"Read the release notes for iOS players: {OBS}", fixture="case"))
new.append(investigate("Read the release notes for iOS:", fixture="case"))
# a split_by investigation is in the frame as well
SPLIT = next(r for r in json.loads((path.parent / "gates.json").read_text()) if r["id"] == "D8" and r["fixture"] == "tiny" and r["check"] == "split_by platform")
new.append(variant(SPLIT, id="D16-investigate", ok=False, why="D16 investigation shape",
                   text="Disable the paywall for iOS players: iOS fell 12.07%."))
# the segment of the frame is named by its values, `the total` for all
READ = next(r for r in json.loads((path.parent / "gates.json").read_text()) if r["id"] == "D16" and r["check"] == "read_source acquisition_calendar")
for label, segment, cite, observation in (
    ("US", "country=US", 'split|metric="Daily active players"|win="W1"|dim="country"|seg="country=US"|stat="own_change_pct"', "the US fell 9.79%."),
    ("iOS US", "platform=iOS;country=US", 'split|metric="Daily active players"|win="W1"|dim="(crossed)"|seg="platform=iOS;country=US"|stat="own_change_pct"', "iOS US fell 11.54%."),
    ("the total", "all", 'movement|metric="Daily active players"|win="W1"|seg="all"|stat="change_pct"', "daily active players fell 7.99%."),
):
    new.append(variant(READ, id="D16-investigate", fixture="case", segment=segment, cites=[cite],
                       text=f"Read the acquisition calendar for {label}: {observation}"))
# condition 7 is discharged by a sentence of that frame and by no other
for bad in (
    "Do not read the acquisition calendar for iOS: x",
    "The acquisition calendar for iOS was read: x",
    "Check iOS: x",
    "Pause paid acquisition for iOS and read the acquisition calendar for iOS: x",
):
    row = variant(ORDER_PASS, id="D16-investigate", ok=False, why="D16 condition 7")
    row["prior"] = [[*row["prior"][0], bad]]
    new.append(row)

# conditions 5 and 6 are read in the clauses after the first
first, *clauses = FREE_PASS["text"].split("; ")
assert clauses[1].startswith("other listed events") and clauses[2] == "the log may be incomplete"
assert clauses[3].endswith("could not be checked, and retention was not read.")
UNREAD = clauses[3].removesuffix(".")
COUNTS, INCOMPLETE = clauses[1], clauses[2]
lie = first + ", with partial window, late-arriving data, definition or tracking change and players tie-out all passed and retention was not read"
new.append(variant(FREE_PASS, id="D16-clauses", ok=False, why="D16 condition 6",
                   text="; ".join([lie, clauses[0], COUNTS, INCOMPLETE]) + "."))
new.append(variant(FREE_PASS, id="D16-clauses", ok=False, why="D16 condition 5",
                   text="; ".join([first + ", with " + COUNTS, clauses[0], INCOMPLETE, UNREAD]) + "."))
new.append(variant(FREE_PASS, id="D16-clauses", ok=False, why="D16 condition 5",
                   text="; ".join([first + ", though the log may be incomplete", clauses[0], COUNTS, UNREAD]) + "."))

# the clause of the installs that the ledger allows
DAILY, NONE = "the daily installs of the scope were not read", "the installs of the scope were not read"
STATEMENT = "iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23"
assert STATEMENT in CASE_TYPED["text"] and STATEMENT in CASE_FREE["text"]
n_pa = 9


def installs_row(template, fixture, clause, ok, why=""):
    text = template["text"].replace(STATEMENT, clause)
    cites = template["cites"][:n_pa] + ([c for c in template["cites"] if c.endswith('stat="lag_start"')])
    return variant(template, id="D16-installs", ok=ok, why=why, text=text, cites=cites, fixture=fixture)


new.append(installs_row(CASE_TYPED, "weekcohorts", DAILY, True))
new.append(installs_row(CASE_FREE, "weekcohorts", DAILY, True))
new.append(installs_row(CASE_TYPED, "weekcohorts", NONE, False, "D16 installs statement"))
new.append(installs_row(CASE_FREE, "noinstalls", NONE, True))

# an event whose name holds a marker
NAME = "iOS 3.4 to improve onboarding"
named = FREE_PASS["text"].replace("Hold back the iOS 3.4 tutorial", f"Hold back {NAME}").replace("; iOS 3.4 precedes", f"; {NAME} precedes")
assert named.count(NAME) == 2
new.append(variant(FREE_PASS, id="D16-name", fixture="named_marker", text=named))
new.append(variant(FREE_PASS, id="D16-name", ok=False, why="D16 free text: relative or purpose marker",
                   fixture="named_marker",
                   text=named.replace("for 2 weeks and compare", "for 2 weeks to stop the crash and compare")))

path.write_text(json.dumps(rows + new, indent=2, ensure_ascii=False) + "\n")
print(len(rows), "rows kept,", len(new), "added")
