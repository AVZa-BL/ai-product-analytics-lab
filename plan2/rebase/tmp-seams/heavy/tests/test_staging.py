"""Does staging turn a recorded data mapping into the three files Referee reads, or into questions?

Nothing is invented. The files hold the cells of the source as they are, in the columns the
mapping names, and a column of Referee's contract that the data does not fill is a question for
the data owner, never a placeholder. Most tests hand `resolve` and `stage` small tables built
here. Two run Referee on the clean synthetic export of tests/clean_export.py joined into ONE file
with other column names, which is the shape a hand-off often has; one more runs it on the odd cells
it staged.
"""

from __future__ import annotations

import csv
import functools
import io
import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

from analyst_iv.problems import Question
from analyst_iv.readers.csv import Table, read_csv
from analyst_iv.referee_bridge import RefereeRefusal, RefereeRun, run_referee
from analyst_iv.staging import (
    FILE_NAMES,
    ROLES,
    TABLES,
    DataClaim,
    Resolution,
    StagedExport,
    resolve,
    stage,
)
from tests import clean_export
from tests.referee_runs import CLEAN_EXPORTED_AT, REFEREE, clean_run, clean_spec

WIDE = "players.csv"
SECOND = "other.csv"
THIRD = "third.csv"
SPEC_ID = "clean_test_2026_11"
# The id that the wide file's own column holds. It is not the spec's (the export's rows carry the
# spec's id), so that a staging that took the spec's id and not the column's would be seen.
DATA_ID = "players_file_2026"
REFEREE_DATA_DOC = REFEREE / "docs" / "data-contract.md"
# The wide file's own names: which of its columns plays which role of which table of the contract.
WIDE_COLUMNS: dict[str, dict[str, str]] = {
    "assignments": {
        "experiment_id": "exp",
        "player_id": "uid",
        "arm": "bucket",
        "assigned_at_utc": "joined_at",
        "arm_config_version": "cfg",
    },
    "exposures": {
        "experiment_id": "exp",
        "player_id": "uid",
        "exposed_at_utc": "first_view_at",
        "arm_config_version": "cfg",
    },
    "outcomes": {
        "experiment_id": "exp",
        "player_id": "uid",
        "first_purchase_at_utc": "first_buy_at",
        "purchases_7d": "bought_7d",
    },
}
ASKED = "Ask the data owner"


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


@functools.cache
def wide_table() -> Table:
    """The clean export of 21 days (800 players) joined into one file with other column names, and
    an experiment id of its own."""
    with TemporaryDirectory() as folder:
        clean_export.write_export(folder, days=21)
        assigned = read_rows(Path(folder) / FILE_NAMES["assignments"])
        seen = {r["player_id"]: r for r in read_rows(Path(folder) / FILE_NAMES["exposures"])}
        bought = {r["player_id"]: r for r in read_rows(Path(folder) / FILE_NAMES["outcomes"])}
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(
        ["exp", "uid", "bucket", "joined_at", "cfg", "first_view_at", "bought_7d", "first_buy_at"]
    )
    for row in assigned:
        player = row["player_id"]
        writer.writerow(
            [
                DATA_ID,
                player,
                row["arm"],
                row["assigned_at_utc"],
                row["arm_config_version"],
                seen[player]["exposed_at_utc"],
                bought[player]["purchases_7d"],
                bought[player]["first_purchase_at_utc"],
            ]
        )
    table = read_csv(WIDE, out.getvalue().encode()).table
    assert table is not None  # an id-like column makes a dataset
    return table


def wide_claims(drop: Iterable[tuple[str, str]] = (), *, file: str = WIDE) -> list[DataClaim]:
    """The recorded mapping of the wide file, less the (table, role) pairs in `drop`."""
    skip = set(drop)
    return [
        DataClaim(table=table, role=role, file=file, column=column)
        for table, columns in WIDE_COLUMNS.items()
        for role, column in columns.items()
        if (table, role) not in skip
    ]


def resolved(
    claims: Sequence[DataClaim] | None = None,
    tables: Mapping[str, Table] | None = None,
    *,
    metrics: Sequence[str] = ("purchased_7d",),
    experiment_id: str | None = None,
    stated_id: str | None = None,
) -> Resolution:
    """`resolve` with the wide file and its mapping unless told otherwise."""
    return resolve(
        wide_claims() if claims is None else claims,
        {WIDE: wide_table()} if tables is None else tables,
        metrics=metrics,
        spec_id=SPEC_ID,
        experiment_id=experiment_id,
        stated_id=stated_id,
    )


