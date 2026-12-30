"""The pipeline without a model: what each step is given and what ends a run.

The case's own files are the fixture (tests/case_data.py writes them) and every variant is one
of them edited. The tables, the checks and the arithmetic are tested where they live; here are the
order of the steps (the brief, the header, then what is computed, read by the gates), the files and
flags that give the windows, the runs that stop with questions or with a refusal, a table with
holes, and the limit on the ledger. Nothing here needs a network, a key or a model.
"""

from dataclasses import replace

import pytest

from analyst_iv_diagnose import diagnose
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare, run_diagnosis
from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.parameters import PARAMETERS
from analyst_iv_diagnose.problems import Question
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from analyst_iv_diagnose.report import render_markdown
from tests.case_data import DAY_PAIR_FLAGS, edited, file_set
from tests.word import word

METRIC = "Daily active players"
READ = ("header", "brief", "breakdown")  # the roles that the command has a flag for so far
LIMIT = 400_000
# The keys that a header must give: each is a question when there is no header at all.
NEEDED = ("metric", "definition", "current", "base", "basis", "as_of", "time_zone")


def ask(files, *, current=None, base=None):
    """The request for the files of a set that the command reads."""
    return DiagnoseRequest(
        paths={role: path for role, path in files.items() if role in READ},
        current=current,
        base=base,
        no_model=True,
        max_repairs=DEFAULT_MAX_REPAIRS,
    )


def entry(ledger, kind, **keys):
    """The one entry of a location of the headline metric."""
    (found,) = [e for e in ledger if e.location == make(kind, metric=METRIC, **keys)]
    return found


def movement(ledger):
    return entry(ledger, "movement", win="W1", seg="all", stat="change_pct")


def share(ledger, platform):
    seg = f"platform={platform}"
    return entry(ledger, "split", win="W1", dim="platform", seg=seg, stat="share_of_change")


def lines_without(*prefixes):
    """An edit that removes the lines of a file that start with one of these."""
    return lambda text: "".join(
        line for line in text.splitlines(keepends=True) if not line.startswith(prefixes)
    )


def lines_twice(prefix):
    """An edit that writes every line that starts with this twice."""
    return lambda text: "".join(
        line * 2 if line.startswith(prefix) else line for line in text.splitlines(keepends=True)
    )


# ----------------------------------------------------------------------------- the case


def test_the_case_is_read_in_order_computed_and_gated(monkeypatch):
    seen = []
    compute_gates = diagnose.compute_gates

    def spy(ledger, **keys):
        seen.append(ledger)
        return compute_gates(ledger, **keys)

    monkeypatch.setattr(diagnose, "compute_gates", spy)

    result = run_diagnosis(ask(file_set("A")))
    diagnosis = result.diagnosis
    ledger = diagnosis.ledger

    assert (result.status, result.questions) == ("ok", ())
    assert [record.file for record in diagnosis.records] == [
        "header.md",
        "brief.md",
        "breakdown.csv",
    ]
    # The brief's paragraphs come first, then a parsed entry for each line of the header, and
    # then what is computed.
    assert [(e.file, e.location) for e in ledger.entries[:2]] == [
        ("brief.md", "paragraph 1"),
        ("brief.md", "paragraph 2"),
    ]
    assert [(e.file, e.location) for e in ledger.entries[2:20]] == [
        ("header.md", f"line {number}") for number in range(1, 19)
    ]
    assert movement(ledger).text == "-7.99"
    assert share(ledger, "iOS").text == "107.5"
    assert share(ledger, "Android").withheld  # under the share floor
    # The gates read the ledger as it is printed, with what is under the share floor withheld
    # already (a dimension whose entries a failed check withheld has no blocker of its own); and a
    # brief that no model has read is not a premise.
    (read_by_the_gates,) = seen
    assert share(read_by_the_gates, "Android").withheld
    assert diagnosis.gates.premise_state == "none"
    assert "provide_data" in diagnosis.gates.actions
    assert "fix_tracking" not in diagnosis.gates.actions
    assert (diagnosis.no_model, diagnosis.parameters) == (True, PARAMETERS)


def test_a_run_that_is_not_stopped_holds_every_part_of_prepared():
    prepared = prepare(ask(file_set("A")))

    assert prepared.questions == ()
    assert prepared.computed is not None
    assert prepared.checks and prepared.checks == prepared.computed.checks
    assert None not in (prepared.header, prepared.windows, prepared.breakdown, prepared.gates)


