"""A recorded data mapping becomes an export in the shape of Referee's data contract, or a list
of questions.

Referee reads three CSV files (its data contract, referee/docs/data-contract.md). A hand-off
rarely has them: it is often one wide file with a row for each player, under other column names.
The model records which column plays which role of which table (`DataClaim`); `resolve` checks the
claims against the headers of the files and turns every role of the contract that nothing fills
into a question for the data owner, and `stage` writes the three files from the mapped columns.

Nothing is invented: no constant arm_config_version, no placeholder instant, no empty
first_purchase_at_utc column, no exposure row for a player without an exposure time, no time zone.
Cells are written as the reader kept them, so a naive timestamp reaches Referee as it is and
Referee refuses it in its own words (its line numbers are those of the staged files). The only
injected column is experiment_id, and the report prints it as an assumption.
"""

from __future__ import annotations

import csv
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from analyst_iv.problems import Problem, Question
from analyst_iv.readers.csv import Table

TableName = Literal["assignments", "exposures", "outcomes"]
TABLES: tuple[TableName, ...] = ("assignments", "exposures", "outcomes")
FILE_NAMES: dict[str, str] = {
    "assignments": "experiment_assignments.csv",
    "exposures": "experiment_exposures.csv",
    "outcomes": "experiment_outcomes.csv",
}
_EXPERIMENT_ID = "experiment_id"
_EXPERIMENT_ID_CLAIM = "data.experiment_id"  # the path of the claim a document makes (fields.py)
_DERIVED = {"purchased_7d": "purchases_7d"}  # a metric that Referee derives from another column
_IDS_SHOWN = 10  # experiment ids named in a question; a longer list is cut


@dataclass(frozen=True, kw_only=True)
class Role:
    """One column of Referee's data contract, and what to ask the data owner when it is missing."""

    table: TableName
    column: str  # the contract column, e.g. "assigned_at_utc"
    required: bool
    ask: str


# Referee's published contract (referee/docs/data-contract.md; a test compares the two), in the
# order the staged files write their columns. experiment_id is required by Referee but never
# asked for: staging writes it. The optional columns are read when they are there, and a mapping
# that leaves out one that exists silences a rule (RES-013 reads the version at the first
# exposure from the exposures file), so the mapping is told to map every column the data has.
_COLUMNS: dict[TableName, tuple[tuple[str, bool, str], ...]] = {
    "assignments": (
        ("experiment_id", False, "Ask the data owner which experiment each assignment belongs to"),
        (
            "player_id",
            True,
            "Ask the data owner for the id of each randomised player (one row for each player)",
        ),
        (
            "arm",
            True,
            "Ask the data owner for the arm each player was assigned to, spelled as the arms of"
            " the experiment are",
        ),
        (
            "assigned_at_utc",
            True,
            "Ask the data owner for the time each player was assigned to an arm, in UTC (ISO 8601"
            " with Z)",
        ),
        (
            "arm_config_version",
            True,
            "Ask the data owner for the configuration version of each player's arm at assignment"
            " (a whole number, 0 or more)",
        ),
        (
            "first_seen_at_utc",
            False,
            "Ask the data owner for the time the product first saw each player, in UTC (ISO 8601"
            " with Z); it may not be after the assignment",
        ),
    ),
    "exposures": (
        ("experiment_id", False, "Ask the data owner which experiment each exposure belongs to"),
        (
            "player_id",
            True,
            "Ask the data owner for the id of each exposed player (a player may have several rows)",
        ),
        (
            "exposed_at_utc",
            True,
            "Ask the data owner for the time each player was exposed to the experiment, in UTC"
            " (ISO 8601 with Z); a player who was never exposed has no time",
        ),
        (
            "arm_config_version",
            False,
            "Ask the data owner for the configuration version each player saw at each exposure"
            " (a whole number); without it Referee reads the version at assignment instead",
        ),
    ),
    "outcomes": (
        ("experiment_id", False, "Ask the data owner which experiment each result belongs to"),
        (
            "player_id",
            True,
            "Ask the data owner for the id of each player in the results (one row for each player)",
        ),
        (
            "first_purchase_at_utc",
            True,
            "Ask the data owner for the time of each player's first purchase, in UTC (ISO 8601"
            " with Z), empty for a player who did not buy; keep the column even if nobody bought",
        ),
        (
            "sessions_7d",
            False,
            "Ask the data owner for the number of sessions of each player in the 7 days after"
            " assignment",
        ),
        (
            "purchases_7d",
            False,
            "Ask the data owner for the number of purchases of each player in the 7 days after"
            " assignment",
        ),
        (
            "revenue_usd_7d",
            False,
            "Ask the data owner for the revenue in US dollars of each player in the 7 days after"
            " assignment",
        ),
        (
            "window_end_utc",
            False,
            "Ask the data owner for the time each player's outcome window closes, in UTC (ISO"
            " 8601 with Z); without it Referee takes 7 days from the assignment",
        ),
    ),
}
ROLES: tuple[Role, ...] = tuple(
    Role(table=table, column=column, required=required, ask=ask)
    for table, columns in _COLUMNS.items()
    for column, required, ask in columns
)


