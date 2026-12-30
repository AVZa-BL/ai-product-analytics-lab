"""Append the F11 mutations and notes to work/Tnn/mutations.json and status/Tnn.result.json (python3 -I)."""
import json
P = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2"

def load(path):
    raw = open(path, encoding="utf-8").read()
    obj = json.loads(raw)
    assert json.dumps(obj, indent=1, ensure_ascii=False) + "\n" == raw, path
    return obj

def save(path, obj):
    open(path, "w", encoding="utf-8").write(json.dumps(obj, indent=1, ensure_ascii=False) + "\n")

RT = "tests/test_retention_reader.py::test_what_a_retention_export_cannot_say_is_refused_with_the_phrase_that_names_it"
PL = "tests/test_players.py::test_what_a_players_file_cannot_say_is_refused_with_the_phrase_that_names_it"
QL = "tests/test_retention_pipeline.py::test_a_segment_that_the_breakdown_spells_in_other_letters_fails_rows_complete"
MUTATIONS = {
    "T31": [
        ("players: an empty player_id is not refused", f"{PL}[an-empty-player_id-is-no-player-and-is-not-listed-twice]"),
        ("players: an empty player_id goes on to the check of a player twice on one date", f"{PL}[an-empty-player_id-is-no-player-and-is-not-listed-twice]"),
    ],
    "T33": [
        ("retention reader: the column that no row calls `all` is not looked for", f"{RT}[a-percent-column-on-every-row-is-no-segment-however-many-values]"),
        ("retention reader: two columns that no row calls `all` are refused as one", f"{RT}[a-row-split-by-two-dimensions]"),
        ("retention reader: `All` is read as the total label", f"{RT}[total-rows-written-All-and-not-all]"),
        ("retention reader: the column that no row calls `all` is looked for after the limit on the segment values", f"{RT}[a-percent-column-on-every-row-is-no-segment-however-many-values]"),
        ("retention reader: a column that no row calls `all` is refused only when the table has more than one segment column", f"{RT}[total-rows-written-All-and-not-all]"),
        ("retention reader: a column that no row calls `all` is refused only when another column splits a row", f"{RT}[total-rows-written-All-and-not-all]"),
        ("retention reader: only the first row is asked for `all`", "tests/test_retention_reader.py::test_the_case_tables_are_read_row_for_row[two-weeks]"),
    ],
    "T34": [
        ("rows_complete: a segment of the retention table that the breakdown writes in other letters is not looked for", f"{QL}[a-value-in-other-letters]"),
        ("rows_complete: a column of the retention table in other letters is not named", f"{QL}[a-column-in-other-letters]"),
        ("rows_complete: a value spelled as the breakdown spells it is a fault too", f"{QL}[a-segment-the-breakdown-lacks]"),
        ("rows_complete: a value is compared with its case kept", f"{QL}[a-value-in-other-letters]"),
        ("rows_complete: a value that the breakdown does not hold in any letters is a fault", f"{QL}[a-segment-the-breakdown-lacks]"),
        ("rows_complete: a column is compared with its case kept", f"{QL}[a-column-in-other-letters]"),
        ("rows_complete: the faults of other letters come in reverse order", f"{QL}[two-values-in-other-letters-are-two]"),
    ],
}
for task, rows in MUTATIONS.items():
    mpath = f"{P}/work/{task}/mutations.json"
    rpath = f"{P}/status/{task}.result.json"
    muts = load(mpath)
    res = load(rpath)
    assert muts == res["mutations"], task
    muts = muts + [{"change": c, "caught_by": b, "caught": True} for c, b in rows]
    res["mutations"] = muts
    save(mpath, muts)
    save(rpath, res)
    print(task, len(muts))
