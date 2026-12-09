# Analyst-IV slice 1 (experiment readout) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** An agent that reads an experiment's messy inputs and returns observations, reasons, conclusions and recommendations in which every sentence cites evidence and is checked by code.

**Architecture:** Model drafts, code verifies. Readers turn files into documents; a model maps them to a Referee spec (or the user supplies one); Referee reviews the experiment; its output becomes an evidence ledger; the model writes cited sentences; rules V1 to V8 accept, send back, or drop each sentence.

**Tech Stack:** Python 3.12, pytest, ruff, PyYAML, Referee (sibling, installed from `../referee`), `anthropic` SDK (optional, live runs only).

**Spec:** `analyst-iv/docs/design/2026-11-27-analyst-iv-slice1-design.md`

## Global Constraints

- Python `>=3.12,<3.13`; ruff `line-length = 100`, rules `E F I B UP`; pytest `>=8.3,<9`.
- **No import of, and no mention of, `analytics_lab` or `analytics-lab` anywhere under `src/`, `tests/` or `pyproject.toml`** (guarded by a test, Task 1). Test data comes from `referee/tests/data/hybrid_offer_page_5000` and `referee/examples/offer-page-results.yaml`.
- Referee is used only through its public command (`referee.cli.main` with `--format json`) and `referee.loader.parse_spec`. No private Referee names.
- The model never runs in tests. Tests use `ReplayProposer` only.
- Credentials come from the environment the SDK reads; never from an argument or a file.
- Diff budget: at most 400 changed lines per commit (the repo's pre-commit refuses more). Commit only when the user has asked.
- Work on a branch, not `main`. All data is synthetic.

## Review Focus

Failure modes the spec implies that no single task's main test exercises; each has a test in the task named.

1. Numbers written with a Unicode minus (`−0.12`) or thousands separators (`2,824`) must still match the ledger (Task 4).
2. A rate written as a percentage (`4.2%`) must match a ledger ratio `0.042`, and `4.2` without `%` must not (Task 4).
3. An empty, unreadable, or oversized document must raise `ReadError`, never become a silent empty document (Task 3).
4. Referee exiting 2 or 3 (unreadable data, internal failure) must stop the run with Referee's own message, no draft (Task 5).
5. When repairs run out, failing sentences are dropped and listed, the report says `partial`, and the exit status is non-zero (Task 8).

---

### Task 1: Scaffold, CI job and independence guard

**Files:**
- Create: `analyst-iv/pyproject.toml`, `analyst-iv/src/analyst_iv/__init__.py`, `analyst-iv/tests/conftest.py`, `analyst-iv/tests/test_independence.py`
- Modify: `.github/workflows/ci.yml`

**Interfaces:**
- Produces: package `analyst_iv` with `__version__`; fixtures `fixture_dir`, `spec_path` in `conftest.py` (paths to the Referee fixture and example spec).

- [ ] **Step 1: Create `pyproject.toml`**

```toml
[build-system]
requires = ["setuptools>=75"]
build-backend = "setuptools.build_meta"

[project]
name = "analyst-iv"
version = "0.1.0"
description = "Reads an experiment's inputs and writes a checked analyst readout; Referee does the statistics"
requires-python = ">=3.12,<3.13"
# Referee is a sibling and is installed from its folder first:
#   python -m pip install -e ../referee -e '.[dev]'
dependencies = ["pyyaml>=6,<7", "defusedxml>=0.7,<1"]

[project.optional-dependencies]
llm = ["anthropic>=1.12,<2"]
dev = ["anthropic>=1.12,<2", "pytest>=8.3,<9", "ruff>=0.12,<1"]

[tool.setuptools.packages.find]
where = ["src"]

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-ra"

[tool.ruff]
target-version = "py312"
line-length = 100

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP"]
```

- [ ] **Step 2: Create `src/analyst_iv/__init__.py` and `tests/conftest.py`**

```python
# src/analyst_iv/__init__.py
"""Analyst-IV: a checked analyst readout of an experiment."""

__version__ = "0.1.0"
```

```python
# tests/conftest.py
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]  # the repository root


@pytest.fixture
def fixture_dir() -> Path:
    return ROOT / "referee" / "tests" / "data" / "hybrid_offer_page_5000"


@pytest.fixture
def spec_path() -> Path:
    return ROOT / "referee" / "examples" / "offer-page-results.yaml"
```

- [ ] **Step 3: Write the independence test**

```python
# tests/test_independence.py
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
# Built from parts so that this file does not contain the words it forbids.
FORBIDDEN = ("analytics" + "_lab", "analytics" + "-lab")


def test_project_never_mentions_the_lab():
    files = [PROJECT / "pyproject.toml", *PROJECT.glob("src/**/*.py"), *PROJECT.glob("tests/**/*.py")]
    hits = [
        f"{path.relative_to(PROJECT)}: {word}"
        for path in files
        for word in FORBIDDEN
        if word in path.read_text(encoding="utf-8")
    ]
    assert hits == []
```

- [ ] **Step 4: Set up and run**

Run: `cd analyst-iv && python3.12 -m venv .venv && . .venv/bin/activate && python -m pip install -e ../referee -e '.[dev]' && python -m pytest -q`
Expected: `1 passed`.

- [ ] **Step 5: Add the CI job.** In `.github/workflows/ci.yml`: in `changes.outputs` add `analyst_iv: ${{ steps.filter.outputs.analyst_iv }}`; in the script initialise `analyst_iv=false`, set `analyst_iv=true` on the non-PR branch and on the `.github/` branch, add `if echo "$files" | grep -q '^\(analyst-iv\|referee\)/'; then analyst_iv=true; fi`, and write `echo "analyst_iv=$analyst_iv"` to the output. Append this job after `specwright-quality-gate`:

```yaml
  analyst-iv-quality-gate:
    needs: changes
    if: needs.changes.outputs.analyst_iv == 'true'
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: analyst-iv
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Install projects
        run: python -m pip install uv && uv pip install --system -e ../referee -e '.[dev]'
      - name: Lint
        run: ruff check src tests
      - name: Test
        run: python -m pytest -q
```

Run: `python -c "import yaml;yaml.safe_load(open('.github/workflows/ci.yml'))"` from the repo root. Expected: no error.

- [ ] **Step 6: Commit (when authorized)**: `git add analyst-iv/pyproject.toml analyst-iv/src analyst-iv/tests .github/workflows/ci.yml && git commit -m "feat(analyst-iv): scaffold project, CI job, independence guard"`

---

### Task 2: Evidence ledger

**Files:**
- Create: `analyst-iv/src/analyst_iv/ledger.py`, `analyst-iv/tests/test_ledger.py`

**Interfaces:**
- Produces: `Entry(id, key, label, value, unit, source, trust)`; `Ledger.add(*, key, label, value, source, trust, unit="") -> Entry`; `Ledger.get(id) -> Entry | None`; `Ledger.by_key(key) -> list[Entry]`; `Ledger.rows() -> list[dict]`; iteration and `len`. `Trust = Literal["parsed", "computed", "read-from-image"]`.

- [ ] **Step 1: Failing test**

```python
# tests/test_ledger.py
import pytest

from analyst_iv.ledger import Ledger


def test_ids_are_sequential_and_lookup_works():
    ledger = Ledger()
    a = ledger.add(key="k.a", label="A", value=1, source="s", trust="computed")
    b = ledger.add(key="k.b", label="B", value=2.5, unit="usd", source="s", trust="parsed")
    assert (a.id, b.id) == ("E1", "E2")
    assert ledger.get("E2") is b and ledger.get("E9") is None
    assert ledger.by_key("k.a") == [a]
    assert [row["id"] for row in ledger.rows()] == ["E1", "E2"]


def test_unknown_trust_is_refused():
    with pytest.raises(ValueError, match="trust"):
        Ledger().add(key="k", label="L", value=1, source="s", trust="guessed")
```

- [ ] **Step 2:** Run `python -m pytest tests/test_ledger.py -q`. Expected: FAIL (`ModuleNotFoundError`).

- [ ] **Step 3: Implement**

```python
# src/analyst_iv/ledger.py
"""The evidence ledger: every fact a sentence may cite, with where it came from."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import asdict, dataclass
from typing import Literal

Trust = Literal["parsed", "computed", "read-from-image"]
_TRUSTS = ("parsed", "computed", "read-from-image")
Value = int | float | str | bool


@dataclass(frozen=True, kw_only=True)
class Entry:
    id: str
    key: str  # a stable machine name, e.g. "effect.variant_b.adjusted_p_value"
    label: str
    value: Value
    unit: str
    source: str
    trust: Trust


class Ledger:
    def __init__(self) -> None:
        self._entries: list[Entry] = []

    def add(
        self, *, key: str, label: str, value: Value, source: str, trust: str, unit: str = ""
    ) -> Entry:
        if trust not in _TRUSTS:
            raise ValueError(f"trust must be one of {list(_TRUSTS)}, got {trust!r}")
        entry = Entry(
            id=f"E{len(self._entries) + 1}",
            key=key,
            label=label,
            value=value,
            unit=unit,
            source=source,
            trust=trust,  # type: ignore[arg-type]
        )
        self._entries.append(entry)
        return entry

    def get(self, entry_id: str) -> Entry | None:
        return next((e for e in self._entries if e.id == entry_id), None)

    def by_key(self, key: str) -> list[Entry]:
        return [e for e in self._entries if e.key == key]

    def rows(self) -> list[dict[str, object]]:
        return [asdict(e) for e in self._entries]

    def __iter__(self) -> Iterator[Entry]:
        return iter(self._entries)

    def __len__(self) -> int:
        return len(self._entries)
```

- [ ] **Step 4:** Run `python -m pytest tests/test_ledger.py -q && ruff check src tests`. Expected: `2 passed`, ruff clean.
- [ ] **Step 5: Commit (when authorized)**: `feat(analyst-iv): evidence ledger`

---

### Task 3: Document readers

**Files:**
- Create: `analyst-iv/src/analyst_iv/documents.py`, `analyst-iv/tests/test_documents.py`

**Interfaces:**
- Produces: `Document(name, text, image=None, media_type=None)` with property `trust`; `ReadError(ValueError)`; `read_document(path) -> Document`; `MAX_TEXT_CHARS = 200_000`.

- [ ] **Step 1: Failing tests**

```python
# tests/test_documents.py
import zipfile
from pathlib import Path

import pytest

from analyst_iv.documents import ReadError, read_document

DOCX_BODY = (
    '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'
    "<w:p><w:r><w:t>Control converts at 4.2%</w:t></w:r></w:p>"
    "<w:tbl><w:tr><w:tc><w:p><w:r><w:t>arm</w:t></w:r></w:p></w:tc>"
    "<w:tc><w:p><w:r><w:t>share</w:t></w:r></w:p></w:tc></w:tr></w:tbl>"
    "</w:body></w:document>"
)


def _docx(path: Path) -> Path:
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("word/document.xml", DOCX_BODY)
    return path


def test_text_docx_and_image_are_read(tmp_path):
    (tmp_path / "brief.md").write_text("Allocation is 50/50.", encoding="utf-8")
    text = read_document(tmp_path / "brief.md")
    assert (text.text, text.trust) == ("Allocation is 50/50.", "parsed")

    docx = read_document(_docx(tmp_path / "brief.docx"))
    assert "Control converts at 4.2%" in docx.text and "arm\tshare" in docx.text

    (tmp_path / "chart.png").write_bytes(b"\x89PNG\r\n")
    image = read_document(tmp_path / "chart.png")
    assert (image.trust, image.media_type, image.text) == ("read-from-image", "image/png", "")


@pytest.mark.parametrize(
    ("name", "content", "message"),
    [
        ("empty.md", b"   \n", "no text"),
        ("big.txt", b"x" * 200_001, "too large"),
        ("notes.xyz", b"data", "unsupported"),
        ("broken.docx", b"not a zip", "not a readable Word file"),
        ("latin.txt", b"\xff\xfe\x00bad", "UTF-8"),
        ("missing-file.txt", None, "cannot be read"),
    ],
)
def test_unreadable_documents_are_refused(tmp_path, name, content, message):
    path = tmp_path / name
    if content is not None:
        path.write_bytes(content)
    with pytest.raises(ReadError, match=message):
        read_document(path)


def test_a_word_file_with_an_entity_declaration_is_refused(tmp_path):
    # Security property: untrusted XML must not expand entities (XXE, billion laughs).
    hostile = (
        '<?xml version="1.0"?><!DOCTYPE d [<!ENTITY x "boom">]>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        "<w:body><w:p><w:r><w:t>&x;</w:t></w:r></w:p></w:body></w:document>"
    )
    path = tmp_path / "hostile.docx"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("word/document.xml", hostile)
    with pytest.raises(ReadError, match="not a readable Word file"):
        read_document(path)
```

- [ ] **Step 2:** Run `python -m pytest tests/test_documents.py -q`. Expected: FAIL.

- [ ] **Step 3: Implement**

```python
# src/analyst_iv/documents.py
"""Readers: a file becomes a Document, or a ReadError that says why not."""

from __future__ import annotations

import zipfile
from dataclasses import dataclass
from pathlib import Path
from xml.etree.ElementTree import Element  # type hint only; parsing is done by defusedxml

from defusedxml import DefusedXmlException
from defusedxml import ElementTree as SafeElementTree

MAX_TEXT_CHARS = 200_000
TEXT_SUFFIXES = {".txt", ".md", ".csv", ".json", ".yaml", ".yml"}
IMAGE_TYPES = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
}
_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


class ReadError(ValueError):
    """A file could not be turned into a document."""


@dataclass(frozen=True, kw_only=True)
class Document:
    name: str
    text: str
    image: bytes | None = None
    media_type: str | None = None

    @property
    def trust(self) -> str:
        return "read-from-image" if self.image is not None else "parsed"


def _docx_text(path: Path) -> str:
    try:
        with zipfile.ZipFile(path) as archive:
            root = SafeElementTree.fromstring(archive.read("word/document.xml"))
    except (zipfile.BadZipFile, KeyError, SafeElementTree.ParseError, DefusedXmlException) as error:
        raise ReadError(f"{path.name}: not a readable Word file ({error})") from error

    def words(node: Element) -> str:
        return "".join(t.text or "" for t in node.iter(f"{_W}t"))

    lines: list[str] = []
    body = root.find(f"{_W}body")
    for child in body if body is not None else []:
        if child.tag == f"{_W}p":
            lines.append(words(child))
        elif child.tag == f"{_W}tbl":
            for row in child.iter(f"{_W}tr"):
                lines.append("\t".join(words(cell) for cell in row.findall(f"{_W}tc")))
    return "\n".join(lines)


def read_document(path: str | Path) -> Document:
    path = Path(path)
    suffix = path.suffix.lower()
    try:
        if suffix in IMAGE_TYPES:
            return Document(
                name=path.name, text="", image=path.read_bytes(), media_type=IMAGE_TYPES[suffix]
            )
        if suffix == ".docx":
            text = _docx_text(path)
        elif suffix in TEXT_SUFFIXES:
            text = path.read_text(encoding="utf-8")
        else:
            raise ReadError(f"{path.name}: unsupported file type {suffix or '(none)'}")
    except UnicodeDecodeError as error:
        raise ReadError(f"{path.name}: not valid UTF-8 (byte {error.start})") from error
    except OSError as error:
        raise ReadError(f"{path.name}: cannot be read: {error.strerror or error}") from error
    if not text.strip():
        raise ReadError(f"{path.name}: has no text")
    if len(text) > MAX_TEXT_CHARS:
        raise ReadError(f"{path.name}: too large for context ({len(text):,} characters)")
    return Document(name=path.name, text=text)
```

- [ ] **Step 4:** Run `python -m pytest tests/test_documents.py -q && ruff check src tests`. Expected: all pass.
- [ ] **Step 5: Commit (when authorized)**: `feat(analyst-iv): document readers`

---

### Task 4: Verifier (rules V1 to V8)

**Files:**
- Create: `analyst-iv/src/analyst_iv/verify.py`, `analyst-iv/tests/test_verify.py`

**Interfaces:**
- Consumes: `Ledger`, `Entry` (Task 2).
- Produces: `Sentence(section, text, cites, kind=None, test=None, action=None)`; `Problem(index, rule, message)` (`index` is `None` for a report-level problem); `verify(sentences, ledger, *, alpha=0.05) -> list[Problem]`; `numbers_in(text) -> list[str]`; `APPROXIMATE` (compiled regex, reused by Task 7); `SECTIONS`, `ACTIONS`.
- Ledger keys the rules read: `referee.verdict` (`invalid|caution|clear`), `effect.readable` (bool), `*.adjusted_p_value`, `finding.blocker.<RULE-ID>`.

- [ ] **Step 1: Failing tests** (one parametrized failing-case table plus a clean case)

```python
# tests/test_verify.py
import pytest

from analyst_iv.ledger import Ledger
from analyst_iv.verify import Sentence, verify


def make_ledger(verdict="clear", readable=True):
    ledger = Ledger()
    ledger.add(key="referee.verdict", label="verdict", value=verdict, source="r", trust="computed")
    ledger.add(key="effect.readable", label="readable", value=readable, source="r", trust="computed")
    ledger.add(key="assigned.control", label="n", value=2824, unit="players", source="r", trust="computed")
    ledger.add(key="effect.b.difference", label="diff", value=-0.125, source="r", trust="computed")
    ledger.add(key="effect.b.relative_difference", label="rel", value=0.042, unit="ratio", source="r", trust="computed")
    ledger.add(key="effect.b.adjusted_p_value", label="p", value=0.01, source="r", trust="computed")
    ledger.add(key="chart.share", label="share", value=7, source="chart.png", trust="read-from-image")
    ledger.add(key="finding.blocker.RES-001", label="SRM", value="Sample ratio mismatch", source="r", trust="computed")
    return ledger  # ids: E1 verdict, E2 readable, E3 n, E4 diff, E5 rel, E6 p, E7 image, E8 finding


def obs(text, *cites, **extra):
    return Sentence(section="observations", text=text, cites=cites, **extra)


COVER = obs("RES-001 flags a sample ratio mismatch.", "E8")


def test_a_clean_report_passes():
    sentences = [
        COVER,
        obs("The control arm had 2,824 players.", "E3"),
        obs("The difference was −0.125.", "E4"),
        obs("The relative lift was 4.2%.", "E5"),
        obs("The chart shows 7 (from image).", "E7"),
        Sentence(section="reasons", text="Arms differ in size.", cites=("E8",), kind="supported"),
        Sentence(section="reasons", text="Bucketing may be skewed.", cites=("E8",),
                 kind="hypothesis", test="Compare assignment counts by day."),
        Sentence(section="recommendations", text="Ship it.", cites=("E6",), action="ship"),
    ]
    assert verify(sentences, make_ledger()) == []


@pytest.mark.parametrize(
    ("rule", "sentence", "ledger_kwargs"),
    [
        ("V1", obs("The control arm had 2,824 players.", "E99"), {}),
        ("V1", obs("The control arm had 2,824 players."), {}),
        ("V2", obs("The control arm had 2,825 players.", "E3"), {}),
        ("V2", obs("The relative lift was 4.2.", "E5"), {}),          # ratio needs the % sign
        ("V3", obs("The chart shows 7.", "E7"), {}),                  # image number, not flagged
        ("V3", Sentence(section="conclusions", text="Share is 7 (from image).", cites=("E7",)), {}),
        ("V4", Sentence(section="reasons", text="Because.", cites=("E3",), kind="supported"), {}),
        ("V4", Sentence(section="reasons", text="Maybe.", cites=("E8",), kind="hypothesis"), {}),
        ("V4", Sentence(section="reasons", text="Maybe.", cites=("E8",)), {}),
        ("V5", obs("The variant caused the drop.", "E8"), {"verdict": "invalid", "readable": False}),
        ("V6", obs("About 2,824 players joined.", "E3"), {}),
        ("V7", Sentence(section="recommendations", text="Ship.", cites=("E6",), action="ship"),
         {"verdict": "invalid", "readable": False}),
        ("V7", Sentence(section="recommendations", text="Ship.", cites=("E3",), action="ship"), {}),
    ],
)
def test_each_rule_catches_its_violation(rule, sentence, ledger_kwargs):
    problems = verify([COVER, sentence], make_ledger(**ledger_kwargs))
    assert rule in {p.rule for p in problems}


def test_causal_wording_is_fine_when_the_data_is_valid():
    problems = verify([COVER, obs("The variant caused the lift.", "E8")], make_ledger())
    assert "V5" not in {p.rule for p in problems}


def test_a_blocker_that_is_never_mentioned_is_reported_for_the_whole_report():
    problems = verify([obs("The control arm had 2,824 players.", "E3")], make_ledger())
    assert [(p.index, p.rule) for p in problems] == [(None, "V8")]
```

- [ ] **Step 2:** Run `python -m pytest tests/test_verify.py -q`. Expected: FAIL (`ModuleNotFoundError`).

- [ ] **Step 3: Implement**

```python
# src/analyst_iv/verify.py
"""The checks between the model's sentences and the reader (rules V1 to V8)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal

from analyst_iv.ledger import Entry, Ledger

SECTIONS = ("observations", "reasons", "conclusions", "recommendations")
ACTIONS = ("ship", "hold", "rerun", "investigate", "fix_tracking")
Section = Literal["observations", "reasons", "conclusions", "recommendations"]

_IDS = re.compile(r"\b(?:[A-Z]{3}-\d{3}|E\d+)\b")
_DATES = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
_NUMBER = re.compile(r"(?<![\w.])-?\d[\d,]*(?:\.\d+)?%?")
_CAUSAL = re.compile(
    r"\b(caused|causes|causing|drove|drives|led to|leads to|"
    r"because of the (?:variant|treatment|change)|due to the (?:variant|treatment|change))\b",
    re.IGNORECASE,
)
APPROXIMATE = re.compile(
    r"\b(?:about|around|roughly|approximately|nearly|almost|circa)\s+[$€£]?\d|~\s*\d",
    re.IGNORECASE,
)


@dataclass(frozen=True, kw_only=True)
class Sentence:
    section: Section
    text: str
    cites: tuple[str, ...]
    kind: Literal["supported", "hypothesis"] | None = None
    test: str | None = None
    action: str | None = None


@dataclass(frozen=True, kw_only=True)
class Problem:
    index: int | None  # None: about the report as a whole
    rule: str
    message: str


def numbers_in(text: str) -> list[str]:
    cleaned = _DATES.sub(" ", _IDS.sub(" ", text.replace("−", "-")))
    return [m.group(0) for m in _NUMBER.finditer(cleaned)]


def _supported(token: str, entries: list[Entry]) -> bool:
    percent = token.endswith("%")
    raw = token.rstrip("%").replace(",", "")
    try:
        shown = float(raw)
    except ValueError:
        return False
    places = len(raw.split(".")[1]) if "." in raw else 0
    for entry in entries:
        value = entry.value
        if isinstance(value, bool) or not isinstance(value, int | float):
            continue
        candidate = value * 100 if percent else value
        if abs(round(candidate, places) - shown) < 1e-9:
            return True
    return False


def _flag(ledger: Ledger, key: str) -> object | None:
    found = ledger.by_key(key)
    return found[0].value if found else None


def verify(sentences: list[Sentence], ledger: Ledger, *, alpha: float = 0.05) -> list[Problem]:
    problems: list[Problem] = []
    verdict = _flag(ledger, "referee.verdict")
    readable = _flag(ledger, "effect.readable") is True
    valid = verdict in ("clear", "caution") and readable

    for i, s in enumerate(sentences):

        def bad(rule: str, message: str, i: int = i) -> None:
            problems.append(Problem(index=i, rule=rule, message=message))

        cited = [ledger.get(c) for c in s.cites]
        unknown = [c for c, e in zip(s.cites, cited, strict=True) if e is None]
        entries = [e for e in cited if e is not None]
        if not s.cites:
            bad("V1", "cites no evidence")
        if unknown:
            bad("V1", f"cites unknown evidence {unknown}")

        for token in numbers_in(s.text):
            if not _supported(token, entries):
                bad("V2", f"the number {token} matches no cited entry at that rounding")

        if any(e.trust == "read-from-image" for e in entries) and (
            s.section != "observations" or "from image" not in s.text.lower()
        ):
            bad("V3", "image-only numbers may appear only in observations, marked '(from image)'")

        if s.section == "reasons":
            if s.kind is None:
                bad("V4", "a reason must be 'supported' or 'hypothesis'")
            elif s.kind == "supported" and not any(e.trust == "computed" for e in entries):
                bad("V4", "a supported reason must cite computed evidence")
            elif s.kind == "hypothesis" and not (s.test or "").strip():
                bad("V4", "a hypothesis must say what would test it")
        elif s.kind is not None:
            bad("V4", "only reasons carry a kind")
        if s.section == "recommendations" and s.action not in ACTIONS:
            bad("V4", f"a recommendation needs an action from {list(ACTIONS)}")
        elif s.section != "recommendations" and s.action is not None:
            bad("V4", "only recommendations carry an action")

        if _CAUSAL.search(s.text) and not valid:
            bad("V5", "causal wording needs a valid Referee verdict and a readable effect")

        if APPROXIMATE.search(s.text):
            bad("V6", "approximate wording cannot carry a number")

        if s.action == "ship":
            significant = any(
                e.key.endswith(".adjusted_p_value")
                and isinstance(e.value, int | float)
                and e.value < alpha
                for e in entries
            )
            if not valid or not significant:
                bad("V7", "ship needs a valid verdict, a readable effect and a cited p below alpha")

    joined = " ".join(s.text for s in sentences)
    for entry in ledger:
        if entry.key.startswith("finding.blocker."):
            rule_id = entry.key.rsplit(".", 1)[1]
            if rule_id not in joined:
                problems.append(
                    Problem(index=None, rule="V8", message=f"blocker {rule_id} is never mentioned")
                )
    return problems
```

- [ ] **Step 4:** Run `python -m pytest tests/test_verify.py -q && ruff check src tests`. Expected: all pass. Fix any test-data slip by checking the ids in the ledger comment.

- [ ] **Step 5: Mutation check.** Evidence that the tests guard the rules: for each of `V2`, `V7`, `V8`, temporarily break the rule (for example change `< 1e-9` to `< 1e9`, replace `not valid or not significant` with `False`, delete the `V8` loop), run `python -m pytest tests/test_verify.py -q`, confirm a failure, then restore. Paste the three failure summaries in the task notes.

- [ ] **Step 6: Commit (when authorized)**: `feat(analyst-iv): verifier rules V1-V8`

---

### Task 5: Referee bridge

**Files:**
- Create: `analyst-iv/src/analyst_iv/referee_bridge.py`, `analyst-iv/tests/test_referee_bridge.py`

**Interfaces:**
- Consumes: `Ledger` (Task 2).
- Produces: `RefereeRefused(RuntimeError)`; `run_referee(spec_path, data_dir, experiment_id, as_of=None) -> dict` (the `results_review` JSON report); `ledger_from_report(report, ledger) -> None`.
- Ledger keys written: `referee.verdict`, `referee.count.<severity>`, `finding.<severity>.<RULE-ID>`, `n_arms`, `assigned.<arm>`, `analysed.<arm>`, `effect.readable`, and (only when readable) `effect.<arm>.<field>`.

- [ ] **Step 1: Failing tests**

```python
# tests/test_referee_bridge.py
import pytest

from analyst_iv.ledger import Ledger
from analyst_iv.referee_bridge import RefereeRefused, ledger_from_report, run_referee


def test_the_planted_problems_reach_the_ledger_and_no_effect_is_published(fixture_dir, spec_path):
    report = run_referee(spec_path, fixture_dir, "hybrid_offer_page", "2026-06-30T00:00:00Z")
    ledger = Ledger()
    ledger_from_report(report, ledger)

    def value(key):
        return ledger.by_key(key)[0].value

    assert value("referee.verdict") == "invalid"
    assert value("assigned.control") == 997 and value("n_arms") == 3
    blockers = {e.key for e in ledger if e.key.startswith("finding.blocker.")}
    assert blockers == {"finding.blocker.RES-001", "finding.blocker.RES-002"}  # Task 9 cites both
    assert value("effect.readable") is False
    assert not [e for e in ledger if e.key.startswith("effect.") and e.key != "effect.readable"]
    assert {e.trust for e in ledger} == {"computed"}


def test_referee_refusing_the_data_stops_the_run(spec_path, tmp_path):
    with pytest.raises(RefereeRefused, match="experiment"):
        run_referee(spec_path, tmp_path, "hybrid_offer_page")
```

- [ ] **Step 2:** Run `python -m pytest tests/test_referee_bridge.py -q`. Expected: FAIL.

- [ ] **Step 3: Implement**

```python
# src/analyst_iv/referee_bridge.py
"""Runs Referee's results review and turns its report into ledger entries."""

from __future__ import annotations

import io
import json
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from typing import Any

from referee.cli import main as referee_main

from analyst_iv.ledger import Ledger

_EFFECT_FIELDS = (
    "n_treatment", "n_control", "mean_treatment", "mean_control", "difference",
    "ci_low", "ci_high", "relative_difference", "p_value", "adjusted_p_value",
)  # fmt: skip
_UNITS = {"relative_difference": "ratio", "n_treatment": "players", "n_control": "players"}


class RefereeRefused(RuntimeError):
    """Referee could not read the spec or the data, or failed inside."""


def run_referee(
    spec_path: str | Path, data_dir: str | Path, experiment_id: str, as_of: str | None = None
) -> dict[str, Any]:
    argv = ["review-results", str(spec_path), str(data_dir)]
    argv += ["--experiment-id", experiment_id, "--format", "json"]
    if as_of is not None:
        argv += ["--as-of", as_of]
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = referee_main(argv)
    if code not in (0, 1):  # 1 means Referee found a blocker, which is a result, not a failure
        raise RefereeRefused(err.getvalue().strip() or f"referee exited with status {code}")
    return json.loads(out.getvalue())


def ledger_from_report(report: dict[str, Any], ledger: Ledger) -> None:
    source = "referee review-results"

    def add(key: str, label: str, value: Any, unit: str = "") -> None:
        ledger.add(key=key, label=label, value=value, unit=unit, source=source, trust="computed")

    add("referee.verdict", "Referee verdict", report["verdict"])
    for severity in ("blocker", "warning", "info"):
        add(f"referee.count.{severity}", f"Referee {severity} findings",
            report["counts"][severity], "findings")  # fmt: skip
    for finding in report["findings"]:
        rule, severity = finding["rule_id"], finding["severity"]
        add(f"finding.{severity}.{rule}", f"{rule} ({severity}): {finding['title']}",
            finding["title"], "finding")  # fmt: skip
    assigned = report["population"]["assigned"]
    add("n_arms", "Number of arms", len(assigned), "arms")
    for arm, count in assigned.items():
        add(f"assigned.{arm}", f"Players assigned to {arm}", count, "players")
    for arm, count in report["population"]["analysed"].items():
        add(f"analysed.{arm}", f"Players analysed in {arm}", count, "players")
    effect = report["effect"]
    add("effect.readable", "Effect can be read", bool(effect["readable"]))
    if effect["readable"]:
        for row in effect["arms"]:
            for name in _EFFECT_FIELDS:
                if row.get(name) is not None:
                    add(f"effect.{row['arm']}.{name}", f"{row['arm']} {name} on {effect['metric']}",
                        row[name], _UNITS.get(name, ""))  # fmt: skip
```

- [ ] **Step 4:** Run `python -m pytest tests/test_referee_bridge.py -q && ruff check src tests`. Expected: pass. If `referee_main`'s refusal text for an empty folder differs, adjust the `match=` to the actual first words (print `RefereeRefused` text once); do not loosen it to match anything.
- [ ] **Step 5: Commit (when authorized)**: `feat(analyst-iv): Referee bridge and ledger entries`

---

### Task 6: Proposers (real model call and replay)

**Files:**
- Create: `analyst-iv/src/analyst_iv/proposers.py`, `analyst-iv/tests/test_proposers.py`

**Interfaces:**
- Produces: `Request(stage, system, content, schema)` where `stage` is `"mapping"` or `"draft"` and `content` is a tuple of API content blocks; `Response(text, model=None)`; `ProposerError(RuntimeError)`; `Proposer` protocol `propose(request) -> Response`; `ReplayProposer(responses: dict[str, list])` and `ReplayProposer.from_file(path)`; `AnthropicProposer(model="claude-opus-5-5", effort="high", client=None)` with `request_body(request) -> dict`; `text_block(text)`, `image_block(document)`.
- Replay file format: `{"mapping": [<object or string>, ...], "draft": [...]}`; responses are consumed in order per stage.

- [ ] **Step 1: Failing tests**

```python
# tests/test_proposers.py
import json

import pytest

from analyst_iv.documents import Document
from analyst_iv.proposers import (
    AnthropicProposer, ProposerError, ReplayProposer, Request, image_block, text_block,
)

REQUEST = Request(stage="draft", system="s", content=(text_block("hi"),), schema={"type": "object"})


def test_replay_returns_responses_in_order_per_stage_then_runs_out():
    replay = ReplayProposer({"draft": [{"a": 1}, "second"], "mapping": [{"m": 1}]})
    assert json.loads(replay.propose(REQUEST).text) == {"a": 1}
    assert replay.propose(REQUEST).text == "second"
    with pytest.raises(ProposerError, match="draft"):
        replay.propose(REQUEST)


def test_replay_file_must_be_an_object(tmp_path):
    path = tmp_path / "r.json"
    path.write_text("[1]", encoding="utf-8")
    with pytest.raises(ProposerError, match="replay"):
        ReplayProposer.from_file(path)


def test_request_body_has_the_schema_and_image_blocks():
    proposer = AnthropicProposer()
    doc = Document(name="c.png", text="", image=b"abc", media_type="image/png")
    body = proposer.request_body(
        Request(stage="draft", system="sys", content=(image_block(doc),), schema={"type": "object"})
    )
    assert body["model"] == "claude-opus-5-5" and body["system"] == "sys"
    block = body["messages"][0]["content"][0]
    assert block["type"] == "image" and block["source"]["media_type"] == "image/png"
    assert body["output_config"]["format"]["schema"] == {"type": "object"}


def test_a_missing_sdk_or_credential_is_a_proposer_error():
    class NoCredentials:
        class messages:  # noqa: N801
            @staticmethod
            def stream(**_):
                raise TypeError("Could not resolve authentication method")

    with pytest.raises(ProposerError, match="credentials"):
        AnthropicProposer(client=NoCredentials()).propose(REQUEST)
```

- [ ] **Step 2:** Run `python -m pytest tests/test_proposers.py -q`. Expected: FAIL.

- [ ] **Step 3: Implement**

```python
# src/analyst_iv/proposers.py
"""The model call and its offline replay. Both answer `propose(request) -> Response`."""

from __future__ import annotations

import base64
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal, Protocol

from analyst_iv.documents import Document

DEFAULT_MODEL = "claude-opus-5-5"
EFFORTS = ("low", "medium", "high", "xhigh", "max")
MAX_OUTPUT_TOKENS = 32_000


class ProposerError(RuntimeError):
    """The proposer could not produce a response."""


@dataclass(frozen=True, kw_only=True)
class Request:
    stage: Literal["mapping", "draft"]
    system: str
    content: tuple[dict[str, Any], ...]
    schema: dict[str, Any]


@dataclass(frozen=True, kw_only=True)
class Response:
    text: str
    model: str | None = None


class Proposer(Protocol):
    def propose(self, request: Request) -> Response: ...


def text_block(text: str) -> dict[str, Any]:
    return {"type": "text", "text": text}


def image_block(document: Document) -> dict[str, Any]:
    data = base64.standard_b64encode(document.image or b"").decode("ascii")
    return {
        "type": "image",
        "source": {"type": "base64", "media_type": document.media_type, "data": data},
    }


class ReplayProposer:
    """Canned responses, consumed in order for each stage. No model is called."""

    def __init__(self, responses: dict[str, list[Any]]) -> None:
        self._responses = {
            stage: [r if isinstance(r, str) else json.dumps(r) for r in items]
            for stage, items in responses.items()
        }
        self._next: dict[str, int] = {}

    @classmethod
    def from_file(cls, path: str | Path) -> ReplayProposer:
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
            raise ProposerError(f"{path}: cannot be read as a replay file: {error}") from error
        if not isinstance(data, dict) or not all(isinstance(v, list) for v in data.values()):
            raise ProposerError(f"{path}: a replay file is an object of lists, one per stage")
        return cls(data)

    def propose(self, request: Request) -> Response:
        position = self._next.get(request.stage, 0)
        items = self._responses.get(request.stage, [])
        if position >= len(items):
            raise ProposerError(f"the replay has no further '{request.stage}' response")
        self._next[request.stage] = position + 1
        return Response(text=items[position], model="replay")


class AnthropicProposer:
    """Calls Claude through the official SDK with a JSON-schema output and no tools.

    Credentials come only from the environment the SDK resolves."""

    def __init__(
        self, *, model: str = DEFAULT_MODEL, effort: str = "high", client: Any = None
    ) -> None:
        if effort not in EFFORTS:
            raise ProposerError(f"effort must be one of {list(EFFORTS)}, got {effort!r}")
        self.model, self.effort, self._client = model, effort, client

    def request_body(self, request: Request) -> dict[str, Any]:
        return {
            "model": self.model,
            "max_tokens": MAX_OUTPUT_TOKENS,
            "system": request.system,
            "messages": [{"role": "user", "content": list(request.content)}],
            "output_config": {
                "effort": self.effort,
                "format": {"type": "json_schema", "schema": request.schema},
            },
        }

    def propose(self, request: Request) -> Response:
        try:
            import anthropic
        except ImportError as error:
            raise ProposerError("the anthropic package is not installed: pip install -e '.[llm]'") from error
        try:
            client = self._client or anthropic.Anthropic()
            with client.messages.stream(**self.request_body(request)) as stream:
                message = stream.get_final_message()
        except TypeError as error:
            if "Could not resolve authentication method" not in str(error):
                raise
            raise ProposerError("no credentials found: set ANTHROPIC_API_KEY or use --replay") from error
        except anthropic.AuthenticationError as error:
            raise ProposerError("the API rejected the credentials (401)") from error
        except anthropic.APIStatusError as error:
            raise ProposerError(f"the API returned HTTP {error.status_code}: {error}") from error
        except anthropic.APIConnectionError as error:
            raise ProposerError(f"could not reach the API: {error}") from error
        if message.stop_reason == "max_tokens":
            raise ProposerError("the response was cut off at the output limit")
        text = "".join(b.text for b in message.content if getattr(b, "type", "") == "text")
        return Response(text=text, model=self.model)
```

- [ ] **Step 4:** Run `python -m pytest tests/test_proposers.py -q && ruff check src tests`. Expected: pass (line length: wrap any line over 100 characters ruff reports).
- [ ] **Step 5: Commit (when authorized)**: `feat(analyst-iv): proposers (model and replay)`

---

### Task 7: Mapping inputs to a Referee spec

**Files:**
- Create: `analyst-iv/src/analyst_iv/mapping.py`, `analyst-iv/tests/test_mapping.py`

**Interfaces:**
- Consumes: `Document` (Task 3), `Proposer`, `Request`, `text_block`, `image_block` (Task 6), `APPROXIMATE`, `numbers_in` (Task 4), `referee.loader.parse_spec`, `referee.loader.LoadError`, `referee.spec.SpecError`.
- Produces: `MappingResult(status, spec_text, rows, questions)` with `status` `"ok"` or `"needs_answers"`; `map_spec(documents, proposer, *, repairs=2) -> MappingResult`; `set_path(root, path, value)`.
- `rows` are dicts `{path, value, kind, source, note}` for the report's mapping table.
- Model JSON: `{"claims": [{"path", "value", "kind", "document", "quote", "note"}], "open_questions": [str]}`; `kind` is `document | inferred | missing | ambiguous | image`.

- [ ] **Step 1: Failing tests.** Use a small valid spec built from the Referee example's values, written as claims.

```python
# tests/test_mapping.py
import json

import pytest

from analyst_iv.documents import Document
from analyst_iv.mapping import map_spec, set_path
from analyst_iv.proposers import ReplayProposer

BRIEF = Document(name="brief.md", text=(
    "Offer page test. We split players 50/50 between control and variant_b. "
    "Primary metric revenue_usd_7d, baseline 1.9 with standard deviation 10.0. "
    "We want to detect a 50% relative lift with alpha 0.05 and power 0.80 over 21 days."
))


def claim(path, value, quote, kind="document", doc="brief.md", note=""):
    return {"path": path, "value": value, "kind": kind, "document": doc, "quote": quote, "note": note}


def test_set_path_builds_nested_dicts_and_lists():
    root = {}
    set_path(root, "arms[1].name", "variant_b")
    set_path(root, "arms[0].name", "control")
    set_path(root, "design.alpha", 0.05)
    assert root == {"arms": [{"name": "control"}, {"name": "variant_b"}], "design": {"alpha": 0.05}}


@pytest.mark.parametrize(
    ("bad_claim", "expected"),
    [
        (claim("design.alpha", 0.05, "alpha is five percent"), "not found in"),       # quote absent
        (claim("design.power", 0.9, "power 0.80"), "number"),                         # value not in quote
        (claim("design.mde_relative", 0.5, "detect a 50% relative lift", doc="nope.md"), "no document"),
    ],
)
def test_unsupported_claims_are_sent_back_then_become_questions(bad_claim, expected):
    replay = ReplayProposer({"mapping": [
        {"claims": [bad_claim], "open_questions": []},
        {"claims": [bad_claim], "open_questions": []},
        {"claims": [bad_claim], "open_questions": []},
    ]})
    result = map_spec([BRIEF], replay, repairs=2)
    assert result.status == "needs_answers"
    assert any(expected in q for q in result.questions)


def test_missing_and_image_claims_become_questions_and_are_never_used():
    chart = Document(name="chart.png", text="", image=b"x", media_type="image/png")
    replay = ReplayProposer({"mapping": [{
        "claims": [
            claim("design.planned_duration_days", None, "", kind="missing", note="no duration given"),
            claim("design.power", 0.8, "", kind="image", doc="chart.png"),
        ],
        "open_questions": [],
    }]})
    result = map_spec([BRIEF, chart], replay, repairs=0)
    assert result.status == "needs_answers" and result.spec_text is None
    assert any("planned_duration_days" in q for q in result.questions)
    assert any("chart.png" in q and "power" in q for q in result.questions)


def test_a_complete_mapping_builds_a_spec_referee_accepts(spec_path):
    # A real, valid spec expressed as 'inferred' claims, to prove the YAML builds and validates.
    import yaml

    spec = yaml.safe_load(spec_path.read_text(encoding="utf-8"))
    claims = []

    def walk(prefix, node):
        if isinstance(node, dict):
            for key, child in node.items():
                walk(f"{prefix}.{key}" if prefix else str(key), child)
        elif isinstance(node, list):
            for i, child in enumerate(node):
                walk(f"{prefix}[{i}]", child)
        else:
            claims.append(claim(prefix, node, "", kind="inferred", note="test"))

    walk("", spec)
    replay = ReplayProposer({"mapping": [json.dumps({"claims": claims, "open_questions": []})]})
    result = map_spec([BRIEF], replay, repairs=0)
    assert result.status == "ok" and "referee_spec_version" in result.spec_text
    assert {row["kind"] for row in result.rows} == {"inferred"}
```

Note: the `"null"` key in `hypothesis` is the string `"null"`; `walk` keeps it as the key `hypothesis.null`, and `set_path` must keep it a string key.

- [ ] **Step 2:** Run `python -m pytest tests/test_mapping.py -q`. Expected: FAIL.

- [ ] **Step 3: Implement**

```python
# src/analyst_iv/mapping.py
"""Maps documents to a Referee spec. The model proposes claims; code checks every one."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any

import yaml
from referee.loader import LoadError, parse_spec
from referee.spec import SpecError

from analyst_iv.documents import Document
from analyst_iv.proposers import Proposer, Request, image_block, text_block
from analyst_iv.verify import APPROXIMATE, numbers_in

KINDS = ("document", "inferred", "missing", "ambiguous", "image")
_STEP = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)|\[(\d+)\]")

SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "claims": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "value": {"anyOf": [{"type": "string"}, {"type": "number"},
                                        {"type": "boolean"}, {"type": "null"}]},
                    "kind": {"type": "string", "enum": list(KINDS)},
                    "document": {"type": "string"},
                    "quote": {"type": "string"},
                    "note": {"type": "string"},
                },
                "required": ["path", "value", "kind", "document", "quote", "note"],
                "additionalProperties": False,
            },
        },
        "open_questions": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["claims", "open_questions"],
    "additionalProperties": False,
}

# The fields a Referee results spec reads. Verify against referee/examples/offer-page-results.yaml
# and referee/docs before changing: Referee's own loader is the authority on what is required.
SPEC_GUIDE = """\
Fill a Referee experiment spec as a list of claims. Use dotted paths with [i] for list items:
referee_spec_version (1), id, title, owner,
hypothesis.null, hypothesis.alternative, hypothesis.direction,
population.randomization_unit, .analysis_unit, .eligibility, .daily_eligible_units,
  .exposure_trigger, .exposure_timing, .interference, .kind,
arms[i].name, arms[i].allocation, arms[i].is_control,
primary_metric.name, .kind, .baseline, .baseline_std (and .column if the data column differs),
guardrails[i].name, .kind, .baseline, .baseline_std, .harmful_direction, .tolerance_relative,
design.mde_relative, .alpha, .power, .sided, .planned_duration_days, .min_duration_days,
procedure.stopping_rule, .srm_check_cadence, .bucketing_salt.
Each claim has a kind:
 document  - the value is in a document; give the document name and a verbatim quote (8+ chars)
             that contains the number written in digits. Never quote approximate wording.
 inferred  - your judgement; a person will confirm it.
 missing   - the documents do not say. value null.
 ambiguous - only approximately given ("about two weeks"). value null.
 image     - read from an image. It will be shown to a person to confirm, never used directly.
Never guess. Put anything unresolved in open_questions."""


@dataclass(frozen=True, kw_only=True)
class MappingResult:
    status: str  # "ok" or "needs_answers"
    spec_text: str | None
    rows: tuple[dict[str, Any], ...]
    questions: tuple[str, ...]


def _tokens(path: str) -> list[str | int]:
    return [int(i) if i else name for name, i in _STEP.findall(path)]


def set_path(root: dict[str, Any], path: str, value: Any) -> None:
    steps = _tokens(path)
    if not steps or isinstance(steps[0], int):
        raise ValueError(f"bad path {path!r}")
    node: Any = root
    for here, following in zip(steps, steps[1:], strict=False):
        default: Any = [] if isinstance(following, int) else {}
        if isinstance(here, int):
            while len(node) <= here:
                node.append(None)
            if node[here] is None:
                node[here] = default
            node = node[here]
        else:
            node = node.setdefault(here, default)
    last = steps[-1]
    if isinstance(last, int):
        while len(node) <= last:
            node.append(None)
    node[last] = value


def _squash(text: str) -> str:
    return " ".join(text.split()).lower()


def _check(claim: dict[str, Any], docs: dict[str, Document]) -> str | None:
    """Why a 'document' claim cannot be used, or None."""
    doc = docs.get(claim["document"])
    quote = claim["quote"]
    if doc is None or doc.image is not None:
        return f"{claim['path']}: no document named {claim['document']!r} with text"
    if len(quote.strip()) < 8 or _squash(quote) not in _squash(doc.text):
        return f"{claim['path']}: the quote was not found in {doc.name}"
    value = claim["value"]
    if isinstance(value, int | float) and not isinstance(value, bool):
        found = False
        for token in numbers_in(quote):
            raw = token.rstrip("%").replace(",", "")
            try:
                number = float(raw)
            except ValueError:
                continue
            candidates = (number, number / 100) if token.endswith("%") else (number,)
            found = found or any(abs(c - value) < 1e-9 for c in candidates)
        if not found:
            return f"{claim['path']}: the number {value} is not written in its quote"
        if APPROXIMATE.search(quote):
            return f"{claim['path']}: approximate wording cannot give a number"
    return None


def _request(docs: list[Document], previous: str | None, problems: list[str]) -> Request:
    blocks = [text_block("Documents follow.")]
    for doc in docs:
        if doc.image is not None:
            blocks += [text_block(f"[image: {doc.name}]"), image_block(doc)]
        else:
            blocks.append(text_block(f"[document: {doc.name}]\n{doc.text}"))
    if previous is not None:
        listing = "\n".join(f"- {p}" for p in problems)
        blocks.append(text_block(f"Your previous answer:\n{previous}\nFix these and answer again:\n{listing}"))
    return Request(stage="mapping", system=SPEC_GUIDE, content=tuple(blocks), schema=SCHEMA)


def map_spec(documents: list[Document], proposer: Proposer, *, repairs: int = 2) -> MappingResult:
    docs = {d.name: d for d in documents}
    previous: str | None = None
    problems: list[str] = []
    claims: list[dict[str, Any]] = []
    open_questions: list[str] = []
    for attempt in range(repairs + 1):
        response = proposer.propose(_request(documents, previous, problems))
        try:
            data = json.loads(response.text)
            claims, open_questions = list(data["claims"]), list(data["open_questions"])
        except (json.JSONDecodeError, KeyError, TypeError) as error:
            claims, open_questions = [], []
            problems = [f"the answer was not the required JSON ({error})"]
        else:
            problems = [p for c in claims if c["kind"] == "document" and (p := _check(c, docs))]
        if not problems or attempt == repairs:
            break
        previous = response.text

    questions = list(open_questions) + problems
    rows: list[dict[str, Any]] = []
    spec: dict[str, Any] = {}
    for c in claims:
        kind = c["kind"]
        if kind == "document" and any(c["path"] in p for p in problems):
            continue  # reported above as a question
        if kind in ("missing", "ambiguous"):
            questions.append(f"{c['path']}: {kind}. {c['note']}".strip())
        elif kind == "image":
            questions.append(
                f"{c['path']}: read from {c['document']} as {c['value']!r}; confirm it in writing"
            )
        else:
            rows.append({"path": c["path"], "value": c["value"], "kind": kind,
                         "source": c["document"] or "model judgement", "note": c["note"]})
            set_path(spec, c["path"], c["value"])
    spec.setdefault("referee_spec_version", 1)
    spec_text = yaml.safe_dump(spec, sort_keys=False)
    try:
        parse_spec(spec_text, source="mapped spec")
    except (LoadError, SpecError) as error:
        violations = getattr(error, "violations", (str(error),))
        questions += [f"spec: {v}" for v in violations]
    if questions:
        return MappingResult(status="needs_answers", spec_text=None, rows=tuple(rows),
                             questions=tuple(questions))  # fmt: skip
    return MappingResult(status="ok", spec_text=spec_text, rows=tuple(rows), questions=())
```

- [ ] **Step 4:** Run `python -m pytest tests/test_mapping.py -q && ruff check src tests`. Expected: pass. Check `referee.loader.parse_spec` signature with `grep -n "def parse_spec" -A3 ../referee/src/referee/loader.py` first; if its first parameter is not the text, adapt the call and note it.
- [ ] **Step 5: Commit (when authorized)**: `feat(analyst-iv): map documents to a Referee spec`

---

### Task 8: Draft the report and repair it

**Files:**
- Create: `analyst-iv/src/analyst_iv/draft.py`, `analyst-iv/tests/test_draft.py`

**Interfaces:**
- Consumes: `Ledger`; `Sentence`, `Problem`, `verify`, `SECTIONS`, `ACTIONS` (Task 4); `Proposer`, `Request`, `text_block` (Task 6).
- Produces: `DraftResult(kept, dropped, uncovered, repairs_used, model)` where `kept: tuple[Sentence, ...]`, `dropped: tuple[tuple[Sentence, tuple[str, ...]], ...]`, `uncovered: tuple[str, ...]` (blocker rule IDs never mentioned); property `complete` is true when `dropped` and `uncovered` are both empty; `draft_report(ledger, proposer, *, repairs=2) -> DraftResult`.
- Model JSON: `{"sentences": [{"section", "text", "cites", "kind", "test", "action"}]}` with `kind`, `test`, `action` nullable.

- [ ] **Step 1: Failing tests**

```python
# tests/test_draft.py
import json

from analyst_iv.draft import draft_report
from analyst_iv.ledger import Ledger
from analyst_iv.proposers import ReplayProposer


def ledger():
    led = Ledger()
    led.add(key="referee.verdict", label="v", value="invalid", source="r", trust="computed")  # E1
    led.add(key="effect.readable", label="r", value=False, source="r", trust="computed")      # E2
    led.add(key="assigned.control", label="n", value=997, source="r", trust="computed")       # E3
    led.add(key="finding.blocker.RES-001", label="SRM", value="SRM", source="r", trust="computed")  # E4
    return led


def item(text, *cites, section="observations", **extra):
    base = {"section": section, "text": text, "cites": list(cites), "kind": None, "test": None, "action": None}
    return {**base, **extra}


GOOD = [item("RES-001 flags a sample ratio mismatch.", "E4"), item("Control had 997 players.", "E3")]
BAD = item("Control had 998 players.", "E3")


def test_a_clean_first_answer_is_kept_whole():
    result = draft_report(ledger(), ReplayProposer({"draft": [{"sentences": GOOD}]}))
    assert result.complete and len(result.kept) == 2 and result.repairs_used == 0


def test_a_failing_sentence_is_repaired_on_the_second_attempt():
    replay = ReplayProposer({"draft": [{"sentences": [*GOOD, BAD]}, {"sentences": GOOD}]})
    result = draft_report(ledger(), replay)
    assert result.complete and result.repairs_used == 1


def test_when_repairs_run_out_failing_sentences_are_dropped_and_listed():
    replay = ReplayProposer({"draft": [{"sentences": [*GOOD, BAD]}] * 3})
    result = draft_report(ledger(), replay, repairs=2)
    assert not result.complete
    assert [s.text for s in result.kept] == [g["text"] for g in GOOD]
    assert [s.text for s, _ in result.dropped] == [BAD["text"]]
    assert "V2" in result.dropped[0][1][0]


def test_an_unmentioned_blocker_is_reported_not_invented():
    only = [item("Control had 997 players.", "E3")]
    result = draft_report(ledger(), ReplayProposer({"draft": [{"sentences": only}] * 3}), repairs=2)
    assert result.uncovered == ("RES-001",) and not result.complete


def test_unparseable_output_after_all_repairs_is_an_error_not_a_pass():
    import pytest

    from analyst_iv.proposers import ProposerError

    with pytest.raises(ProposerError, match="JSON"):
        draft_report(ledger(), ReplayProposer({"draft": ["not json"] * 3}), repairs=2)
```

- [ ] **Step 2:** Run `python -m pytest tests/test_draft.py -q`. Expected: FAIL.

- [ ] **Step 3: Implement**

```python
# src/analyst_iv/draft.py
"""The model writes the report; verify.py decides what survives."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from analyst_iv.ledger import Ledger
from analyst_iv.proposers import Proposer, ProposerError, Request, text_block
from analyst_iv.verify import ACTIONS, SECTIONS, Sentence, verify

SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "sentences": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "section": {"type": "string", "enum": list(SECTIONS)},
                    "text": {"type": "string"},
                    "cites": {"type": "array", "items": {"type": "string"}},
                    "kind": {"anyOf": [{"type": "string", "enum": ["supported", "hypothesis"]},
                                       {"type": "null"}]},
                    "test": {"anyOf": [{"type": "string"}, {"type": "null"}]},
                    "action": {"anyOf": [{"type": "string", "enum": list(ACTIONS)},
                                         {"type": "null"}]},
                },
                "required": ["section", "text", "cites", "kind", "test", "action"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["sentences"],
    "additionalProperties": False,
}

SYSTEM = """\
You are a mid-senior product analyst writing up an A/B test from an evidence table.
Write sentences for four sections: observations, reasons, conclusions, recommendations.
Rules (code checks every one; a sentence that breaks a rule is removed):
- Every sentence cites evidence ids (E1, E2, ...) and every number in it must equal a cited
  entry. Write ratios as percentages (0.042 as 4.2%); never write a number you cannot cite.
- Mention every blocker finding by its rule id (for example RES-001) in some sentence.
- A reason is 'supported' (cites a computed entry) or 'hypothesis' (set `test` to what would
  test it). Only reasons have a kind. Only recommendations have an action:
  ship, hold, rerun, investigate, fix_tracking. 'ship' needs a valid verdict and a cited
  adjusted p-value below 0.05.
- No causal wording (caused, drove, led to) unless the verdict is not invalid and the effect
  is readable. No approximate wording before a number (about, roughly, ~).
- Numbers that come from images are allowed only in observations, and the sentence must say
  '(from image)'. If the verdict is invalid, report no effect size.
Write plainly, as an analyst would to a product manager."""


@dataclass(frozen=True, kw_only=True)
class DraftResult:
    kept: tuple[Sentence, ...]
    dropped: tuple[tuple[Sentence, tuple[str, ...]], ...]
    uncovered: tuple[str, ...]
    repairs_used: int
    model: str | None

    @property
    def complete(self) -> bool:
        return not self.dropped and not self.uncovered


def _table(ledger: Ledger) -> str:
    lines = ["id | key | label | value | unit | trust"]
    lines += [f"{e.id} | {e.key} | {e.label} | {e.value} | {e.unit} | {e.trust}" for e in ledger]
    return "\n".join(lines)


def _parse(text: str) -> list[Sentence]:
    try:
        rows = json.loads(text)["sentences"]
        return [
            Sentence(section=r["section"], text=r["text"], cites=tuple(r["cites"]),
                     kind=r["kind"], test=r["test"], action=r["action"])
            for r in rows
        ]  # fmt: skip
    except (json.JSONDecodeError, KeyError, TypeError) as error:
        raise ValueError(f"the answer was not the required JSON ({error})") from error


def draft_report(ledger: Ledger, proposer: Proposer, *, repairs: int = 2) -> DraftResult:
    notes = ""
    sentences: list[Sentence] = []
    problems: list = []
    model: str | None = None
    used = 0
    for attempt in range(repairs + 1):
        content = [text_block("Evidence table:\n" + _table(ledger) + notes)]
        response = proposer.propose(
            Request(stage="draft", system=SYSTEM, content=tuple(content), schema=SCHEMA)
        )
        model = response.model
        try:
            sentences = _parse(response.text)
        except ValueError as error:
            if attempt == repairs:
                raise ProposerError(str(error)) from error
            notes = f"\n\nYour last answer was not usable: {error}. Answer again."
            used = attempt + 1
            continue
        problems = verify(sentences, ledger)
        if not problems or attempt == repairs:
            break
        used = attempt + 1
        listing = "\n".join(
            f"- sentence {p.index}: {p.rule} {p.message}" if p.index is not None
            else f"- report: {p.rule} {p.message}" for p in problems
        )
        notes = f"\n\nYour last answer broke these rules; fix them and answer again:\n{listing}"

    failing = {p.index for p in problems if p.index is not None}
    kept = tuple(s for i, s in enumerate(sentences) if i not in failing)
    dropped = tuple(
        (s, tuple(f"{p.rule} {p.message}" for p in problems if p.index == i))
        for i, s in enumerate(sentences) if i in failing
    )  # fmt: skip
    uncovered = tuple(
        p.message.split()[1] for p in problems if p.index is None and p.rule == "V8"
    )
    return DraftResult(kept=kept, dropped=dropped, uncovered=uncovered,
                       repairs_used=used, model=model)  # fmt: skip
```

- [ ] **Step 4:** Run `python -m pytest tests/test_draft.py -q && ruff check src tests`. Expected: pass. (V8 messages read `blocker RES-001 is never mentioned`, so `.split()[1]` is the rule id; the uncovered test pins that format.)
- [ ] **Step 5: Commit (when authorized)**: `feat(analyst-iv): draft and repair loop`

---

### Task 9: Report, pipeline and CLI

**Files:**
- Create: `analyst-iv/src/analyst_iv/report.py`, `analyst-iv/src/analyst_iv/readout.py`, `analyst-iv/src/analyst_iv/cli.py`, `analyst-iv/src/analyst_iv/__main__.py`, `analyst-iv/tests/test_readout.py`

**Interfaces:**
- Consumes: everything above.
- Produces: `report.build_report(*, ledger, draft, mapping_rows, referee_verdict) -> dict`; `report.render_markdown(report) -> str`; `readout.run_readout(*, data_dir, experiment_id, out_dir, proposer, spec_path=None, documents=(), as_of=None) -> ReadoutResult(status, exit_code, report)`; `cli.main(argv) -> int`.
- Status values and exit codes: `ok` 0; `partial` 1 (dropped sentences or an uncovered blocker); `needs_answers` 2 (mapping questions, unreadable input, Referee refused); `error` 3 (model or internal failure).
- Outputs written to `out_dir`: `readout.md`, `readout.json`, and `spec.yaml` when the spec was mapped.

- [ ] **Step 1: Failing end-to-end test.** Offline, on the real Referee fixture, with the draft replay built from the actual ledger so ids are right.

```python
# tests/test_readout.py
import json

from analyst_iv.cli import main
from analyst_iv.ledger import Ledger
from analyst_iv.proposers import ReplayProposer
from analyst_iv.readout import run_readout
from analyst_iv.referee_bridge import ledger_from_report, run_referee

AS_OF = "2026-06-30T00:00:00Z"


def good_draft(fixture_dir, spec_path):
    ledger = Ledger()
    ledger_from_report(run_referee(spec_path, fixture_dir, "hybrid_offer_page", AS_OF), ledger)
    eid = lambda key: ledger.by_key(key)[0].id  # noqa: E731
    row = lambda section, text, key, **x: {  # noqa: E731
        "section": section, "text": text, "cites": [eid(key)],
        "kind": x.get("kind"), "test": x.get("test"), "action": x.get("action"),
    }
    return {"sentences": [
        row("observations", "RES-001 flags a sample ratio mismatch between the arms.",
            "finding.blocker.RES-001"),
        row("observations", "Control was assigned 997 players.", "assigned.control"),
        row("observations", "RES-002 flags fewer players than the registered sample size.",
            "finding.blocker.RES-002"),
        row("reasons", "The arms are not the size the allocation promised.",
            "finding.blocker.RES-001", kind="supported"),
        row("conclusions", "The comparison is invalid, so no effect is reported.",
            "referee.verdict"),
        row("recommendations", "Hold the readout until the assignment counts are explained.",
            "referee.verdict", action="hold"),
    ]}


def test_end_to_end_on_the_planted_fixture(fixture_dir, spec_path, tmp_path):
    result = run_readout(
        data_dir=fixture_dir, experiment_id="hybrid_offer_page", out_dir=tmp_path,
        proposer=ReplayProposer({"draft": [good_draft(fixture_dir, spec_path)]}),
        spec_path=spec_path, as_of=AS_OF,
    )
    assert (result.status, result.exit_code) == ("ok", 0)
    assert "invalid" in (tmp_path / "readout.md").read_text(encoding="utf-8")
    data = json.loads((tmp_path / "readout.json").read_text(encoding="utf-8"))
    assert data["status"] == "ok" and data["referee_verdict"] == "invalid"
    assert {s["section"] for s in data["sentences"]} == {
        "observations", "reasons", "conclusions", "recommendations"}


def test_a_ship_recommendation_against_an_invalid_verdict_is_dropped(fixture_dir, spec_path, tmp_path):
    draft = good_draft(fixture_dir, spec_path)
    draft["sentences"].append({"section": "recommendations", "text": "Ship the variant.",
                               "cites": ["E1"], "kind": None, "test": None, "action": "ship"})
    result = run_readout(
        data_dir=fixture_dir, experiment_id="hybrid_offer_page", out_dir=tmp_path,
        proposer=ReplayProposer({"draft": [draft] * 3}), spec_path=spec_path, as_of=AS_OF,
    )
    assert (result.status, result.exit_code) == ("partial", 1)
    assert result.report["dropped"][0]["text"] == "Ship the variant."


def test_cli_replay_run(fixture_dir, spec_path, tmp_path):
    replay = tmp_path / "replay.json"
    replay.write_text(json.dumps({"draft": [good_draft(fixture_dir, spec_path)]}), encoding="utf-8")
    code = main(["readout", "--data", str(fixture_dir), "--experiment-id", "hybrid_offer_page",
                 "--spec", str(spec_path), "--as-of", AS_OF, "--replay", str(replay),
                 "--out", str(tmp_path / "out")])
    assert code == 0 and (tmp_path / "out" / "readout.md").exists()


def test_referee_refusal_is_exit_two_and_writes_no_report(spec_path, tmp_path):
    result = run_readout(data_dir=tmp_path, experiment_id="x", out_dir=tmp_path / "o",
                         proposer=ReplayProposer({}), spec_path=spec_path)
    assert (result.status, result.exit_code) == ("needs_answers", 2)
    assert not (tmp_path / "o" / "readout.md").exists()
```

- [ ] **Step 2:** Run `python -m pytest tests/test_readout.py -q`. Expected: FAIL.

- [ ] **Step 3: Implement `report.py`**

```python
# src/analyst_iv/report.py
"""The finished readout, as data and as Markdown."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from analyst_iv.draft import DraftResult
from analyst_iv.ledger import Ledger
from analyst_iv.verify import SECTIONS


def build_report(*, ledger: Ledger, draft: DraftResult, mapping_rows: tuple[dict[str, Any], ...],
                 referee_verdict: str) -> dict[str, Any]:  # fmt: skip
    return {
        "status": "ok" if draft.complete else "partial",
        "referee_verdict": referee_verdict,
        "sentences": [asdict(s) for s in draft.kept],
        "dropped": [{**asdict(s), "problems": list(p)} for s, p in draft.dropped],
        "uncovered_blockers": list(draft.uncovered),
        "repairs_used": draft.repairs_used,
        "model": draft.model,
        "mapping": list(mapping_rows),
        "ledger": ledger.rows(),
    }


def render_markdown(report: dict[str, Any]) -> str:
    out = [f"# Experiment readout\n\nReferee verdict: **{report['referee_verdict']}**. "
           f"Status: **{report['status']}**.\n"]  # fmt: skip
    for section in SECTIONS:
        items = [s for s in report["sentences"] if s["section"] == section]
        out.append(f"## {section.capitalize()}\n")
        for s in items:
            tag = ""
            if s["kind"] == "hypothesis":
                tag = f" _(hypothesis; test: {s['test']})_"
            elif s["kind"] == "supported":
                tag = " _(supported)_"
            elif s["action"]:
                tag = f" _(action: {s['action']})_"
            out.append(f"- {s['text']}{tag} [{', '.join(s['cites'])}]")
        out.append("")
    if report["uncovered_blockers"]:
        titles = {r["key"].rsplit(".", 1)[1]: r["value"] for r in report["ledger"]
                  if r["key"].startswith("finding.blocker.")}  # fmt: skip
        out.append("## Referee blockers the text does not cover\n")
        out += [f"- {rule}: {titles.get(rule, '')}" for rule in report["uncovered_blockers"]]
        out.append("")
    if report["dropped"]:
        out.append("## Not supported (removed)\n")
        for d in report["dropped"]:
            out.append(f"- {d['text']} ({'; '.join(d['problems'])})")
        out.append("")
    if report["mapping"]:
        out.append("## Mapping from inputs to the Referee spec\n\n| path | value | kind | source |\n| --- | --- | --- | --- |")
        out += [f"| {m['path']} | {m['value']} | {m['kind']} | {m['source']} |" for m in report["mapping"]]
        out.append("")
    out.append("## Evidence\n\n| id | label | value | unit | trust |\n| --- | --- | --- | --- | --- |")
    out += [f"| {r['id']} | {r['label']} | {r['value']} | {r['unit']} | {r['trust']} |" for r in report["ledger"]]
    return "\n".join(out) + "\n"
```

- [ ] **Step 4: Implement `readout.py`, `cli.py`, `__main__.py`**

```python
# src/analyst_iv/readout.py
"""The pipeline: documents, mapping, Referee, ledger, draft, verify, report."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from analyst_iv.documents import Document
from analyst_iv.draft import draft_report
from analyst_iv.ledger import Ledger
from analyst_iv.mapping import map_spec
from analyst_iv.proposers import Proposer, ProposerError
from analyst_iv.referee_bridge import RefereeRefused, ledger_from_report, run_referee
from analyst_iv.report import build_report, render_markdown

EXIT = {"ok": 0, "partial": 1, "needs_answers": 2, "error": 3}


@dataclass(frozen=True, kw_only=True)
class ReadoutResult:
    status: str
    report: dict[str, Any]

    @property
    def exit_code(self) -> int:
        return EXIT[self.status]


def _stop(status: str, message: str, questions: tuple[str, ...] = ()) -> ReadoutResult:
    return ReadoutResult(status=status, report={"status": status, "message": message,
                                                "questions": list(questions)})  # fmt: skip


def run_readout(*, data_dir: str | Path, experiment_id: str, out_dir: str | Path,
                proposer: Proposer, spec_path: str | Path | None = None,
                documents: tuple[Document, ...] = (), as_of: str | None = None) -> ReadoutResult:  # fmt: skip
    out = Path(out_dir)
    mapping_rows: tuple[dict[str, Any], ...] = ()
    try:
        if spec_path is None:
            if not documents:
                return _stop("needs_answers", "give --spec, or documents to map to a spec")
            mapped = map_spec(list(documents), proposer)
            if mapped.status != "ok" or mapped.spec_text is None:
                return _stop("needs_answers", "the inputs do not settle the spec", mapped.questions)
            out.mkdir(parents=True, exist_ok=True)
            spec_path = out / "spec.yaml"
            spec_path.write_text(mapped.spec_text, encoding="utf-8")
            mapping_rows = mapped.rows
        referee = run_referee(spec_path, data_dir, experiment_id, as_of)
    except RefereeRefused as error:
        return _stop("needs_answers", f"Referee refused the input: {error}")
    except ProposerError as error:
        return _stop("error", str(error))

    ledger = Ledger()
    ledger_from_report(referee, ledger)
    try:
        draft = draft_report(ledger, proposer)
    except ProposerError as error:
        return _stop("error", str(error))
    report = build_report(ledger=ledger, draft=draft, mapping_rows=mapping_rows,
                          referee_verdict=referee["verdict"])  # fmt: skip
    out.mkdir(parents=True, exist_ok=True)
    (out / "readout.md").write_text(render_markdown(report), encoding="utf-8")
    (out / "readout.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return ReadoutResult(status=report["status"], report=report)
```

```python
# src/analyst_iv/cli.py
"""python -m analyst_iv readout --data DIR --experiment-id ID (--spec FILE | --doc FILE ...) --out DIR"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from analyst_iv.documents import ReadError, read_document
from analyst_iv.proposers import AnthropicProposer, ProposerError, ReplayProposer
from analyst_iv.readout import run_readout


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="analyst-iv")
    commands = parser.add_subparsers(dest="command", required=True)
    r = commands.add_parser("readout", help="write a checked readout of one experiment")
    r.add_argument("--data", required=True, help="folder with Referee's three CSV files")
    r.add_argument("--experiment-id", required=True)
    r.add_argument("--spec", help="a Referee spec; without it, --doc files are mapped to one")
    r.add_argument("--doc", action="append", default=[], help="brief, Word file, CSV or image")
    r.add_argument("--as-of", help="when the export was taken (UTC, ISO 8601)")
    r.add_argument("--replay", help="saved model responses; no model is called")
    r.add_argument("--model", default="claude-opus-5-5")
    r.add_argument("--out", required=True)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        documents = tuple(read_document(p) for p in args.doc)
        proposer = (ReplayProposer.from_file(args.replay) if args.replay
                    else AnthropicProposer(model=args.model))  # fmt: skip
    except (ReadError, ProposerError) as error:
        print(f"analyst-iv: error: {error}", file=sys.stderr)
        return 2
    result = run_readout(data_dir=args.data, experiment_id=args.experiment_id, out_dir=args.out,
                         proposer=proposer, spec_path=args.spec, documents=documents,
                         as_of=args.as_of)  # fmt: skip
    if result.exit_code == 0:
        print(f"analyst-iv: ok. Wrote {args.out}/readout.md")
    else:
        print(f"analyst-iv: {result.status}", file=sys.stderr)
        for line in (result.report.get("message"), *result.report.get("questions", ())):
            if line:
                print(f"  - {line}", file=sys.stderr)
        if result.status == "partial":
            print(f"  (the readout was written to {args.out}; read 'Not supported')", file=sys.stderr)
    return result.exit_code
```

```python
# src/analyst_iv/__main__.py
from analyst_iv.cli import main

raise SystemExit(main())
```

- [ ] **Step 5:** Run `python -m pytest -q && ruff check src tests`. Expected: all tests across Tasks 1 to 9 pass, ruff clean. Wrap any line over 100 characters that ruff reports; do not add `noqa` beyond the two in the test helper.
- [ ] **Step 6: Commit (when authorized)**: `feat(analyst-iv): report, pipeline and CLI`

---

### Task 10: README, root README row, live run

**Files:**
- Create: `analyst-iv/README.md`
- Modify: `README.md` (repository root: one table row)

- [ ] **Step 1: Write `analyst-iv/README.md`** with: what it is (two sentences); status ("Slice 1 of 3, tested offline; not yet run against a live model" until Step 3 is done); the pipeline diagram from the spec; install (`python -m pip install -e ../referee -e '.[dev]'`); the offline demo command:

```bash
python -m analyst_iv readout --data ../referee/tests/data/hybrid_offer_page_5000 \
  --experiment-id hybrid_offer_page --spec ../referee/examples/offer-page-results.yaml \
  --as-of 2026-06-30T00:00:00Z --replay examples/replays/offer-page.json --out out/
```

the exit-code table (0 ok, 1 partial, 2 needs answers, 3 error); the V1 to V8 table; the independence rule ("does not depend on `analytics-lab`"); and the limits (slices 2 and 3 not built; the data must be Referee's three-file folder, a single wide CSV is not mapped yet).

- [ ] **Step 2: Create the demo replay.** Generate `analyst-iv/examples/replays/offer-page.json` once from the test helper's `good_draft` (run it in a REPL against the fixture, dump with `json.dumps`), so the demo command above works offline. Run the demo; paste the first 15 lines of `out/readout.md` into the task notes.

- [ ] **Step 3: One live run (needs the user's approval and `ANTHROPIC_API_KEY`).** Ask the user before running. If approved, run the same command without `--replay`, paste the status, the number of sentences kept and dropped and the repairs used into the README under "Live results so far", and change the status line accordingly. If not approved, the README keeps "not yet run against a live model".

- [ ] **Step 4: Root README.** Add one row to the projects table: `analyst-iv/` | one-sentence description | "Slice 1 of 3 built and tested offline" (or the live status).

- [ ] **Step 5: Full gate.** Run from `analyst-iv/`: `python -m pytest -q && ruff check src tests`. Then, per the global contract: run `use the scope-reviewer subagent on the current diff`, fix what it reports, and paste the final test output.

- [ ] **Step 6: Commit (when authorized)**: `docs(analyst-iv): README and root table row`

---

## Self-review against the spec

- **Pipeline** (read, ledger, map, Referee, draft, verify, report): Tasks 3, 2, 7, 5, 8, 4, 9.
- **Report structure and rules V1 to V8:** Task 4 (rules), Task 8 (prompt and schema), Task 9 (rendering).
- **Independence rule and its test:** Task 1; Referee used only through its command and `parse_spec`.
- **Image numbers only as flagged observations (review decision 2):** V3 in Task 4; image claims in mapping become questions (Task 7).
- **CI job (review decision 3):** Task 1.
- **Error handling:** unreadable file (Task 3), mapping gap (Task 7), Referee refusal (Tasks 5, 9), model failure (Tasks 6, 9), repairs exhausted (Task 8).
- **Spec deviations, to confirm with the user:** (1) the orchestration lives in `readout.py`, which the spec's component table did not list; (2) a single wide CSV (one row per player) is not mapped to Referee's three-file contract in this slice; the `--data` folder must already follow `referee/docs/data-contract.md`. Both are stated in the README limits.
- **Types:** `Sentence`, `Problem`, `Ledger.add` keyword names, ledger keys (`referee.verdict`, `effect.readable`, `finding.blocker.<ID>`, `*.adjusted_p_value`) and `Request.stage` values are identical in Tasks 2 to 9.
