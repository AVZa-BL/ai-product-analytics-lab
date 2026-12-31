"""Gaps in the tests of check_binding (tests/test_verify_binding.py): the line that counts the
rest, what counts as a brief paragraph, and which retention metric the ledger defines."""

from __future__ import annotations

from typing import Any

import pytest

from analyst_iv_diagnose import verify_binding
from analyst_iv_diagnose.draft import DraftReport, Sentence
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.verify_binding import check_binding
from tests.recipes import LedgerRecipe, apply
from tests.rules_harness import fixture
from tests.test_verify_binding import D1, EVENT5, IOS, MOVE, ledger, lines, put, split

D7 = "D7 retention of installs"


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
    sentence = Sentence(**{**base, **fields}, text=text, cites=tuple(ids.get(c, c) for c in cites))
    found = check_binding(DraftReport(sentences=(sentence,)), entries, case.closed)
    return [f"{problem.code} {problem.message}" for problem in found]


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
    assert found == [*whole[:4], "D19 and 2 more (not listed; mend the ones above first)"]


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