@pytest.mark.parametrize(
    ("edit", "blocker"),
    [
        pytest.param(
            lines_without("2026-10-10,"),
            "- check_failed: the check missing or duplicate rows failed: no rows for 2026-10-10,"
            " between the first period 2026-08-24 and the last 2026-11-29."
            " Clears with: the corrected input.",
            id="a-day-with-no-rows",
        ),
        pytest.param(
            lines_twice("2026-11-25,iOS,US,"),
            "- check_failed: the check missing or duplicate rows failed: 2026-11-25"
            " platform=iOS;country=US is repeated at row 468 (first at row 467)."
            " Clears with: the corrected input.",
            id="a-repeated-row",
        ),
        pytest.param(
            lines_without("2026-11-20,Android,ROW,"),
            "- check_failed: the check missing or duplicate rows failed: 2026-11-20 has no row"
            " for platform=Android;country=ROW. Clears with: the corrected input.",
            id="a-cell-missing-for-a-day",
        ),
        pytest.param(
            lines_without("2026-11-28,", "2026-11-29,"),
            "- check_failed: the check missing or duplicate rows failed: 2 missing or duplicate"
            " rows; first: no rows for 2026-11-28, which the current window"
            " 2026-11-23..2026-11-29 holds, after the last period 2026-11-27."
            " Clears with: the corrected input.",
            id="a-table-that-ends-inside-the-current-window",
        ),
        pytest.param(
            lambda text: "".join(
                line for line in text.splitlines(keepends=True) if not line < "2026-11-19"
            ),
            "- check_failed: the check missing or duplicate rows failed: 3 missing or duplicate"
            " rows; first: no rows for 2026-11-16, which the base window"
            " 2026-11-16..2026-11-22 holds, before the first period 2026-11-19."
            " Clears with: the corrected input.",
            id="a-table-that-starts-inside-the-base-window",
        ),
    ],
)
def test_a_table_with_holes_is_a_result_with_its_figures_withheld(tmp_path, edit, blocker):
    files = edited(file_set("A"), "breakdown", edit, tmp_path)

    result = run_diagnosis(ask(files))

    diagnosis = result.diagnosis
    assert (result.status, result.questions) == ("ok", ())
    assert "fix_tracking" in diagnosis.gates.actions
    assert blocker in render_markdown(diagnosis).splitlines()
    assert movement(diagnosis.ledger).withheld
    assert share(diagnosis.ledger, "iOS").withheld


def test_the_flags_give_the_windows_when_the_header_gives_none():
    result = run_diagnosis(ask(file_set("day_pair"), **DAY_PAIR_FLAGS))

    assert result.status == "ok"
    assert movement(result.diagnosis.ledger).text == "-13.27"


def test_a_header_may_lead_the_brief(tmp_path):
    files = file_set("A")
    header = files["header"].read_text()
    # A line of the brief's body that looks like a header line is not one.
    led = edited(
        files, "brief", lambda text: f"{header}\n{text}\nNote: not a header line\n", tmp_path
    )
    paths = {role: path for role, path in led.items() if role != "header"}

    by_brief = prepare(ask(paths))

    assert by_brief.questions == ()
    assert by_brief.header == replace(prepare(ask(files)).header, source="brief.md (leading lines)")


def test_a_header_and_a_breakdown_alone_make_a_run_with_no_brief_and_no_model():
    """What the first command reads when it is given those two files and no `--no-model`."""
    files = {role: path for role, path in file_set("A").items() if role != "brief"}

    diagnosis = run_diagnosis(replace(ask(files), no_model=False)).diagnosis

    assert (diagnosis.gates.premise_state, diagnosis.no_model) == ("no brief", True)


# ----------------------------------------------------------------------------- what stops a run


def eight_days(text):
    """The case's header with a current window of 2026-11-23..2026-11-30."""
    return text.replace("11-29\n", "11-30\n", 1)


def a_header_edited(edit, *, leaving_out=(), **flags):
    """The request for the case with its header edited, and perhaps a file left out of it."""

    def build(folder):
        files = edited(file_set("A"), "header", edit, folder)
        return ask({role: path for role, path in files.items() if role not in leaving_out}, **flags)

    return build


def neither_header_nor_brief(folder):
    return ask({"breakdown": file_set("A")["breakdown"]})


BRIEF = ["brief.md"] * 2  # the case's brief is two paragraphs


@pytest.mark.parametrize(
    ("build", "asked", "known"),
    [
        pytest.param(
            a_header_edited(lambda text: text, current="2026-11-30..2026-12-06"),
            [("ambiguous", "--current")],
            BRIEF + ["header.md"] * 18,
            id="a-flag-and-the-header-disagree",
        ),
        pytest.param(
            a_header_edited(eight_days, leaving_out=("breakdown",)),
            [("data", "header.current")],  # the questions come before the refusal of the roles
            BRIEF + ["header.md"] * 18,
            id="no-breakdown-and-a-window-of-eight-days",
        ),
        pytest.param(
            neither_header_nor_brief,
            [("missing", f"header.{key}") for key in NEEDED],
            [],
            id="neither-header-nor-brief",
        ),
    ],
)
def test_a_run_that_needs_answers_stops_before_it_computes(tmp_path, build, asked, known):
    result = run_diagnosis(build(tmp_path))

    diagnosis = result.diagnosis
    assert result.status == "needs_answers"
    assert [(q.kind, q.path) for q in result.questions] == asked
    assert diagnosis.questions == result.questions
    assert (diagnosis.computed, diagnosis.gates) == (None, None)
    # What is known is the brief's paragraphs and the lines of the header, and nothing computed.
    assert [e.file for e in diagnosis.ledger] == known
    assert diagnosis.parameters == PARAMETERS


