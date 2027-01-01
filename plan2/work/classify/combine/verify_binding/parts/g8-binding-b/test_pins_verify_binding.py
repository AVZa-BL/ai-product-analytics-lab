"""Pins of check_binding that the rest of the suite left unpinned: the reversal form of D10, the
definition entry of D19, the windows, segments and installs statement that the frames of D13 read,
the text of the D13 lines that go back to the model, the quotation of a brief paragraph and the
line that counts the problems beyond the cap.
"""

from __future__ import annotations

from typing import Any

import pytest

from analyst_iv_diagnose import verify_binding
from analyst_iv_diagnose.draft import DraftReport, Sentence, more_lines
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.verify_binding import check_binding
from tests.recipes import LEDGER, LedgerRecipe, Put, apply
from tests.rules_harness import fixture, run, typed
from tests.test_event_frames import (
    FILTER,
    IOS,
    LAG,
    STATEMENT,
    binding,
    filter_frame,
    refused,
    sentence,
)
from tests.test_event_frames import ledger as frames_ledger
from tests.test_retention_words import CONTRAST, met, unmet
from tests.test_verify_binding import EVENT5, MOVE, ledger, lines, put, split

D1 = "D1 retention of installs"
D7 = "D7 retention of installs"
REVERSAL = met("D10-reversal")
# The statement of the whole (the `all` series): the relation of ev5 is held for iOS and `all` only.
TOTAL = STATEMENT.replace("iOS installs fell 49.40%", "All installs fell 31.48%")


def cited(stat: str, seg: str = "all") -> str:
    """The cite of the reversal sentence that is this statistic (of this segment)."""
    return next(c for c in REVERSAL["cites"] if f'stat="{stat}"' in c and f'seg="{seg}"' in c)


def bound(text: str, cites: list[str], *, extra: tuple[Any, ...] = (), **fields: Any) -> list[str]:
    """The problem lines of one sentence about the headline; a cite is a location of the ledger or,
    when it is none, an id as written, and `extra` entries are put into the ledger."""
    case = fixture("case")
    entries = apply(ledger("rich"), LedgerRecipe(put=extra), windows=case.windows)
    ids = {entry.location: entry.id for entry in entries}
    base: dict[str, Any] = {
        "id": "S1",
        "section": "where",
        "kind": "describes",
        "metric": "Daily active players",
        "windows": "W1",
        "segment": None,
        "event": None,
        "age": None,
        "cause_kind": None,
        "predicts": None,
        "check": None,
        "expect": None,
        "action": None,
    }
    one = Sentence(**{**base, **fields}, text=text, cites=tuple(ids.get(c, c) for c in cites))
    found = check_binding(DraftReport(sentences=(one,)), entries, case.closed)
    return [f"{problem.code} {problem.message}" for problem in found]


# --- D10: the reversal form --------------------------------------------------------------------


