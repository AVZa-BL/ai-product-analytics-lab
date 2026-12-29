"""The harness of the rules' rows: an example record becomes a typed sentence, a fixture is built
by name, the checks that exist are run, and a row is judged.

The rows of the rules are in tests/data/rules and are run by test_rules.py; these tests are of
the harness itself, so that a row cannot pass because nothing ran or fail because it was typed
wrongly. They use the first Pass row of the evidence rows (D1) as a sentence to change.
"""

from __future__ import annotations

from typing import Any

import pytest

from analyst_iv_diagnose.ledger import Fact, build_ledger
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.problems import Problem
from analyst_iv_diagnose.repair import AnswerError
from tests import recipes, rules_harness
from tests.rules_harness import checks, fixture, id_of, load_rows, refusal, run, typed

# A named row: a rule file added later may sort before evidence.json.
ROW = load_rows()["evidence:1:D1-pass"]
MOVEMENT = ROW["cites"][0]
BRIEF = "paragraph 2"
PREMISE = make("premise", stat="size_agrees")


def test_a_value_outside_the_closed_sets_of_the_run_is_an_error_not_a_pass() -> None:
    with pytest.raises(AnswerError, match="segment must be one of"):
        typed({**ROW, "segment": "platform=Windows"})


def test_a_row_is_typed_with_its_expect_and_an_action_that_the_gates_do_not_allow() -> None:
    expect = {**dict.fromkeys(("metric", "segment", "relation", "within_days"), "none")}
    expect |= {"share_percent": "10", "duration_weeks": "2"}
    row = {**ROW, "section": "recommendations", "kind": "hypothesis", "action": "monitor"}

    sentence = typed({**row, "expect": expect}).sentences[-1]

    assert "monitor" not in fixture("case").closed.actions  # the case is beyond all earlier changes
    assert (sentence.action, sentence.expect.share_percent) == ("monitor", "10")


def test_a_cite_is_the_location_of_an_entry_and_becomes_its_id() -> None:
    ledger = fixture("case").ledger
    places = [MOVEMENT, BRIEF, PREMISE]

    cited = typed({**ROW, "cites": places}).sentences[-1].cites

    assert [ledger.get(cite).location for cite in cited] == places
    assert ledger.get(cited[1]).file == "brief.md"
    assert ledger.get(cited[2]).text.startswith("yes")  # the brief's quotes were accepted
    with pytest.raises(LookupError, match="0 entries"):
        id_of(ledger, "relation|nothing like it")
    twins = build_ledger(
        Fact(label="", text="a", file=f"{n}.md", location="paragraph 1", trust="parsed")
        for n in "ab"
    )
    with pytest.raises(LookupError, match="2 entries"):
        id_of(twins, "paragraph 1")


def test_context_sentences_come_before_the_row_and_a_dropped_one_is_left_out() -> None:
    acquisition = ["investigate", "acquisition", "read_source acquisition_calendar", "platform=iOS"]
    row = {**ROW, "others": [MOVEMENT], "prior": [acquisition, [*acquisition, "dropped"]]}

    report = typed(row)

    assert [(s.section, s.action) for s in report.sentences] == [
        ("what_moved", None),
        ("recommendations", "investigate"),
        ("what_moved", None),
    ]
    assert report.sentences[0].cites == report.sentences[2].cites


