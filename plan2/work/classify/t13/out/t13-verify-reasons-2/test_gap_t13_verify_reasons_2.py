"""Gap tests for verify_reasons (D16 conditions 5 and 6, the installs clause of an action): which
clause of the installs the ledger allows for the scope of the event, what a rival that fits is
told to write, which clause states the installs, which clause says what could not be checked,
and that the first clause of a free-text action counts for none of them.
"""

from __future__ import annotations

from dataclasses import replace

import pytest

from analyst_iv_diagnose.verify_reasons import check_reasons
from tests import recipes
from tests.recipes import LedgerRecipe, Where
from tests.rules_harness import fixture, typed
from tests.test_reasons_step5 import FREE, HOLDOUT, REASONS, judged

# A typed run_check of the `weekcohorts` ledger (no day of the installs is read), which says that
# the daily installs of the scope were not read.
ROW = next(
    row
    for row in REASONS
    if row["id"] == "D16-installs" and row["ok"] and row["kind"] == "hypothesis"
)
DAILY = "the daily installs of the scope were not read"
NONE = "the installs of the scope were not read"
ANDROID = (
    "Android installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 "
    "days, first on 2026-11-23"
)
TYPED = "typed test"
WRITE_STATEMENT = "installs statement: a rival fits, so write `iOS installs ...`"
WRITE_DAILY = f"installs statement: a rival fits, so write `{DAILY}`"
# The days of the installs of iOS, the scope, are not read; those of the other segments are.
LEDGERS = {
    "ios_weeks_only": LedgerRecipe(
        remove=(
            Where(
                families=("installs",),
                seg="platform=iOS",
                stats=("first_day_below_base", "days_below_base"),
            ),
        )
    )
}


@pytest.mark.parametrize(
    ("ledger", "clause", "problems"),
    [
        pytest.param("case", DAILY, [TYPED, WRITE_STATEMENT], id="days-below-read"),
        pytest.param("rise", DAILY, [TYPED, WRITE_STATEMENT], id="days-above-read"),
        pytest.param("ios_weeks_only", DAILY, [], id="the-days-of-another-segment-are-not-read"),
        pytest.param("weekcohorts", NONE, [TYPED, WRITE_DAILY], id="only-the-weeks-read"),
        pytest.param("case", "iOS installs were fine", [TYPED, WRITE_STATEMENT], id="not-whole"),
        pytest.param("case", ANDROID, [TYPED, WRITE_STATEMENT], id="of-another-segment"),
    ],
)
def test_a_rival_that_fits_is_told_the_installs_clause_that_the_ledger_allows_for_the_scope(
    monkeypatch: pytest.MonkeyPatch, ledger: str, clause: str, problems: list[str]
) -> None:
    """The not-read clause stands only where the scope's own ledger allows it, else the rival's
    action is told to write the clause that the ledger does allow."""
    for name, recipe in LEDGERS.items():
        monkeypatch.setitem(recipes.LEDGER, name, recipe)
    made = fixture(ledger)
    report = typed({**ROW, "fixture": ledger, "text": ROW["text"].replace(DAILY, clause)})

    found = check_reasons(report, made.ledger, made.closed, made.gates)

    said = [p.message for p in found if p.code == "D16" and p.where == report.sentences[-1].id]
    assert [m if m.startswith("installs statement") else m.split(":")[0] for m in said] == problems


def test_the_first_clause_of_a_free_text_action_states_nothing_that_a_later_clause_must() -> None:
    """An event that the log calls `log` lets the first clause be `the log may be incomplete`, and
    it still does not say it for condition 5."""
    made = fixture("noretention")
    gates = replace(
        made.gates,
        events=tuple(
            replace(gate, name="log") if gate.ev == "ev5" else gate for gate in made.gates.events
        ),
    )
    later = FREE["text"].partition("; ")[2].replace("; the log may be incomplete", "")
    report = typed({**FREE, "text": f"the log may be incomplete; {later}"})

    found = check_reasons(report, made.ledger, made.closed, gates)

    said = [p.message for p in found if p.message.startswith("condition 5")]
    assert said == ["condition 5: say that the log may be incomplete"]


def test_a_phrase_of_what_was_not_checked_is_named_in_its_own_clause_and_not_in_another() -> None:
    """`partial window` said in a clause of its own is not named as not checked."""
    elsewhere = (
        HOLDOUT["text"]
        .replace("partial window, ", "")
        .replace(
            "; the log may be incomplete;",
            "; the log may be incomplete; partial window was logged;",
        )
    )
    assert "partial window" in elsewhere

    assert judged(HOLDOUT, {"text": elsewhere}, "D16 condition 6") is None