def test_the_effects_of_the_reversal_form_are_those_of_the_split_of_its_reversal_entry(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    effects = {
        stat: make("split", metric=D1, win="W1", dim="country", seg="all", age="1", stat=stat)
        for stat in ("mix_effect_pp", "rate_effect_pp")
    }
    puts = tuple(Put(location=at, text="0.010000", value=0.01) for at in effects.values())
    monkeypatch.setitem(LEDGER, "country_effects", LedgerRecipe(put=puts))
    own = [
        c for c in REVERSAL["cites"] if c not in (cited("mix_effect_pp"), cited("rate_effect_pp"))
    ]

    # the effects of the country split beside the reversal entry of the platform split
    found = unmet(
        REVERSAL,
        fixture="country_effects",
        cites=[*own, *effects.values()],
        ok=False,
        why="D10 reversal form",
    )

    assert found is None


def test_a_rate_term_of_zero_is_no_contradiction_of_the_word_rose_of_the_reversal_form(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    terms = (cited("rate_term_pp", "platform=iOS"), cited("rate_term_pp", "platform=Android"))
    zeros = tuple(Put(location=at, text="0.000000", value=0.0) for at in terms)
    monkeypatch.setitem(LEDGER, "terms_of_zero", LedgerRecipe(put=zeros))
    row = {**REVERSAL, "fixture": "terms_of_zero"}

    # D6 reads a zero against both words; the reversal form of D10 refuses only a term that is
    # of the other sign
    found = [f"{problem.code} {problem.message}" for problem in run(row)]

    assert "rose in both" in row["text"]
    assert [line for line in found if line.startswith("D10 reversal form")] == []


# --- D19: the definition entry and the metrics that the ledger defines -------------------------


def test_a_retention_sentence_cites_the_definition_entry_and_no_other_of_the_retention() -> None:
    row = met("D19-binding")
    cohort = make("retention", metric=D1, win="W1", seg="all", age="1", stat="cohort_size_current")
    cites = [c for c in row["cites"] if 'stat="definition"' not in c] + [cohort]

    found = unmet(row, cites=cites, ok=False, why="D19 the definition entry is not cited")

    assert found is None


@pytest.mark.parametrize(
    ("kept", "said"),
    [
        pytest.param(("definition",), True, id="a-metric-with-a-definition-entry"),
        pytest.param(("newcombe_low", "newcombe_high"), False, id="a-metric-with-none"),
    ],
)
def test_a_retention_metric_is_one_the_ledger_defines_by_a_definition_entry(
    kept: tuple[str, ...], said: bool
) -> None:
    """D19 reads a sentence about D7 and its age only when the ledger holds D7's definition."""

    def entry(stat: str) -> Any:
        return put(make("retention", metric=D7, win="W1", age="7", seg="all", stat=stat), "x")

    found = bound("x", [MOVE], extra=tuple(entry(stat) for stat in kept), metric=D7, age=7)

    assert any(line.startswith("D19") for line in found) is said


# --- D13: the window, the series and the statement that a frame reads --------------------------


@pytest.mark.parametrize(
    ("text", "cites", "what"),
    [
        ("iOS 3.4 precedes the onset of iOS by 4 days.", LAG, "the lag"),
        (f"iOS 3.4 {filter_frame()}.", FILTER, "the events within L days before the onset"),
    ],
    ids=["the lag of a relation", "the counts of the candidates"],
)
def test_a_frame_reads_the_entries_of_the_window_that_its_sentence_declares(
    text: str, cites: list[str], what: str
) -> None:
    # the relations and the candidates are written for W1 only, so a sentence of W0 reads none
    found = binding(text, cites, windows="W0")

    assert refused(found, f"D13 frame slot: {what} has no entry")


@pytest.mark.parametrize(
    ("text", "cites", "fields"),
    [
        pytest.param(
            f"iOS 3.4 {filter_frame()}.", FILTER, {}, id="the-filter-of-an-event-sentence"
        ),
        pytest.param(
            f"{STATEMENT}.",
            [],
            {"event": None, "kind": "describes", "section": "where"},
            id="a-statement-of-no-event",
        ),
    ],
)
def test_a_sentence_that_declares_no_window_reads_its_installs_statement_in_w1(
    text: str, cites: list[str], fields: dict[str, Any]
) -> None:
    assert binding(text, cites, windows=None, **fields) == []


@pytest.mark.parametrize("kind", ["coincides", "describes"])
def test_the_installs_clause_of_an_event_sentence_is_read_in_the_series_of_its_frames(
    kind: str,
) -> None:
    """A segment with no relation of the event reads the `all` series, in the filter only."""
    text = f"iOS 3.4 {filter_frame(installs=TOTAL)}."

    assert binding(text, cites=FILTER, kind=kind, segment="platform=Android") == []


def test_the_contrast_frame_reads_the_contrast_of_the_event_for_a_sentence_of_no_segment() -> None:
    row = {**CONTRAST, "segment": "none"}
    held = fixture(row["fixture"])

    found = check_binding(typed(row), held.ledger, held.closed)

    assert [p for p in found if p.code == "D13"] == []


# --- D13: the slots that the frames read -------------------------------------------------------


def test_the_date_of_an_f6_frame_is_the_date_of_the_event() -> None:
    found = binding("iOS 3.4 is dated 2026-11-20, 2 days after the onset of iOS.", lag=-2)

    assert refused(found, "D13 frame slot: the date is 2026-11-20")


def test_an_installs_statement_whose_first_day_the_ledger_withholds_is_refused() -> None:
    held = frames_ledger()
    first_day = f'seg="{IOS}"|stat="first_day_below_base"'
    held = held.withhold(e.id for e in held if e.location.endswith(first_day))
    report = DraftReport(sentences=(sentence(f"iOS 3.4 {filter_frame()}.", FILTER, held),))

    found = check_binding(report, held, fixture("case").closed)

    assert refused(
        [f"{p.code} {p.message}" for p in found], "D13 frame slot: the first day has no entry"
    )


# --- D13: the lines that go back to the model --------------------------------------------------


def test_an_unrecognised_installs_clause_is_told_the_three_shapes_that_can_be_written() -> None:
    found = binding(f"iOS 3.4 {filter_frame(installs='the installs were fine')}.", cites=FILTER)

    (line,) = [line for line in found if line.startswith("D13 installs clause")]
    for shape in (
        "installs fell <x>%",
        "`the daily installs of the scope were not read`",
        "`the installs of the scope were not read`",
    ):
        assert shape in line


def test_an_apposition_that_no_comma_closes_is_read_to_the_last_of_its_words() -> None:
    """With no second comma the apposition runs to the end, and its last word is read whole."""
    found = binding("iOS 3.4, a release.", cites=FILTER)

    assert refused(found, "D13 frame:")
    assert not refused(found, "D13 frame apposition")


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("iOS 3.4.", "no frame at all of D13"),
        ("iOS 3.4 is dated 2026-11-19 and fell.", "no frame of D13 stands at `fell`"),
        ("iOS 3.4 is dated 2026-11-19,", "`,` follows a frame"),
    ],
    ids=["nothing after the name", "a word that is no frame", "a join that ends the sentence"],
)
def test_the_refusal_of_a_frame_says_what_stands_where_the_frame_fails(
    text: str, said: str
) -> None:
    """Which of the D13 frame lines the model is given, and the text that it quotes."""
    (line,) = [line for line in binding(text) if line.startswith("D13 frame:")]

    assert said in line