def test_a_recipe_puts_replaces_and_removes_and_an_empty_remove_is_an_error() -> None:
    case, short = fixture("case").ledger, fixture("short").ledger
    n = make("range", metric=recipes.METRIC, win="W1", seg="all", stat="n")
    new = recipes.Put(location='check|name="made_up"|stat="state"', text="passed")
    counts = recipes.Where(families=("range",), seg="all", stats=("n", "p_min"))
    recipe = recipes.LedgerRecipe(put=(new,), remove=(recipes.Where(families=("looks",)), counts))

    cut = recipes.apply(case, recipe, windows=fixture("case").windows)

    changed = [(a.location, b.text, b.value) for a, b in zip(case, short, strict=True) if a != b]
    ranged = [c for c in changed if not c[0].startswith("gate|")]
    assert [e.id for e in short] == [e.id for e in case]  # a put replaces in place
    assert ranged == [
        (n, "4", 4.0),
        (n.replace('stat="n"', 'stat="p_min"'), "0.2000", 0.2),
    ]
    assert len(changed) > len(ranged)  # the gates are read again, and their entries say so
    looks = sum(e.location.startswith("looks|") for e in case)
    ranges = sum(
        e.location.startswith("range|")
        and 'seg="all"' in e.location
        and e.location.endswith(('stat="n"', 'stat="p_min"'))
        for e in case
    )
    assert looks > 0 and ranges > 0 and len(cut) == len(case) - looks - ranges + 1
    assert (cut.entries[-1].location, cut.entries[-1].trust) == (new.location, "computed")
    assert [e.id for e in cut] == [f"E{k}" for k in range(1, len(cut) + 1)]
    with pytest.raises(recipes.RecipeError, match="holds no such entry"):
        recipes.apply(
            case,
            recipes.LedgerRecipe(remove=(recipes.Where(seg="nowhere"),)),
            windows=fixture("case").windows,
        )


def test_a_ledger_recipe_can_name_the_headline_that_the_gates_read_it_under() -> None:
    made = fixture("ratio")

    assert made.header.headline == "retention"
    assert {gate.state for gate in made.gates.events} == {
        "closed: relations are computed for additive headlines"
    }


@pytest.mark.parametrize(
    ("recipe", "location", "text"),
    [
        pytest.param(
            "tier",
            make(
                "split",
                metric=recipes.METRIC,
                win="W1",
                dim="tier",
                seg="tier=2",
                stat="own_change_pct",
            ),
            "-3.10",
            id="tier",
        ),
        pytest.param(
            "partial_failed",
            make("check", name="partial_window", stat="state"),
            "failed",
            id="partial_failed",
        ),
    ],
)
def test_a_data_recipe_changes_the_files_and_the_run_shows_it(
    recipe: str, location: str, text: str
) -> None:
    ledger = fixture(recipe).ledger

    (entry,) = [e for e in ledger if e.location == location]

    assert entry.text.startswith(text)


def test_only_the_check_modules_that_exist_are_found() -> None:
    assert [name for name, _ in checks(("evidence", "not_written_yet"))] == ["evidence"]


def test_run_binds_a_check_by_the_names_of_its_arguments_and_keeps_the_rows_own_problems(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: dict[str, Any] = {}

    def check_made_up(report: Any, gates: Any) -> tuple[Problem, ...]:
        seen["gates"] = gates
        return tuple(Problem(code="X", where=s.id, message=s.id) for s in report.sentences)

    monkeypatch.setattr(rules_harness, "checks", lambda: [("made_up", check_made_up)])

    problems = run({**ROW, "others": [MOVEMENT]})  # two sentences: S1 is context, S2 the row's

    assert [p.message for p in problems] == ["S2"]
    assert seen["gates"] is fixture("case").gates


@pytest.mark.parametrize(
    ("row", "problems", "met"),
    [
        pytest.param({"ok": True, "why": ""}, [], True, id="a-pass-with-no-problem"),
        pytest.param({"ok": True, "why": ""}, [("D1", "x")], False, id="a-pass-with-a-problem"),
        pytest.param(
            {"ok": False, "why": "D1 x y"}, [("D1", "x y z")], True, id="a-fail-by-its-phrase"
        ),
        pytest.param({"ok": False, "why": "D1 x y"}, [], False, id="a-fail-with-no-problem"),
        pytest.param(
            {"ok": False, "why": "D1 x y"},
            [("D2", "D1 x y")],
            False,
            id="the-phrase-of-another-code",
        ),
        pytest.param(
            {"ok": False, "why": "D1 x y"},
            [("D12", "x y")],
            False,
            id="a-code-that-only-starts-alike",
        ),
        pytest.param(
            {"ok": False, "why": "D1 x y"},
            [("D2", "q"), ("D1", "x y")],
            True,
            id="one-of-two-problems",
        ),
    ],
)
def test_a_row_is_met_by_the_whole_code_and_the_start_of_the_message(
    row: dict[str, Any], problems: list[tuple[str, str]], met: bool
) -> None:
    found = [Problem(code=code, where="S1", message=message) for code, message in problems]

    assert (refusal(row, found) is None) is met