@dataclass(frozen=True, kw_only=True)
class DataClaim:
    """The model's claim that a column of an input file plays a role of the contract."""

    table: str  # one of TABLES
    role: str  # a contract column, or the name of a spec metric for table "outcomes"
    file: str  # an input file name
    column: str  # a column of that file's header


@dataclass(frozen=True, kw_only=True)
class TableSource:
    file: str
    columns: dict[str, str]  # contract column (or metric name) -> column of the source file


@dataclass(frozen=True, kw_only=True)
class DataMap:
    experiment_id: str
    assignments: TableSource
    exposures: TableSource
    outcomes: TableSource


@dataclass(frozen=True, kw_only=True)
class Resolution:
    data_map: DataMap | None  # None while any question or problem is open
    problems: tuple[Problem, ...]  # repairable: unknown column, unknown file, role claimed twice
    questions: tuple[Question, ...]  # every missing contract column, all at once, none cut


@dataclass(frozen=True, kw_only=True)
class StagedExport:
    directory: Path  # holds the three contract files
    experiment_id: str
    assumptions: tuple[str, ...]  # printed in the report: the id that was written, rows left out
    rows: dict[str, int]  # table -> data rows written


def resolve(
    claims: Sequence[DataClaim],
    tables: Mapping[str, Table],
    *,
    metrics: Sequence[str],
    spec_id: str,
    experiment_id: str | None,
    stated_id: str | None = None,
) -> Resolution:
    """Check the claims against the tables' headers and list every contract column still missing.

    `metrics` names the columns of the outcomes table that the spec reads (a metric's column,
    else its name); each is a role of its own and a question until some claim fills it, and
    Referee derives purchased_7d from purchases_7d, so a claim for either fills it. `experiment_id`
    is the id a document names, if one does; without it the id is the single value of the mapped
    experiment_id column, or the spec's id if no column is mapped. When the column holds several
    ids it is a question, unless `stated_id`, the id that a document states for the spec, is one
    of them: then it is the one to read, since the brief names it. A defect of a claim is a
    problem and is reported once: its role is not also missing.
    """
    roles = {t: [r.column for r in ROLES if r.table == t] for t in TABLES}
    roles["outcomes"].extend(metrics)
    problems: list[Problem] = []
    claimed: set[tuple[str, str]] = set()  # the roles some claim is about, sound or not
    mapped: dict[str, dict[str, tuple[str, str]]] = {t: {} for t in TABLES}  # role -> file, column
    for claim in claims:
        message: str | None = None
        if claim.table not in roles:
            message = f"{claim.table!r} is not a table of the contract (use {', '.join(TABLES)})"
        elif claim.role not in roles[claim.table]:
            message = (
                f"{claim.role!r} is not a role of the {claim.table} table"
                f" (its roles are {', '.join(roles[claim.table])})"
            )
        elif (claim.table, claim.role) in claimed:
            message = "the role is claimed more than once; map each role to one column"
        else:
            claimed.add((claim.table, claim.role))
            if claim.file not in tables:
                message = (
                    f"{claim.file!r} is not a per-player table among the inputs"
                    f" ({', '.join(tables) or 'there is none'})"
                )
            elif claim.column not in tables[claim.file].header:
                message = f"{claim.column!r} is not a column of {claim.file!r}"
            else:
                mapped[claim.table][claim.role] = (claim.file, claim.column)
        if message is not None:
            where = f"data.{claim.table}.{claim.role}"
            problems.append(Problem(code="DATA", where=where, message=message))
    for table in TABLES:
        files = sorted({file for file, _ in mapped[table].values()})
        if len(files) > 1:
            message = (
                f"the {table} table is mapped from more than one file ({', '.join(files)});"
                " map each table from one file"
            )
            problems.append(Problem(code="DATA", where=f"data.{table}", message=message))
    questions = _missing(claimed, metrics)
    chosen = _experiment(mapped, tables, spec_id, experiment_id, stated_id)
    if isinstance(chosen, Question):
        questions.append(chosen)
    elif not problems and not questions:
        data_map = DataMap(
            experiment_id=chosen,
            assignments=_source(mapped["assignments"]),
            exposures=_source(mapped["exposures"]),
            outcomes=_source(mapped["outcomes"]),
        )
        return Resolution(data_map=data_map, problems=(), questions=())
    return Resolution(data_map=None, problems=tuple(problems), questions=tuple(questions))


def _missing(claimed: set[tuple[str, str]], metrics: Sequence[str]) -> list[Question]:
    """A question for every required role and every metric that no claim is about."""
    questions = [
        Question(kind="data", path=f"data.{r.table}.{r.column}", text=r.ask)
        for r in ROLES
        if r.required and (r.table, r.column) not in claimed
    ]
    for metric in metrics:
        if ("outcomes", metric) in claimed or ("outcomes", _DERIVED.get(metric, "")) in claimed:
            continue
        text = f"Ask the data owner for the column that holds the metric {metric!r}"
        if metric in _DERIVED:
            text += f" (0 or 1 for each player) or for {_DERIVED[metric]!r}, which derives it"
        else:
            text += ": one number for each player"
        questions.append(Question(kind="data", path=f"data.outcomes.{metric}", text=text))
    return questions