def edited(table: Table, column: str, cells: Mapping[int, str]) -> Table:
    """The table with some cells of one column replaced (row index -> new cell)."""
    at = table.header.index(column)
    rows = tuple(
        tuple(cells.get(i, cell) if j == at else cell for j, cell in enumerate(row))
        for i, row in enumerate(table.rows)
    )
    return replace(table, rows=rows)


def staged_rows(staged: StagedExport, table: str) -> list[list[str]]:
    with (staged.directory / FILE_NAMES[table]).open(encoding="utf-8", newline="") as handle:
        return list(csv.reader(handle))


def stage_wide(table: Table, folder: Path) -> StagedExport:
    """Resolve and stage a version of the wide file; Referee reads what comes out."""
    found = resolved(None, {WIDE: table})
    assert found.data_map is not None, (found.problems, found.questions)
    return stage(found.data_map, {WIDE: table}, folder)


def review(staged: StagedExport) -> RefereeRun:
    return run_referee(
        clean_spec(),
        staged.directory,
        experiment_id=staged.experiment_id,
        exported_at=CLEAN_EXPORTED_AT,
    )


def test_a_wide_player_file_stages_to_the_export_referee_reviews_identically(tmp_path):
    staged = stage_wide(wide_table(), tmp_path / "out" / "staged")  # a folder that is made
    assert staged.experiment_id == DATA_ID  # the id the data's own column holds, not the spec's
    assert staged.rows == {"assignments": 800, "exposures": 800, "outcomes": 800}
    # Every verdict, finding, count and number of Referee's two reviews, as for the original files:
    # the experiment id is the one thing that differs, as the column of the wide file has its own.
    original = clean_run()
    assert replace(review(staged), experiment_id=original.experiment_id) == original


def test_never_exposed_players_stay_in_assignments_only(tmp_path):
    never_seen = {i: "" for i in range(0, 800, 10)}  # 80 players have no exposure time
    table = edited(wide_table(), "first_view_at", never_seen)
    staged = stage_wide(table, tmp_path)  # a folder that is there
    assert staged.rows == {"assignments": 800, "exposures": 720, "outcomes": 800}
    run, original = review(staged), clean_run()
    # Referee's sample ratio check counts every assigned player, exposed or not.
    assert run.population.assigned == original.population.assigned
    assert run.statistics.srm == original.statistics.srm
    assert sum(run.population.analysed.values()) == 720


def claim(table: str, role: str, column: str, file: str = WIDE) -> DataClaim:
    return DataClaim(table=table, role=role, file=file, column=column)


@pytest.mark.parametrize(
    "role", [pytest.param(r, id=f"{r.table}.{r.column}") for r in ROLES if r.required]
)
def test_every_missing_contract_column_is_a_question_and_nothing_is_staged(role):
    found = resolved(wide_claims(drop=[(role.table, role.column)]))
    assert found.data_map is None  # nothing to stage
    assert found.problems == ()
    assert found.questions == (
        Question(kind="data", path=f"data.{role.table}.{role.column}", text=role.ask),
    )
    assert role.ask.startswith(ASKED)


def test_nothing_mapped_asks_for_everything_at_once():
    found = resolved([], {})  # no claim, and no per-player table among the inputs
    assert found.data_map is None and found.problems == ()
    every_required = [f"data.{r.table}.{r.column}" for r in ROLES if r.required]
    assert [q.path for q in found.questions] == [*every_required, "data.outcomes.purchased_7d"]
    assert {q.kind for q in found.questions} == {"data"}
    assert all(q.text.startswith(ASKED) for q in found.questions)


@pytest.mark.parametrize(
    ("metrics", "role", "asked"),
    [
        pytest.param(("purchased_7d",), "purchased_7d", [], id="a-column-of-its-own-name"),
        pytest.param(
            ("revenue_usd_7d",), "purchases_7d", ["data.outcomes.revenue_usd_7d"], id="not-revenue"
        ),
    ],
)
def test_a_metric_the_spec_reads_needs_a_column(metrics, role, asked):
    claims = wide_claims(drop=[("outcomes", "purchases_7d")]) + [
        claim("outcomes", role, "bought_7d")
    ]
    found = resolved(claims, metrics=metrics)
    assert found.problems == ()
    assert [q.path for q in found.questions] == asked
    assert all(q.text.startswith(ASKED) for q in found.questions)
    assert (found.data_map is None) == bool(asked)
    if found.data_map is not None:
        assert found.data_map.outcomes.columns[role] == "bought_7d"


