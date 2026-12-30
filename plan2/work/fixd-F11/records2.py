"""Update collected_tests, cuts, unverified, contract_changes and notes of the F11 result records (python3 -I)."""
import json
P = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2"


def load(task):
    path = f"{P}/status/{task}.result.json"
    raw = open(path, encoding="utf-8").read()
    obj = json.loads(raw)
    assert json.dumps(obj, indent=1, ensure_ascii=False) + "\n" == raw, path
    return path, obj


def save(path, obj):
    open(path, "w", encoding="utf-8").write(json.dumps(obj, indent=1, ensure_ascii=False) + "\n")


# ---- T31
path, r = load("T31")
assert r["collected_tests"] == 49
r["collected_tests"] = 50
old = r["unverified"][1]
assert old.startswith("An empty player_id is read as a player with an empty name")
r["unverified"][1] = (
    "A first_seen after a day on which the player is active is not refused by the reader: it shows as a failed identity "
    "of the transition that reads it, and no test here pairs such a file with the tie-out of T32. The point of the "
    "reader that no test guarded was the empty player_id, which was read as a player with an empty name and is now "
    "refused by a row of its own; the refusal of a player with two first_seen dates was not the unguarded point (it has "
    "its own row, and two changes to it are refused by that row)."
)
r["contract_changes"].append({
    "name": "readers.players.read_players: an empty player_id",
    "was": "the contract lists three refusals for the players file (a missing or another column, a date or first_seen that is not ISO, a player twice on one date); a row with no player_id was read as a player named '' (several of them on one date were refused as a player listed twice)",
    "now": "also refuses an empty player_id: '<file>: row <n>, column player_id: (empty) is not a player id; a row names a player', counted with the other unreadable cells; the row is not checked as a player for a repeat",
    "why": "a row that names no player is a fault of the export, and read as one player it would pass the tie-out of the daily counts in place of a real row, with one new player too many. No stub signature changes.",
})
save(path, r)

# ---- T33
path, r = load("T33")
assert r["collected_tests"] == 127
r["collected_tests"] = 129
r["cuts"].append(
    "tests/test_retention_reader.py: the refusal row 'total rows only plus a percent column' (a table whose only segment "
    "column is a percent beside rows that all say `all`) was not kept: of the seven changes made to the new refusal, none "
    "was refused by it alone, and the row of a percent column on every one of 61 rows and the row of total rows written "
    "`All` are refused by every change that it is refused by."
)
r["unverified"].append(
    "A column after the six fixed ones is told from a segment only by `all` in some row of it: a wide file (one column per "
    "age) and a file of percents only are still not read, and two extra columns that hold `all` in no row still get the "
    "refusal of two or more segment columns, not the words for one column. The words of the new refusal were tried on typed "
    "tables; no real export was seen."
)
r["contract_changes"].append({
    "name": "read_retention: a column that holds all in no row",
    "was": "every column after the six fixed ones was read as a segment column: a percent, a rate or a note column was one, and total rows written blank or All were read as one more value of the segment, so a file with a percent column was refused for its count of values or accepted and every figure of it withheld by the data checks",
    "now": "a column that holds `all` in no row is refused when it is the only one: '<file>: column <name> is not one of the fixed columns and holds `all` in no row; remove it if it is a percent, a rate or a note, and write `all` in the total rows if it is a segment'; the check comes before the limit on the segment values; two such columns keep the refusal of two or more segment columns",
    "why": "the contract's table gives a segment column its total rows, written `all`; a column without them is no segment of the table",
})
save(path, r)

# ---- T34
path, r = load("T34")
assert r["collected_tests"] == 64
r["collected_tests"] = 68
r["cuts"].append(
    "tests/test_retention_pipeline.py: the row of the spelling test for a segment spelled exactly as the breakdown spells it "
    "was not kept: the change that fails such a segment is refused by 20 tests of the pipeline that run both files through "
    "`rows_complete` (among them test_a_cohort_that_is_not_yet_due_and_has_no_row_is_not_0_installs, which asserts that the "
    "check passed), and by the other three rows of the test."
)
r["unverified"].append(
    "The two tables are joined by the exact spelling and `rows_complete` fails only a difference of letter case (compared "
    "with casefold) between a retention column or segment value and the breakdown's; a segment that is spelled otherwise, or "
    "that the breakdown lacks in any letters, meets no row and is not reported. A failed `rows_complete` withholds every "
    "figure of the run, so one segment written `ios` in one file and `iOS` in the other stops the report from printing "
    "figures until a file is changed; that it is a failed check and not a note on the run is the plan's choice, not the "
    "contract's, and was not put to the owner."
)
r["unverified"].append(
    "Wide retention files (one column per age) and files of percents only are still not read: the reader tells a segment "
    "column from another column only by the `all` of its total rows, so an extra column that does hold `all` in some row is "
    "read as a segment, and two extra columns that hold it in none are refused as two segment columns."
)
r["contract_changes"].append({
    "name": "rows_complete fails a retention segment or column that the breakdown spells in other letters",
    "was": "a retention column or segment value that differs from the breakdown's only in letter case ('ios' for 'iOS', the header 'Platform' for 'platform') was accepted with no data check; the join of the installs to the movement was lost and the run ended in new_players_not_read or cannot_say for a cause that no line named",
    "now": "rows_complete fails, with 'retention platform=ios and breakdown platform=iOS differ only in letter case' or 'retention column Platform and breakdown column platform differ only in letter case', each fault counted as one missing or duplicate row ('2 missing or duplicate rows; first: ...' for two); the failed check withholds every entry family of every window (action fix_tracking); a retention segment that the breakdown lacks in any letters is no fault",
    "why": "the two files are joined by the exact spelling, and a join that finds no row must not pass in silence; the contract's rows_complete (no missing period between the first and the last) says nothing of a spelling",
})
r["notes_for_later_tasks"].append(
    "A retention column or segment value that differs from the breakdown's only in letter case now fails rows_complete (the "
    "blocker reads 'the check missing or duplicate rows failed: retention platform=ios and breakdown platform=iOS differ only "
    "in letter case'); a test that edits the case of a segment in one file and expects the figures must edit both."
)
save(path, r)
print("records2 done")
