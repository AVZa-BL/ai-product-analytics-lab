"""Build a tracking plan from the tracking you already have in a spreadsheet or CSV.

One row is one property of one event; a row with no property describes the event itself. Which
column means what is decided in `sheets/layout.py` (header spellings, or `--map`), and the words in
the cells are cleaned in `sheets/values.py`. This module turns the cleaned rows into a plan and
refuses, with the row number, whatever it cannot read without guessing.

The columns, by meaning (the importer's own names; see `docs/import-csv.md` for the spellings):

    event            required; the event name
    property         the property name; empty on a row that describes the event only
    type             string, integer, number, boolean, timestamp or enum (default string)
    required, pii    yes/no, true/false, 1/0, a tick (property rows)
    allowed_values   values separated by | ; , or line breaks (property rows, enum)
    description      of the property on a property row, of the event on an event row
    event_description  of the event, on any row
    trigger, owner, status   describe the event; the same on every row of an event if repeated

Problems in a row's own cells name the row (the number the spreadsheet shows). Problems found only
when the whole plan is validated, such as a bad --id, are reported by field path instead.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, get_args

from tracewright.plan import PLAN_VERSION, VERSION_KEY, PropertyType, TrackingPlan
from tracewright.reader import escape_text, has_unsafe_text
from tracewright.sheets import values
from tracewright.sheets.layout import CANONICAL, Layout, resolve_layout
from tracewright.sheets.table import Table, TableError, column_letter, read_csv_text

MAX_BYTES = 5_000_000
_EVENT_NAME = re.compile(r"[A-Za-z0-9_.]{1,64}")


class CsvImportError(TableError):
    """The table cannot be turned into a plan. The message names the row."""


@dataclass(frozen=True, kw_only=True)
class ImportResult:
    plan: TrackingPlan
    mapping: tuple[str, ...]  # one line per table: which column was read as what
    notes: tuple[str, ...]  # things the person should know, not errors
    preview: tuple[str, ...]  # one line per event: how its cells were read


def read_csv_file(path: str | Path, header_row: int = 1) -> Table:
    """A CSV file as a table. Refuses a file that is too large before reading it."""
    file = Path(path)
    try:
        size = file.stat().st_size
        if size > MAX_BYTES:  # refuse before reading, so a huge file costs no memory
            raise CsvImportError(f"{file}: is {size:,} bytes; the limit is {MAX_BYTES:,}")
        raw = file.read_bytes()
    except OSError as error:
        raise CsvImportError(f"{file}: cannot be read: {error.strerror or error}") from error
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise CsvImportError(f"{file}: not valid UTF-8 (at byte offset {error.start})") from error
    return read_csv_text(text, str(file), header_row)


def import_plan_tables(
    tables: Sequence[Table],
    *,
    plan_id: str,
    title: str,
    identity_keys: list[str],
    owner: str | None = None,
    naming: str | None = None,
    overrides: Mapping[str, str] | None = None,
    ignore_other_columns: bool = False,
    ignore_columns: Sequence[str] = (),
    fill_down: bool = False,
    type_map: Mapping[str, str] | None = None,
    status_map: Mapping[str, str] | None = None,
    event_per_tab: bool = False,
) -> ImportResult:
    """Read one or more tables into a validated plan. Raises TableError or PlanError.

    With `event_per_tab` each table is one event: its name, description and status come from the
    text above the header, and every row below the header is a property.
    """
    if event_per_tab and fill_down:
        raise CsvImportError(
            "--event-per-tab cannot be combined with --fill-down: --fill-down fills the event "
            "column, which this mode does not use"
        )
    events: dict[str, dict[str, Any]] = {}
    first_row: dict[str, dict[str, int]] = {}
    mapping: list[str] = []
    notes: list[str] = []
    layouts: list[dict[str, int]] = []
    readers: list[_Reader] = []
    tab_of: dict[str, str] = {}  # event name -> the tab it came from, with event_per_tab
    for table in tables:
        layout = resolve_layout(
            table,
            overrides,
            ignore_other_columns=ignore_other_columns,
            ignore_columns=ignore_columns,
            event_per_tab=event_per_tab,
        )
        layouts.append(layout.columns)
        mapping.append(f"{table.label} (header on row {table.header_row}):")
        reader = _Reader(
            table,
            layout,
            len(tables) > 1 or event_per_tab,
            fill_down,
            dict(type_map or {}),
            dict(status_map or {}),
            event_per_tab,
        )
        if event_per_tab:
            mapping.extend(f"  {line}" for line in reader.read_banner())
            if reader.name in tab_of:
                raise CsvImportError(
                    f"{tab_of[reader.name]!r} and {table.label!r} are both the event "
                    f"{reader.name!r}; a plan has one tab per event, so leave one of them out of "
                    "the run (Google Sheets: its own #gid address, or --tab NAME)"
                )
            tab_of[reader.name] = table.label
        mapping.extend(f"  {line}" for line in layout.describe(table, event_per_tab))
        readers.append(reader)
        if not event_per_tab:
            reader.read(events, first_row)
            notes.extend(reader.notes)
    if event_per_tab:  # every banner is known, and no name is repeated, before any row is read
        for reader in readers:
            reader.read_tab(events, first_row)
        notes.extend(_tab_notes(readers))

    if not events:
        labels = ", ".join(t.label for t in tables)
        raise CsvImportError(f"{labels}: no events found below the header row")
    data: dict[str, Any] = {
        VERSION_KEY: PLAN_VERSION,
        "id": plan_id,
        "title": title,
        "identity_keys": identity_keys,
        "events": list(events.values()),
    }
    if owner:
        data["owner"] = owner
    if naming:
        data["naming"] = naming
    notes.extend(_notes(events, any("status" in lay for lay in layouts), event_per_tab))
    plan = TrackingPlan.from_dict(data)
    return ImportResult(
        plan=plan, mapping=tuple(mapping), notes=tuple(notes), preview=tuple(_preview(plan))
    )


def _listed(shown: list[str]) -> str:
    text = ", ".join(shown[:5])
    return text + (f" and {len(shown) - 5} more" if len(shown) > 5 else "")


def _names(names: list[str]) -> str:
    return _listed([repr(n) for n in names])


def _notes(
    events: dict[str, dict[str, Any]], has_status_column: bool, event_per_tab: bool
) -> list[str]:
    """What the person should check, found without guessing: neither is an error."""
    notes = []
    if has_status_column:
        unset = [n for n, e in events.items() if "status" not in e]
        if unset:
            merged = (
                ""
                if event_per_tab
                else " (A status cell merged over several events reaches only the first; "
                "--fill-down fills the event name only.)"
            )
            notes.append(
                f"status: no status cell for {len(unset)} event(s): {_names(unset)}. They are "
                f"read as active, the plan default.{merged}"
            )
    event_info = ("description", "trigger", "owner", "status")
    bare = [
        n for n, e in events.items() if not e["properties"] and not any(k in e for k in event_info)
    ]
    if bare:
        notes.append(
            f"{len(bare)} event(s) have no properties and nothing else: {_names(bare)}. If one "
            "is a section title, a legend or a note rather than an event, remove its row"
        )
    return notes


def _tab_notes(readers: list[_Reader]) -> list[str]:
    """One note per run for what a tab-per-event read left aside: neither is an error."""
    notes = []
    other = [(r.table.label, r.other_status) for r in readers if r.other_status]
    if other:
        notes.append(
            f"{sum(n for _, n in other)} parameter row(s) in {len(other)} tab(s) carry a status "
            "other than the event's (an unrecognised word counts); the plan keeps one status per "
            "event, so they were imported as plain properties: "
            + _listed([f"{label!r} ({n})" for label, n in other])
        )
    below = [(r.table.label, r.below) for r in readers if r.below]
    if below:
        notes.append(
            f"{len(below)} tab(s) have text below the blank row that ends the parameter list; it "
            "was not read: " + _listed([f"{label!r} (row {n})" for label, n in below])
        )
    return notes


def _preview(plan: TrackingPlan) -> list[str]:
    """How each event was read: name, status, and each property with its type."""
    lines = []
    for event in plan.events:
        shown = []
        for prop in event.properties[:30]:
            mark = ("*" if prop.required else "") + ("!" if prop.pii else "")
            kind = prop.type
            if prop.allowed_values:
                kind += "[" + "|".join(prop.allowed_values) + "]"
            shown.append(f"{prop.name}:{kind}{mark}")
        more = len(event.properties) - 30
        tail = f", ... and {more} more" if more > 0 else ""
        listed = ", ".join(shown) or "no properties"
        lines.append(escape_text(f"  {event.name} ({event.status}): {listed}{tail}"))
    return lines


def import_plan_csv(
    path: str | Path,
    *,
    plan_id: str,
    title: str,
    identity_keys: list[str],
    owner: str | None = None,
    **options: Any,
) -> TrackingPlan:
    """Read a CSV file into a validated plan. Raises TableError or PlanError."""
    result = import_plan_tables(
        [read_csv_file(path)],
        plan_id=plan_id,
        title=title,
        identity_keys=identity_keys,
        owner=owner,
        **options,
    )
    return result.plan


def _banner_refusal(table: Table, cell: str | None, text: str) -> CsvImportError:
    found = (
        f"cell {cell} is {text[:80]!r}"
        if cell
        else f"there is no text above the header (row {table.header_row})"
    )
    return CsvImportError(
        f"{table.label}: {found}. The first text above the header names the event and must read "
        "'code - title', with a plain hyphen and a code of 1 to 64 letters, digits, _ or . "
        "If the header is on another row, pass --header-row N"
    )


class _Reader:
    """Reads the rows of one table into the shared dict of events."""

    def __init__(
        self,
        table: Table,
        layout: Layout,
        several: bool,
        fill_down: bool,
        type_map: dict[str, str],
        status_map: dict[str, str],
        per_tab: bool = False,
    ) -> None:
        self.table = table
        self.layout = layout
        self.several = several
        self.fill_down = fill_down
        self.type_map = type_map
        self.status_map = status_map
        self.per_tab = per_tab
        self.notes: list[str] = []
        # With per_tab, set by read_banner and read_tab: the event this table is.
        self.name = ""
        self.description = ""
        self.state = ""  # the plan status of the banner row's status cell; "" when it has none
        self.other_status = 0  # parameter rows whose status cell says something else
        self.below = 0  # the first row with text below the blank row that ends the list

    def where(self, number: int) -> str:
        return f"{self.table.label}, row {number}" if self.several else f"row {number}"

    def cell(self, cells: tuple[str, ...], name: str) -> str:
        index = self.layout.columns.get(name)
        return cells[index] if index is not None and index < len(cells) else ""

    def check_width(self, number: int, cells: tuple[str, ...]) -> None:
        width = len(self.table.header)
        if len(cells) > width:
            raise CsvImportError(
                f"{self.where(number)}: has {len(cells)} cells but the header has {width}; "
                "put a value that contains a comma in double quotes"
            )

    def check_text(self, number: int, index: int, text: str) -> str:
        """The cell's text, refused with its tab, row and column if it holds a control character."""
        if has_unsafe_text(text):
            raise CsvImportError(
                f"{self.table.label}, row {number}, column {column_letter(index)}: holds a "
                f"control or direction-override character: {text[:80]!r}"
            )
        return text

    def status_state(self, where: str, raw_status: str) -> str:
        try:
            return values.status(raw_status, self.status_map)
        except ValueError as error:
            words = sorted(values.STATUS_WORDS)
            raise CsvImportError(
                f"{where}: {error}; known words: {words}. Add one with "
                "--status-map 'Word=active|planned|deprecated'"
            ) from error

    def read_banner(self) -> list[str]:
        """Take the event from the first text above the header. Returns the lines for the dry run.

        The banner reads `code - title` in the property column; its status column holds the
        event's status; the text rows between the banner and the header describe the event.
        """
        table = self.table
        column = self.layout.columns["property"]
        banner = next(((n, cells) for n, cells in table.above if any(cells)), None)
        if banner is None:
            raise _banner_refusal(table, None, "")
        number, cells = banner
        text = self.check_text(number, column, self.cell(cells, "property"))
        code, _, title = text.partition("-")
        self.name, title = code.strip(), title.strip()
        if not _EVENT_NAME.fullmatch(self.name):
            raise _banner_refusal(table, f"{column_letter(column)}{number}", text)
        raw_status = self.cell(cells, "status")
        if raw_status:
            self.state = self.status_state(self.where(number), raw_status)
        parts = [f"{title}:"] if title and title != self.name else []
        for row, row_cells in table.above:
            if row > number:
                texts = [self.check_text(row, i, c) for i, c in enumerate(row_cells) if c]
                if texts:
                    parts.append(": ".join(texts))
        self.description = " ".join(parts)
        return [
            f"event <- first text above the header (row {number}, column "
            f"{column_letter(column)}): {self.name!r} from {text[:80]!r}",
            "description <- the title and the text rows between the banner and the header "
            f"({len(self.description)} chars): {self.description[:80]!r}",
        ]

    def read_tab(
        self, events: dict[str, dict[str, Any]], first_row: dict[str, dict[str, int]]
    ) -> None:
        """Read the table as one event: the rows from the first parameter to the first blank row."""
        event = events.setdefault(self.name, {"name": self.name, "properties": []})
        if self.description:
            event["description"] = self.description
        if self.state:
            event["status"] = self.state
        started = ended = False
        for number, cells in self.table.rows:
            if ended and any(cells):
                self.below = number
                break
            self.check_width(number, cells)
            if not any(cells):
                ended = started
                continue
            started = True
            if not self.cell(cells, "property"):
                raise CsvImportError(
                    f"{self.where(number)}: the property cell is empty but other cells are filled "
                    "in; every row up to the first blank row is a property. Name the property, "
                    "or clear the row"
                )
            raw_status = self.cell(cells, "status")
            if raw_status:
                try:
                    differs = values.status(raw_status, self.status_map) != (self.state or "active")
                except ValueError:
                    differs = True
                self.other_status += differs
            self.read_row(number, self.name, cells, events, first_row)

    def read(self, events: dict[str, dict[str, Any]], first_row: dict[str, dict[str, int]]) -> None:
        previous = ""
        for number, cells in self.table.rows:
            self.check_width(number, cells)
            if not any(cells):
                continue
            name = self.cell(cells, "event")
            if not name and self.fill_down and previous:
                name = previous
            if not name:
                raise CsvImportError(
                    f"{self.where(number)}: the event column is empty (if the event name is "
                    "written once for several rows, add --fill-down)"
                )
            previous = name
            self.read_row(number, name, cells, events, first_row)

    def read_row(
        self,
        number: int,
        name: str,
        cells: tuple[str, ...],
        events: dict[str, dict[str, Any]],
        first_row: dict[str, dict[str, int]],
    ) -> None:
        where = self.where(number)
        event = events.setdefault(name, {"name": name, "properties": []})
        for column in ("trigger", "owner"):
            self.event_field(event, column, self.cell(cells, column), name, where)
        raw_status = self.cell(cells, "status")
        if raw_status and not self.per_tab:  # a tab's status is the banner's, not a row's
            self.event_field(event, "status", self.status_state(where, raw_status), name, where)
        self.event_field(
            event, "description", self.cell(cells, "event_description"), name, where
        )

        prop = self.cell(cells, "property")
        description = self.cell(cells, "description")
        if not prop:
            property_cells = ("type", "required", "pii", "allowed_values")
            stray = [c for c in property_cells if self.cell(cells, c)]
            if stray:
                raise CsvImportError(
                    f"{where}: the property cell is empty, so this row describes the event, "
                    f"but {stray} is filled in; name the property, or clear those cells"
                )
            self.event_field(event, "description", description, name, where)
            return

        problem = values.property_name_problem(prop)
        if problem:
            raise CsvImportError(f"{where}: {problem}")
        kind = self.property_type(where, self.cell(cells, "type"))
        seen = first_row.setdefault(name, {})
        if prop in seen:
            raise CsvImportError(
                f"{where}: property {prop!r} of event {name!r} is already declared on "
                f"row {seen[prop]}"
            )
        seen[prop] = number
        entry: dict[str, Any] = {"name": prop, "type": kind}
        for column in ("required", "pii"):
            try:
                flag = values.flag(self.cell(cells, column))
            except ValueError as error:
                raise CsvImportError(
                    f"{where}: {column} is {self.cell(cells, column)!r}, which is not a yes or a "
                    "no that is recognised (the words are listed in docs/column-names.md; "
                    "change the cell, a checkbox gives TRUE or FALSE)"
                ) from error
            if flag is not None:
                entry[column] = flag
        if description and self.layout.columns.get("event_description") is not None:
            entry["description"] = description
        elif description:
            entry["description"] = description
        try:
            allowed = values.split_values(self.cell(cells, "allowed_values"))
        except ValueError as error:
            raise CsvImportError(
                f"{where}: allowed values of property {prop!r}: {error}"
            ) from error
        if allowed and kind != "enum":
            raise CsvImportError(
                f"{where}: property {prop!r} has allowed values but its type is {kind!r}; "
                "write the type as enum in the sheet, or clear the allowed-values cell"
            )
        if allowed:
            entry["allowed_values"] = allowed
        events[name]["properties"].append(entry)

    def property_type(self, where: str, text: str) -> str:
        if not text:
            return "string"
        try:
            return values.property_type(text, self.type_map)
        except ValueError as error:
            accepted = list(get_args(PropertyType))
            raise CsvImportError(
                f"{where}: {error}; a plan's types are {accepted}. Add a word with "
                "--type-map 'Word=string'"
            ) from error

    @staticmethod
    def event_field(
        event: dict[str, Any], column: str, value: str, name: str, where: str
    ) -> None:
        if not value:
            return
        if column in event and event[column] != value:
            raise CsvImportError(
                f"{where}: {column} of event {name!r} is {value!r}, but an earlier row says "
                f"{event[column]!r}"
            )
        event[column] = value


__all__ = [
    "CANONICAL",
    "CsvImportError",
    "ImportResult",
    "import_plan_csv",
    "import_plan_tables",
    "read_csv_file",
]