@pytest.mark.parametrize(
    ("changes", "added", "where", "says"),
    [
        pytest.param(
            {("assignments", "arm"): {"column": "Bucket"}},
            [],
            "data.assignments.arm",
            "'Bucket' is not a column of 'players.csv'",
            id="a-column-that-is-not-in-the-header",
        ),
        pytest.param(
            {("exposures", "exposed_at_utc"): {"file": "results.xlsx"}},
            [],
            "data.exposures.exposed_at_utc",
            "'results.xlsx' is not a per-player table among the inputs (players.csv, other.csv)",
            id="a-file-that-is-not-an-input",
        ),
        pytest.param(
            {},
            [claim("assignments", "arm", "uid")],
            "data.assignments.arm",
            "claimed more than once",
            id="a-role-claimed-twice",
        ),
        pytest.param(
            {},
            [claim("assignments", "exposed_at_utc", "first_view_at")],
            "data.assignments.exposed_at_utc",
            "not a role of the assignments table",
            id="a-role-of-another-table",
        ),
        pytest.param(
            {},
            [claim("events", "arm", "bucket")],
            "data.events.arm",
            "'events' is not a table of the contract",
            id="an-unknown-table",
        ),
        pytest.param(
            {("assignments", "arm"): {"file": SECOND}},
            [],
            "data.assignments",
            "mapped from more than one file (other.csv, players.csv)",
            id="a-table-from-two-files",
        ),
    ],
)
def test_claims_are_checked_against_the_files(changes, added, where, says):
    claims = [replace(c, **changes.get((c.table, c.role), {})) for c in wide_claims()] + added
    tables = {WIDE: wide_table(), SECOND: replace(wide_table(), file=SECOND)}
    found = resolved(claims, tables)
    assert found.data_map is None
    assert found.questions == ()  # a claim with a defect is not also a missing column
    (problem,) = found.problems
    assert (problem.code, problem.where, problem.repairable) == ("DATA", where, True)
    assert says in problem.message


def small(ids: Sequence[str]) -> Table:
    """A table of the wide file's shape with one row for each given experiment id."""
    rows = tuple(
        (i, f"p{n}", "control", "2026-04-11T00:00:00Z", "1", "2026-04-11T01:00:00Z", "0", "")
        for n, i in enumerate(ids)
    )
    return Table(file=SECOND, header=wide_table().header, rows=rows)


NO_ID_COLUMN = [(table, "experiment_id") for table in TABLES]


def injected(experiment: str, tables: str) -> str:
    return (
        f"experiment_id {experiment!r} is written on every row of {tables};"
        " no column of the data holds it"
    )


def left_out(table: str) -> str:
    return (
        f"{table}: 2 row(s) of other experiments left out (column 'exp' of 'other.csv' is not 'a')"
    )


SEVERAL = (
    "the export holds several experiments; the rows of 'a', the id registered for this test"
    " (see Mapping), were read"
)


@pytest.mark.parametrize(
    ("ids", "dropped", "named", "stated", "rows", "printed"),
    [
        pytest.param(
            ["a", "a"],
            NO_ID_COLUMN,
            "x",
            None,
            {"assignments": 2, "exposures": 2, "outcomes": 2},
            (injected("x", "assignments, exposures, outcomes"),),
            id="no-column-holds-an-id",
        ),
        pytest.param(
            ["a", "b", "a", "A"],
            [],
            "a",
            None,
            {"assignments": 2, "exposures": 2, "outcomes": 2},
            (SEVERAL, left_out("assignments"), left_out("exposures"), left_out("outcomes")),
            id="one-of-several",
        ),
        pytest.param(
            ["a", "b", "a", "A"],
            [],
            None,
            "a",
            {"assignments": 2, "exposures": 2, "outcomes": 2},
            (SEVERAL, left_out("assignments"), left_out("exposures"), left_out("outcomes")),
            id="the-id-the-brief-states-is-one-of-several",
        ),
        pytest.param(
            ["a", "b", "a", "A"],
            NO_ID_COLUMN[1:],
            "a",
            None,
            {"assignments": 2, "exposures": 4, "outcomes": 4},
            (SEVERAL, injected("a", "exposures, outcomes"), left_out("assignments")),
            id="a-column-for-one-table-only",
        ),
    ],
)
def test_a_document_names_the_experiment_and_only_its_rows_are_staged(
    tmp_path, ids, dropped, named, stated, rows, printed
):
    tables = {SECOND: small(ids)}
    found = resolved(
        wide_claims(dropped, file=SECOND), tables, experiment_id=named, stated_id=stated
    )
    assert found.questions == () and found.problems == ()
    chosen = named or stated
    assert found.data_map is not None and found.data_map.experiment_id == chosen
    staged = stage(found.data_map, tables, tmp_path / "staged")
    assert staged.experiment_id == chosen
    assert staged.rows == rows
    assert {r[0] for table in TABLES for r in staged_rows(staged, table)[1:]} == {chosen}
    assert staged.assumptions == printed