def test_a_header_with_no_aggregation_asks_for_it(tmp_path):
    files = edited(file_set("A"), "header", lines_without("aggregation:"), tmp_path)

    prepared = prepare(ask(files))

    assert prepared.questions == (
        Question(
            kind="missing",
            path="header.aggregation",
            text="the header has no aggregation; give how a window's value is made from the table"
            " (sum, mean or as_given)",
        ),
    )
    assert prepared.header is not None
    assert prepared.windows is not None and prepared.breakdown is not None
    assert (prepared.computed, prepared.gates) == (None, None)


def with_headline(text):
    """The case's header, for a retention headline."""
    return "headline: retention\n" + text.replace(
        "metric: Daily active players", "metric: D1 retention of installs"
    )


@pytest.mark.parametrize(
    ("edit", "dropped", "message"),
    [
        pytest.param(
            lambda text: text,
            "breakdown",
            "a breakdown is needed: pass --breakdown FILE"
            " (or set headline: retention in the header and pass --retention FILE)",
            id="no-breakdown",
        ),
        pytest.param(
            with_headline,
            None,
            "a breakdown is not read when the headline is retention; leave out --breakdown",
            id="a-breakdown-for-a-retention-headline",
        ),
        pytest.param(
            with_headline,
            "breakdown",
            "headline: retention needs --retention FILE",
            id="no-retention-table",
        ),
        pytest.param(
            lambda text: text.replace("aggregation: mean", "aggregation: as_given"),
            None,
            "aggregation as_given reads one period of the table,"
            " and 2026-11-16..2026-11-22 is not one day",
            id="a-week-from-a-table-of-days",
        ),
    ],
)
def test_a_file_that_does_not_fit_the_header_is_refused(tmp_path, edit, dropped, message):
    files = edited(file_set("A"), "header", edit, tmp_path)

    with pytest.raises(InputError) as refused:
        prepare(ask({role: path for role, path in files.items() if role != dropped}))

    assert str(refused.value) == message


# ----------------------------------------------------------------------------- the limit


@pytest.mark.parametrize(
    ("over", "stops"),
    [pytest.param(0, False, id="at-the-limit"), pytest.param(1, True, id="one-over")],
)
def test_a_ledger_over_400000_characters_stops_with_a_question(tmp_path, over, stops):
    def padded(characters):
        """The case with this many characters added to the last paragraph of the brief."""
        folder = tmp_path / str(characters)
        folder.mkdir()
        brief = edited(
            file_set("A"), "brief", lambda text: text.rstrip("\n") + "x" * characters, folder
        )
        return prepare(ask(brief))

    plain = len(padded(0).ledger.render())

    prepared = padded(LIMIT + over - plain)

    if not stops:
        assert prepared.questions == ()
        assert len(prepared.ledger.render()) == LIMIT
        return
    (question,) = prepared.questions
    assert (question.kind, question.path) == ("data", "ledger")
    assert (prepared.computed, prepared.gates) == (None, None)
    assert len(prepared.ledger) == 20  # the two paragraphs and the 18 lines of the header
    # The largest part is the brief, which holds the padding: the characters of its two lines.
    brief = sum(len(line) for line in prepared.ledger.render().split("\n")[:2])
    assert question.text.startswith(
        "the ledger renders to 400,001 characters and the limit is 400,000;"
        f" collapse the largest parts: brief.md ({brief:,} characters), "
    )


# ----------------------------------------------------------------------------- the final text


def test_a_final_text_that_leaves_out_a_blocker_line_is_a_bug(monkeypatch):
    monkeypatch.setattr(diagnose, "render_markdown", lambda diagnosis: "# no blocker lines\n")

    with pytest.raises(RuntimeError, match="leaves out"):
        run_diagnosis(ask(file_set("A")))


def test_what_a_word_brief_shows_as_a_picture_is_a_note_of_the_run(tmp_path):
    (tmp_path / "brief.docx").write_bytes(word("DAU fell 8% week over week.", pictures=1))
    files = {**file_set("A"), "brief": tmp_path / "brief.docx"}

    diagnosis = run_diagnosis(ask(files)).diagnosis

    assert diagnosis.notes == ("brief.docx: 1 picture(s) not read",)
