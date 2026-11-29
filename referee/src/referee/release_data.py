"""Read a release export: four files, read in full (design section 30, section 4.1).

`kpi_daily.csv` (one row per date, segment combination and KPI, numerator and denominator),
`release_calendar.csv`, `kpi_catalogue.yaml` and `manifest.json`. The reader follows the
experiment reader's contract (`referee.data`): every row is read, nothing is sampled, a file
that cannot be read as what it claims is refused with a `ReleaseDataError` listing every problem
with its file and, where it has one, its line, and the same inputs give the same result.

Two kinds of fault are told apart. A file the reader cannot interpret is refused: a missing
file or column, a cell that is not a date or an instant, a KPI the catalogue does not hold, a
row given twice. A value that the catalogue does not allow for its KPI (not finite, negative
where the KPI is not `signed`, a denominator on a count or none on a rate) leaves the file
readable and is kept as a defect of that KPI, because whether it matters depends on which KPIs
a spec selects (REL-003); the review's rules read `defects`, `rows` and the helpers below.

A rate row's denominator is finite and not negative. Zero means nobody was eligible in that
segment on that day (the lab's exporter writes the complete grid), so the denominator of the
pooled day, not of a row, is what must be positive for the day to have a value.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import re
from collections import defaultdict
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

from referee.loader import LoadError, load_yaml
from referee.schema import COLUMN_PATTERN, ID_PATTERN, Node, show

DAILY_FILE = "kpi_daily.csv"
CALENDAR_FILE = "release_calendar.csv"
CATALOGUE_FILE = "kpi_catalogue.yaml"
MANIFEST_FILE = "manifest.json"
FILES = (CATALOGUE_FILE, DAILY_FILE, CALENDAR_FILE)

KPI_KINDS = ("count", "rate")
DIRECTIONS = ("increase", "decrease", "none")
RELEASE_KINDS = ("feature", "config", "live_event", "other")
_FIXED_DAILY_COLUMNS = ("metric_date", "kpi_id", "numerator", "denominator")
_CALENDAR_COLUMNS = (
    "release_id",
    "title",
    "released_at_utc",
    "kind",
    "ends_at_utc",
    "holdout",
    "scope",
)
_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
_MAX_PROBLEMS_KEPT = 10_000


class ReleaseDataError(ValueError):
    """The export cannot be read as a release export. `problems` lists what is wrong."""

    def __init__(self, problems: list[str], total: int) -> None:
        self.problems = tuple(problems)
        self.total = total
        noun = "problem" if total == 1 else "problems"
        super().__init__(f"the release export has {total} {noun}; first: {problems[0]}")


@dataclass(frozen=True, slots=True)
class Kpi:
    id: str
    title: str
    kind: str  # "count": an additive total, numerator only; "rate": numerator over denominator
    direction_of_good: str  # "increase", "decrease" or "none"
    maturity_days: int  # a day is readable once this many days have passed (design 5.6)
    signed: bool  # a negative value is allowed
    default: bool  # read when a spec says `defaults: true`
    governed_reference: str  # a path or URL to the metric's contract; never read


@dataclass(frozen=True, slots=True)
class Release:
    release_id: str
    title: str
    released_at: datetime
    kind: str
    ends_at: datetime | None
    holdout: bool
    scope: str


@dataclass(frozen=True, slots=True)
class DailyRow:
    date: date
    segments: tuple[str, ...]  # in the order of `ReleaseExport.data_segments`
    kpi_id: str
    numerator: float | None  # None: the cell was not a number
    denominator: float | None  # None: the cell was empty or not a number


@dataclass(frozen=True, kw_only=True)
class ReleaseExport:
    segments: tuple[str, ...]  # the catalogue's
    kpis: tuple[Kpi, ...]
    calendar: tuple[Release, ...]
    data_segments: tuple[str, ...]  # the segment columns of kpi_daily.csv
    rows: tuple[DailyRow, ...]  # in the order of the file
    defects: Mapping[str, tuple[str, ...]]  # kpi_id -> what its values break, with file and line
    exported_at: datetime | None
    hashes: Mapping[str, str]  # file name -> SHA-256 of its bytes, for the three files

    def kpi(self, kpi_id: str) -> Kpi | None:
        return next((kpi for kpi in self.kpis if kpi.id == kpi_id), None)

    def release(self, release_id: str) -> Release | None:
        return next((r for r in self.calendar if r.release_id == release_id), None)


class _Problems:
    def __init__(self) -> None:
        self.kept: list[str] = []
        self.total = 0

    def add(self, text: str) -> None:
        self.total += 1
        if len(self.kept) < _MAX_PROBLEMS_KEPT:
            self.kept.append(text)


def _parse_utc(value: str) -> tuple[datetime | None, str | None]:
    try:
        moment = datetime.fromisoformat(value)
    except ValueError:
        return None, f"must be an ISO 8601 timestamp, got {value!r}"
    if moment.utcoffset() is None:
        return None, f"must carry a UTC offset (Z, +00 or +00:00), got {value!r}"
    if moment.utcoffset() != timedelta(0):
        return None, f"must be in UTC (offset 0), got {value!r}"
    return moment.astimezone(UTC), None


def file_hashes(directory: str | Path) -> dict[str, str]:
    """The SHA-256 of the bytes of each of the three files, by file name."""
    hashes: dict[str, str] = {}
    for name in FILES:
        digest = hashlib.sha256()
        with (Path(directory) / name).open("rb") as handle:
            for chunk in iter(lambda: handle.read(1 << 20), b""):
                digest.update(chunk)
        hashes[name] = digest.hexdigest()
    return hashes


def _csv_rows(
    folder: Path, name: str, problems: _Problems
) -> tuple[list[str], list[tuple[int, dict[str, str]]]]:
    """The header and the (line, row) pairs of a file; a row the reader cannot use is a problem."""
    try:
        handle = (folder / name).open(encoding="utf-8-sig", newline="")
    except FileNotFoundError:
        problems.add(f"{name}: the file is missing from {folder}")
        return [], []
    except OSError as error:
        problems.add(f"{name}: cannot be opened ({error.strerror or error})")
        return [], []
    rows: list[tuple[int, dict[str, str]]] = []
    seen = [0, ""]  # lines read, the last of them

    def lines() -> Iterator[str]:
        for text in handle:
            seen[0] += 1
            seen[1] = text
            yield text

    with handle:
        try:
            reader = csv.DictReader(lines(), restkey="\0extra", restval=None, strict=True)
            header = reader.fieldnames
            if not header:
                problems.add(f"{name}: the file is empty; it needs a header row")
                return [], []
            repeated = sorted({column for column in header if header.count(column) > 1})
            if repeated:
                problems.add(f"{name}: repeated column names {repeated}")
                return list(header), []
            for row in reader:
                line = reader.line_num
                if "\0extra" in row:
                    problems.add(f"{name}:{line}: the row has more fields than the header")
                elif None in row.values():
                    cut = not seen[1].endswith(("\n", "\r"))
                    problems.add(
                        f"{name}:{line}: "
                        + (
                            "the file ends in the middle of a row (fewer fields than the header)"
                            if cut
                            else "the row has fewer fields than the header"
                        )
                    )
                else:
                    rows.append((line, row))  # type: ignore[arg-type]
        except UnicodeDecodeError as error:
            problems.add(f"{name}: not readable as UTF-8 ({error})")
            return [], []
        except csv.Error as error:
            where = f"{name}:{seen[0]}" if seen[0] else name
            problems.add(f"{where}: not readable as CSV ({error}); reading of this file stops here")
    return list(header), rows


def _catalogue(folder: Path, problems: _Problems) -> tuple[tuple[str, ...], tuple[Kpi, ...]]:
    path = folder / CATALOGUE_FILE
    if not path.is_file():
        problems.add(f"{CATALOGUE_FILE}: the file is missing from {folder}")
        return (), ()
    try:
        data = load_yaml(path)
    except LoadError as error:
        problems.add(str(error))
        return (), ()
    if not isinstance(data, Mapping):
        problems.add(f"{CATALOGUE_FILE}: must be a mapping, got {show(data)}")
        return (), ()
    violations: list[str] = []
    root = Node(data, "", violations)
    segments = root.texts("segments", pattern=COLUMN_PATTERN)
    if not segments and not root.failed("segments"):
        root.fail("segments", "must name at least one segment")
    kpis: list[Kpi] = []
    for node in root.sequence("kpis"):
        kpis.append(
            Kpi(
                id=node.text("id", pattern=ID_PATTERN),
                title=node.text("title"),
                kind=node.choice("kind", KPI_KINDS),
                direction_of_good=node.choice("direction_of_good", DIRECTIONS),
                maturity_days=node.integer("maturity_days", ge=0),
                signed=node.boolean("signed", default=False),
                default=node.boolean("default", default=False),
                governed_reference=node.text("governed_reference"),
            )
        )
        node.reject_unknown()
    root.reject_unknown()
    for kpi_id, count in sorted(_count(k.id for k in kpis if k.id).items()):
        if count > 1:
            violations.append(f"kpis: id {kpi_id!r} is used {count} times")
    if not kpis and not any(v.startswith("kpis") for v in violations):
        violations.append("kpis: must list at least one KPI")
    for violation in violations:
        problems.add(f"{CATALOGUE_FILE}: {violation}")
    return segments, tuple(kpis)


def _count(items: Iterator[str]) -> dict[str, int]:
    counts: dict[str, int] = defaultdict(int)
    for item in items:
        counts[item] += 1
    return counts


def _calendar(folder: Path, problems: _Problems) -> tuple[Release, ...]:
    header, rows = _csv_rows(folder, CALENDAR_FILE, problems)
    missing = [c for c in _CALENDAR_COLUMNS if header and c not in header]
    if missing:
        problems.add(f"{CALENDAR_FILE}: missing required columns {missing}")
        return ()
    releases: list[Release] = []
    first_line: dict[str, int] = {}
    for line, row in rows:
        where = f"{CALENDAR_FILE}:{line}: column"
        bad = False
        for column in ("release_id", "title", "scope"):
            if not row[column].strip():
                problems.add(f"{where} '{column}': must not be empty")
                bad = True
        kind = row["kind"]
        if kind not in RELEASE_KINDS:
            problems.add(f"{where} 'kind': must be one of {', '.join(RELEASE_KINDS)}; got {kind!r}")
            bad = True
        released, problem = _parse_utc(row["released_at_utc"])
        if problem:
            problems.add(f"{where} 'released_at_utc': {problem}")
            bad = True
        ends = None
        if row["ends_at_utc"]:
            ends, problem = _parse_utc(row["ends_at_utc"])
            if problem:
                problems.add(f"{where} 'ends_at_utc': {problem}")
                bad = True
            elif released is not None and ends <= released:
                problems.add(f"{where} 'ends_at_utc': must be after released_at_utc")
                bad = True
        if row["holdout"] not in ("true", "false"):
            problems.add(f"{where} 'holdout': must be true or false, got {row['holdout']!r}")
            bad = True
        release_id = row["release_id"]
        if release_id in first_line:
            problems.add(
                f"{where} 'release_id': {release_id!r} is also on line {first_line[release_id]}"
            )
            bad = True
        first_line.setdefault(release_id, line)
        if not bad and released is not None:
            releases.append(
                Release(
                    release_id,
                    row["title"],
                    released,
                    kind,
                    ends,
                    row["holdout"] == "true",
                    row["scope"],
                )
            )
    return tuple(sorted(releases, key=lambda r: (r.released_at, r.release_id)))


def _number(text: str) -> float | None:
    try:
        return float(text)
    except ValueError:
        return None


def _daily(
    folder: Path, kpis: Mapping[str, Kpi], problems: _Problems
) -> tuple[tuple[str, ...], tuple[DailyRow, ...], dict[str, list[str]]]:
    header, rows = _csv_rows(folder, DAILY_FILE, problems)
    missing = [c for c in _FIXED_DAILY_COLUMNS if header and c not in header]
    if missing:
        problems.add(f"{DAILY_FILE}: missing required columns {missing}")
        return (), (), {}
    segments = tuple(c for c in header if c not in _FIXED_DAILY_COLUMNS)
    out: list[DailyRow] = []
    defects: dict[str, list[str]] = defaultdict(list)
    first_line: dict[tuple[Any, ...], int] = {}
    for line, row in rows:
        where = f"{DAILY_FILE}:{line}: column"
        moment = None
        if _DATE.fullmatch(row["metric_date"]):
            try:
                moment = date.fromisoformat(row["metric_date"])
            except ValueError:
                moment = None
        if moment is None:
            problems.add(
                f"{where} 'metric_date': must be a date such as 2026-04-01, "
                f"got {row['metric_date']!r}"
            )
        kpi = kpis.get(row["kpi_id"])
        if kpi is None:
            problems.add(f"{where} 'kpi_id': {row['kpi_id']!r} is not in {CATALOGUE_FILE}")
        cells = tuple(row[s] for s in segments)
        empty = [s for s, cell in zip(segments, cells, strict=True) if not cell]
        for s in empty:
            problems.add(f"{where} '{s}': must not be empty")
        if moment is None or kpi is None or empty:
            continue
        key = (moment, cells, kpi.id)
        if key in first_line:
            problems.add(f"{DAILY_FILE}:{line}: the row repeats line {first_line[key]}")
            continue
        first_line[key] = line
        numerator, denominator = _number(row["numerator"]), _number(row["denominator"])
        out.append(DailyRow(moment, cells, kpi.id, numerator, denominator))
        for problem in _defects(kpi, row, numerator, denominator):
            defects[kpi.id].append(f"{DAILY_FILE}:{line}: {problem}")
    return segments, tuple(out), defects


def _defects(kpi: Kpi, row: dict[str, str], numerator: float | None, denominator: float | None):
    if numerator is None or not math.isfinite(numerator):
        yield f"column 'numerator': must be a finite number, got {row['numerator']!r}"
    elif numerator < 0 and not kpi.signed:
        yield f"column 'numerator': {kpi.id} is not signed, so it cannot be negative"
    if kpi.kind == "count":
        if row["denominator"]:
            yield f"column 'denominator': {kpi.id} is a count and has no denominator"
    elif denominator is None or not math.isfinite(denominator):
        yield (
            f"column 'denominator': {kpi.id} is a rate and needs a finite denominator, "
            f"got {row['denominator']!r}"
        )
    elif denominator < 0:
        yield "column 'denominator': must not be negative"


def _manifest(
    folder: Path, hashes: Mapping[str, str], counts: Mapping[str, int], problems: _Problems
) -> datetime | None:
    path = folder / MANIFEST_FILE
    try:
        text = path.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        return None
    except (OSError, UnicodeDecodeError) as error:
        problems.add(f"{MANIFEST_FILE}: cannot be read ({error})")
        return None
    try:
        manifest = json.loads(text, object_pairs_hook=_no_repeated_keys)
    except RecursionError:
        problems.add(f"{MANIFEST_FILE}: nested too deeply to read")
        return None
    except ValueError as error:
        problems.add(f"{MANIFEST_FILE}: not valid JSON ({error})")
        return None
    if not isinstance(manifest, dict):
        problems.add(f"{MANIFEST_FILE}: must be a JSON object")
        return None
    moment = None
    value = manifest.get("exported_at_utc")
    if value is not None:
        if not isinstance(value, str):
            problems.add(
                f"{MANIFEST_FILE}: key 'exported_at_utc': must be an ISO 8601 "
                f"timestamp, got {value!r}"
            )
        else:
            moment, problem = _parse_utc(value)
            if problem:
                problems.add(f"{MANIFEST_FILE}: key 'exported_at_utc': {problem}")
    files = manifest.get("files", {})
    if not isinstance(files, dict):
        problems.add(f"{MANIFEST_FILE}: key 'files': must be an object")
        return moment
    for name, entry in files.items():
        if name not in hashes or not isinstance(entry, dict):
            continue
        if "sha256" in entry and entry["sha256"] != hashes[name]:
            problems.add(
                f"{MANIFEST_FILE}: {name}: the file does not match the manifest's "
                f"sha256 (it is {hashes[name]})"
            )
        if "rows" in entry and entry["rows"] != counts.get(name):
            problems.add(
                f"{MANIFEST_FILE}: {name}: the manifest says {entry['rows']!r} rows, "
                f"the file holds {counts.get(name)}"
            )
    return moment


def _no_repeated_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    found: dict[str, Any] = {}
    for key, value in pairs:
        if key in found:
            raise ValueError(f"key {key!r} is given more than once")
        found[key] = value
    return found


def load_release_export(directory: str | Path) -> ReleaseExport:
    """Read the four files in `directory`, or raise `ReleaseDataError` listing every problem."""
    folder = Path(directory)
    try:
        is_folder = folder.is_dir()
    except OSError as error:
        raise ReleaseDataError([f"{folder}: cannot be examined ({error.strerror})"], 1) from error
    if not is_folder:
        raise ReleaseDataError([f"{folder}: is not a directory"], 1)
    problems = _Problems()
    segments, kpis = _catalogue(folder, problems)
    calendar = _calendar(folder, problems)
    data_segments, rows, defects = _daily(folder, {k.id: k for k in kpis}, problems)
    hashes = file_hashes(folder) if all((folder / n).is_file() for n in FILES) else {}
    counts = {CATALOGUE_FILE: len(kpis), CALENDAR_FILE: len(calendar), DAILY_FILE: len(rows)}
    exported_at = _manifest(folder, hashes, counts, problems)
    if problems.total:
        raise ReleaseDataError(problems.kept, problems.total)
    return ReleaseExport(
        segments=segments,
        kpis=kpis,
        calendar=calendar,
        data_segments=data_segments,
        rows=rows,
        defects={kpi_id: tuple(found) for kpi_id, found in sorted(defects.items())},
        exported_at=exported_at,
        hashes=hashes,
    )


def daily_totals(
    export: ReleaseExport, kpi_id: str, *, by: str | None = None
) -> dict[tuple[Any, ...], tuple[float, float | None]]:
    """The numerator and denominator of a KPI summed over the segments, by date.

    The key is `(date,)`, or `(date, value)` when `by` names a segment column of the data: the
    sums are then over the other segments. A count has a denominator of None. A row whose
    numerator or denominator was not a number is left out of the sums; a KPI with defects is not
    read, so what a sum would have been is not asked.
    """
    at = None if by is None else export.data_segments.index(by)
    sums: dict[tuple[Any, ...], list[float]] = {}
    for row in export.rows:
        if row.kpi_id != kpi_id or row.numerator is None:
            continue
        key = (row.date,) if at is None else (row.date, row.segments[at])
        entry = sums.setdefault(key, [0.0, 0.0, 0])
        entry[0] += row.numerator
        entry[1] += row.denominator or 0.0
        entry[2] += row.denominator is not None
    return {key: (n, d if k else None) for key, (n, d, k) in sums.items()}