def _experiment(
    mapped: Mapping[str, Mapping[str, tuple[str, str]]],
    tables: Mapping[str, Table],
    spec_id: str,
    named: str | None,
    stated: str | None,
) -> str | Question:
    """The experiment id to stage, or the question when the data and the documents cannot say. Of
    several ids in the data a document's name for the experiment (`named`) or, failing that, the
    id it states for the spec (`stated`) chooses one that is among them."""
    ids: set[str] = set()
    for table in TABLES:
        if _EXPERIMENT_ID in mapped[table]:
            file, column = mapped[table][_EXPERIMENT_ID]
            at = tables[file].header.index(column)
            ids.update(row[at] for row in tables[file].rows)
    held = sorted(ids)
    listed = ", ".join(repr(i) for i in held[:_IDS_SHOWN])
    if len(held) > _IDS_SHOWN:
        listed += f" and {len(held) - _IDS_SHOWN} more"
    if named is not None:
        if held and named not in held:
            text = (
                f"the document names experiment {named!r} but the data holds only ({listed});"
                " ask which experiment the data are from"
            )
            return Question(kind="ambiguous", path=_EXPERIMENT_ID_CLAIM, text=text)
        return named
    if len(held) > 1:
        if stated in held:
            return stated
        text = (
            f"the data holds several experiment ids ({listed}) and no document says which is"
            " under review: write a sentence of the brief that names it, such as 'The export"
            " holds the experiment' followed by the id of this test (one of those ids)"
        )
        return Question(kind="ambiguous", path=_EXPERIMENT_ID_CLAIM, text=text)
    return held[0] if held else spec_id


def _source(columns: Mapping[str, tuple[str, str]]) -> TableSource:
    """One table's source; the caller has checked that every claim of the table names one file."""
    (file,) = {file for file, _ in columns.values()}
    return TableSource(file=file, columns={role: column for role, (_, column) in columns.items()})


def stage(data_map: DataMap, tables: Mapping[str, Table], directory: str | Path) -> StagedExport:
    """Write the three contract files from the mapped columns only (plus experiment_id).

    Assignments and outcomes keep every row of their source, a player who was never exposed
    included. Exposures keep the rows that have an exposure time: a wide file gives one row for
    each player that has a time, a separate exposures table keeps all its rows, a player's several
    exposures too. A table whose experiment_id column is mapped keeps only the rows of the
    experiment staged; a table without one is written whole under the id. The files go into
    `directory`, made if it is missing; nothing else in it is touched.
    """
    folder = Path(directory)
    folder.mkdir(parents=True, exist_ok=True)
    experiment = data_map.experiment_id
    sources = {
        "assignments": data_map.assignments,
        "exposures": data_map.exposures,
        "outcomes": data_map.outcomes,
    }
    rows: dict[str, int] = {}
    assumptions: list[str] = []
    others = 0
    bare = [table for table, source in sources.items() if _EXPERIMENT_ID not in source.columns]
    if bare:
        assumptions.append(
            f"experiment_id {experiment!r} is written on every row of {', '.join(bare)};"
            " no column of the data holds it"
        )
    for table, source in sources.items():
        data = tables[source.file]
        at = {role: data.header.index(column) for role, column in source.columns.items()}
        contract = [r.column for r in ROLES if r.table == table]
        order = [*(c for c in contract if c in at), *(c for c in at if c not in contract)]
        written = [c for c in order if c != _EXPERIMENT_ID]
        lines: list[list[str]] = []
        other = unseen = 0
        for row in data.rows:
            if _EXPERIMENT_ID in at and row[at[_EXPERIMENT_ID]] != experiment:
                other += 1
            elif table == "exposures" and not row[at["exposed_at_utc"]]:
                unseen += 1
            else:
                lines.append([experiment, *(row[at[column]] for column in written)])
        with (folder / FILE_NAMES[table]).open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow([_EXPERIMENT_ID, *written])
            writer.writerows(lines)
        rows[table] = len(lines)
        others += other
        if other:
            column = source.columns[_EXPERIMENT_ID]
            assumptions.append(
                f"{table}: {other} row(s) of other experiments left out"
                f" (column {column!r} of {source.file!r} is not {experiment!r})"
            )
        if unseen:
            assumptions.append(
                f"exposures: {unseen} row(s) of {source.file!r} have no exposure time and are not"
                " written; a player left with no exposure row counts as assigned and never"
                " exposed"
            )
    if others:  # a document chose the experiment: with several in the data nothing else could
        assumptions.insert(
            0,
            f"the export holds several experiments; the rows of {experiment!r}, the id registered"
            " for this test (see Mapping), were read",
        )
    return StagedExport(
        directory=folder, experiment_id=experiment, assumptions=tuple(assumptions), rows=rows
    )