# --- the cap on the lines of a sentence and the quotation of a brief paragraph -----------------


def test_the_line_that_counts_the_rest_says_how_many_and_has_the_code_of_the_first_left_out(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Six lines (four D5, then two D19) with room for four: the fifth is counted, as a D19."""
    cites = [MOVE, split(IOS, "own_change_pct")]
    fields = {"section": "what_moved", "metric": D1, "age": 1, "segment": "all"}
    whole = lines("x", cites, **fields)
    monkeypatch.setattr(verify_binding, "MAX_PROBLEM_LINES", 4)

    found = lines("x", cites, **fields)

    assert [line.split(" ")[0] for line in whole] == ["D5"] * 4 + ["D19"] * 2
    assert found == [*whole[:4], f"D19 {more_lines(2)}"]


@pytest.mark.parametrize(
    ("text", "cites", "names_event"),
    [
        pytest.param(
            'The log says "iOS 3.4: new tutorial and SDK update".',
            [EVENT5],
            True,
            id="a-quotation-of-a-cited-event-is-checked-like-any-text",
        ),
        pytest.param("x", ["E999"], False, id="a-cite-the-ledger-lacks-is-for-the-evidence-check"),
    ],
)
def test_only_a_cited_brief_paragraph_lends_its_words_to_a_quotation(
    text: str, cites: list[str], names_event: bool
) -> None:
    """A quotation of another cited entry is read as text; an id the ledger lacks is no crash."""
    found = bound(text, cites)

    assert any(line.startswith("D5 text names an event") for line in found) is names_event