@pytest.mark.parametrize(
    ("ids", "elsewhere", "named", "stated", "says"),
    [
        pytest.param(
            ["b", "b"],
            ["a", "a"],
            None,
            None,
            "the data holds several experiment ids ('a', 'b') and no document says which"
            " is under review: write a sentence of the brief that names it, such as 'The export"
            " holds the experiment' followed by the id of this test (one of those ids)",
            id="two-ids-in-two-files",
        ),
        pytest.param(
            [f"e{n:02d}" for n in range(12)],
            None,
            None,
            None,
            "('e00', 'e01', 'e02', 'e03', 'e04', 'e05', 'e06', 'e07', 'e08', 'e09' and 2 more)",
            id="a-long-list-is-cut",
        ),
        pytest.param(
            ["a", "b"],
            None,
            None,
            "z",
            "the data holds several experiment ids ('a', 'b') and no document says which",
            id="the-id-the-brief-states-is-none-of-several",
        ),
        pytest.param(
            ["a", "b"],
            None,
            "z",
            None,
            "the document names experiment 'z' but the data holds only ('a', 'b')",
            id="the-named-one-is-not-in-the-data",
        ),
    ],
)
def test_an_experiment_id_nothing_can_choose_is_a_question(ids, elsewhere, named, stated, says):
    tables, claims = {SECOND: small(ids)}, wide_claims(file=SECOND)
    if elsewhere is not None:  # the outcomes come from a file of their own
        tables[THIRD] = replace(small(elsewhere), file=THIRD)
        claims = [replace(c, file=THIRD) if c.table == "outcomes" else c for c in claims]
    found = resolved(claims, tables, experiment_id=named, stated_id=stated)
    assert found.data_map is None and found.problems == ()
    (question,) = found.questions
    assert (question.kind, question.path) == ("ambiguous", "data.experiment_id")
    assert says in question.text


def test_cells_pass_through_unchanged_and_only_the_mapped_columns_are_written(tmp_path):
    tables = {
        "assign.csv": Table(
            file="assign.csv",
            header=("pid", "grp", "when", "ver", "note"),
            rows=(
                ("p1", "a,b", "2026-04-11 00:02:25+00", "007", "x"),  # a comma, leading zeros
                ("p2", 'say "hi"', "2026-04-11 00:02:25", "1", ""),  # a quote, a naive time
                ("p3", "two\nlines", "2026-04-11T00:00:00z", "", "y"),  # a line break, a blank
                ("p4", "c", "2026-04-11T06:16:48+05:30", "1", "z"),  # an offset that is not UTC
            ),
        ),
        "seen.csv": Table(
            file="seen.csv",
            header=("pid", "seen", "ver", "surface"),
            rows=(
                ("p1", "2026-04-11 00:04:33+00", "1", "page"),
                ("p1", "2026-04-12 00:04:33+00", "2", "page"),  # a second exposure stays
                ("p2", "", "", "page"),  # no exposure time, no row
                ("p3", "2026-04-11 09:00:00+00", "", "page"),
                ("p4", "2026-04-11 01:30:00+00", "1", "page"),
            ),
        ),
        "bought.csv": Table(
            file="bought.csv",
            header=("pid", "buy", "n", "score", "memo"),
            rows=(
                ("p1", "", "0", "0.5", "x"),
                ("p2", "2026-04-12 00:00:00+00", "1", "1.25", ""),
                ("p3", "", "0", "7", "z"),
                ("p4", "", "0", "2", ""),
            ),
        ),
    }
    plays = {  # in the order a model might claim them, not the contract's
        ("outcomes", "tutorial_done"): ("bought.csv", "score"),
        ("assignments", "arm_config_version"): ("assign.csv", "ver"),
        ("assignments", "assigned_at_utc"): ("assign.csv", "when"),
        ("assignments", "arm"): ("assign.csv", "grp"),
        ("assignments", "player_id"): ("assign.csv", "pid"),
        ("exposures", "arm_config_version"): ("seen.csv", "ver"),
        ("exposures", "exposed_at_utc"): ("seen.csv", "seen"),
        ("exposures", "player_id"): ("seen.csv", "pid"),
        ("outcomes", "purchases_7d"): ("bought.csv", "n"),
        ("outcomes", "first_purchase_at_utc"): ("bought.csv", "buy"),
        ("outcomes", "player_id"): ("bought.csv", "pid"),
    }
    claims = [claim(t, r, column, file) for (t, r), (file, column) in plays.items()]
    found = resolve(claims, tables, metrics=["tutorial_done"], spec_id="exp_1", experiment_id=None)
    assert found.data_map is not None, (found.problems, found.questions)
    staged = stage(found.data_map, tables, tmp_path / "staged")
    assert staged.rows == {"assignments": 4, "exposures": 4, "outcomes": 4}
    assert staged_rows(staged, "assignments") == [
        ["experiment_id", "player_id", "arm", "assigned_at_utc", "arm_config_version"],
        ["exp_1", "p1", "a,b", "2026-04-11 00:02:25+00", "007"],
        ["exp_1", "p2", 'say "hi"', "2026-04-11 00:02:25", "1"],
        ["exp_1", "p3", "two\nlines", "2026-04-11T00:00:00z", ""],
        ["exp_1", "p4", "c", "2026-04-11T06:16:48+05:30", "1"],
    ]
    assert staged_rows(staged, "exposures") == [
        ["experiment_id", "player_id", "exposed_at_utc", "arm_config_version"],
        ["exp_1", "p1", "2026-04-11 00:04:33+00", "1"],
        ["exp_1", "p1", "2026-04-12 00:04:33+00", "2"],
        ["exp_1", "p3", "2026-04-11 09:00:00+00", ""],
        ["exp_1", "p4", "2026-04-11 01:30:00+00", "1"],
    ]
    assert staged_rows(staged, "outcomes") == [
        ["experiment_id", "player_id", "first_purchase_at_utc", "purchases_7d", "tutorial_done"],
        ["exp_1", "p1", "", "0", "0.5"],
        ["exp_1", "p2", "2026-04-12 00:00:00+00", "1", "1.25"],
        ["exp_1", "p3", "", "0", "7"],
        ["exp_1", "p4", "", "0", "2"],
    ]
    assert staged.assumptions == (
        "experiment_id 'exp_1' is written on every row of assignments, exposures, outcomes;"
        " no column of the data holds it",
        "exposures: 1 row(s) of 'seen.csv' have no exposure time and are not written;"
        " a player left with no exposure row counts as assigned and never exposed",
    )
    # Referee reads those files, and refuses each cell that is not a UTC instant in its own words.
    with pytest.raises(RefereeRefusal) as refused:
        run_referee(clean_spec(), staged.directory, experiment_id="exp_1")
    refusals = sorted(problem.split(": ", 1)[1] for problem in refused.value.problems)
    assert refusals == [
        "column 'arm_config_version': must not be empty",  # in the assignments file
        "column 'arm_config_version': must not be empty",  # and in the exposures file
        "column 'assigned_at_utc': must be an ISO 8601 timestamp, got '2026-04-11T00:00:00z'",
        "column 'assigned_at_utc': must be in UTC (offset 0), got '2026-04-11T06:16:48+05:30'",
        "column 'assigned_at_utc': must carry a UTC offset (Z, +00 or +00:00),"
        " got '2026-04-11 00:02:25'",
    ]


def test_the_roles_are_the_columns_of_referees_published_data_contract():
    files = {name: table for table, name in FILE_NAMES.items()}
    published: dict[tuple[str, str], bool] = {}
    table = None
    for line in REFEREE_DATA_DOC.read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            heading = re.fullmatch(r"### `(.+)`", line)
            table = files.get(heading.group(1)) if heading else None
        elif table and (cell := re.match(r"\| `(\w+)` \| (required|read if present) \|", line)):
            published[(table, cell.group(1))] = cell.group(2) == "required"
    # Staging supplies the experiment id itself, so no data owner is asked for it.
    expected = {key: required and key[1] != "experiment_id" for key, required in published.items()}
    assert {(r.table, r.column): r.required for r in ROLES} == expected
