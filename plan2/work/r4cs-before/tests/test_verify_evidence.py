"""D1: does a sentence rest on evidence that exists, may be cited and stays within its cap?

The sentences are built by hand, not parsed (the parser has its own tests), so that each rule is
one row; the ledger is small and hand-made. A problem line is what the repair loop sends back to
the model, so its code and place are asserted exactly and its words by the phrase that starts
them: the phrase is what a row of the rules asserts.
"""

from __future__ import annotations

from typing import Any

import pytest

from analyst_iv_diagnose.draft import DraftReport, Sentence
from analyst_iv_diagnose.ledger import Fact, Ledger, build_ledger
from analyst_iv_diagnose.verify_evidence import check_evidence

# E1 to E17: figures of a table, each written three times over (E5 is 555), so that a message
# that printed the figure of a withheld entry would show it.
LEDGER = build_ledger(
    Fact(
        label=f"fact {n}",
        text=str(n) * 3,
        file="table.csv",
        location=f"B{n}",
        trust="parsed",
        value=float(str(n) * 3),
    )
    for n in range(1, 18)
)


def sentence(**fields: Any) -> Sentence:
    """An honest sentence about the first entry, with the fields given changed."""
    base: dict[str, Any] = {
        "id": "S1",
        "section": "what_moved",
        "text": "Control had 111 units.",
        "cites": ("E1",),
        "kind": "describes",
        "metric": None,
        "windows": None,
        "segment": None,
        "event": None,
        "age": None,
        "cause_kind": None,
        "predicts": None,
        "check": None,
        "expect": None,
        "action": None,
    }
    return Sentence(**{**base, **fields})


def lines(*sentences: Sentence, ledger: Ledger = LEDGER) -> list[str]:
    """The problem lines (what the model is sent) for these sentences."""
    problems = check_evidence(DraftReport(sentences=sentences), ledger)
    return [problem.line() for problem in problems]


def assert_lines(found: list[str], fragments: list[str], where: str = "S1") -> None:
    """One line for each fragment, in order, each with the code and the place of its sentence;
    the first fragment starts the message."""
    assert len(found) == len(fragments), found
    for line, fragment in zip(found, fragments, strict=True):
        assert line.startswith(f"[D1] {where}: {fragment}"), line


# Ways to write the id E7 that a reader reads as it, but not as the plain id: the ledger has an E7,
# so a text that writes one of them points at it (and `e2e`, `e99` and the like point at nothing).
WRITTEN_E7 = [
    ("lower-case", "e7"),
    ("full-width", "\uff25\uff17"),
    ("with-a-greek-capital-epsilon", "\u03957"),
    ("with-a-cyrillic-capital-ie", "\u04157"),
    ("with-an-arabic-indic-digit", "E\u0667"),
]
NOT_CITED = "id not in cites: {} is written in the text but is not in cites; cite it or remove it"
D1 = [
    pytest.param(
        {"cites": ()}, ["cites nothing: every sentence cites at least one entry"], id="no-cite"
    ),
    pytest.param(
        {"cites": ("E99",)}, ["cite not in the ledger: E99 is not in the ledger"], id="unknown-id"
    ),
    pytest.param(
        {"cites": ("e3", "E03", "E 3")},
        [
            "cite not in the ledger: 'e3' is not a ledger id",
            "cite not in the ledger: 'E03' is not a ledger id",
            "cite not in the ledger: 'E 3' is not a ledger id",
        ],
        id="malformed-ids",
    ),
    pytest.param(
        {"text": "Control had 111 units (E1, E99).", "cites": ("E1",)},
        [NOT_CITED.format("E99")],
        id="id-in-the-text-not-in-the-ledger",
    ),
    pytest.param(
        {"text": "Control had 111 units (E99, E99, E99).", "cites": ("E1",)},
        [NOT_CITED.format("E99")],
        id="an-id-written-three-times-in-the-text-is-said-once",
    ),
    pytest.param(
        {"text": "Variant_E2 and the E2x arm had 111 units."},
        [],
        id="an-id-shaped-part-of-a-word-is-not-an-id",
    ),
    pytest.param(
        {"text": "Control had 111 units (E5).", "cites": ("E1", "E2", "E3", "E5")},
        [],
        id="an-id-written-in-the-text-is-cited-whatever-its-place-in-the-list",
    ),
    pytest.param(
        {"text": "Control had 111 units (E6).", "cites": ("E1", "E2", "E3", "E5")},
        [NOT_CITED.format("E6")],
        id="an-id-written-in-the-text-and-not-among-four-cites",
    ),
    *[
        pytest.param(
            {"text": f"Control had 111 units ({form}).", "cites": ("E1",)},
            [NOT_CITED.format("E7")],
            id=f"the-id-written-{how}-is-read-as-the-id",
        )
        for how, form in WRITTEN_E7
    ],
    pytest.param(
        {"text": "The e2e test and the e99 arm had 111 units."},
        [],
        id="a-token-that-is-no-id-of-the-ledger-is-prose",
    ),
    # A report prints the entry of every cite, so a list of cites is as long a report as the model
    # likes unless D1 stops it: each entry once, and a few entries to a sentence.
    pytest.param(
        {"cites": ("E1", "E1")}, ["cites repeats E1; list each entry once"], id="a-cite-twice"
    ),
    pytest.param(
        {"cites": ("E1", "E3", "E1", "E3", "E3")},
        ["cites repeats E1, E3; list each entry once"],
        id="two-entries-repeated-are-named-once-each",
    ),
    pytest.param(
        {"cites": ("E99",) * 2000},
        ["cites repeats E99; list each entry once", "cite not in the ledger: E99 is not in"],
        id="a-loop-of-the-same-cite-is-said-once",
    ),
    pytest.param(
        {"cites": tuple(f"E{n}" for n in range(1, 17))}, [], id="sixteen-entries-are-allowed"
    ),
    pytest.param(
        {"cites": tuple(f"E{n}" for n in range(1, 18))},
        ["too many cites: the sentence cites 17 entries; at most 16 are allowed"],
        id="seventeen-entries-are-one-too-many-and-say-nothing-else",
    ),
]


@pytest.mark.parametrize(("fields", "fragments"), D1)
def test_D1_a_cite_must_exist_and_every_sentence_must_cite(
    fields: dict[str, Any], fragments: list[str]
) -> None:
    assert_lines(lines(sentence(**fields)), fragments)


# The cap of a text is that of the sentence it belongs to: 400, 500 for a coincides sentence (of
# any frame), 650 for the two product actions.
CAPS = [
    pytest.param({}, 400, id="a-describing-sentence"),
    pytest.param({"kind": "coincides"}, 500, id="a-coincides-sentence"),
    pytest.param(
        {"section": "recommendations", "kind": "acts", "action": "product_action"},
        650,
        id="a-product-action",
    ),
    pytest.param(
        {"section": "recommendations", "kind": "hypothesis", "action": "run_check"},
        650,
        id="a-typed-run-check",
    ),
    pytest.param(
        {"section": "recommendations", "kind": "hypothesis", "action": "investigate"},
        400,
        id="an-action-that-is-no-product-action",
    ),
]


@pytest.mark.parametrize(("fields", "cap"), CAPS)
def test_D1_the_text_is_at_most_the_cap_of_its_sentence(fields: dict[str, Any], cap: int) -> None:
    assert lines(sentence(text="x" * cap, **fields)) == []

    over = lines(sentence(text="x" * (cap + 1), **fields))

    assert_lines(
        over, [f"text over the cap: the text is {cap + 1} characters; at most {cap} are allowed"]
    )


CONCLUSIONS = (
    "conclusions cite: {} is cited by no sentence of what_moved, range, where or coincides"
)
SECTIONS_OF_THE_BODY = ("what_moved", "range", "where", "coincides")


@pytest.mark.parametrize(
    ("section", "allowed"),
    [
        *[pytest.param(section, True, id=section) for section in SECTIONS_OF_THE_BODY],
        *[
            pytest.param(section, False, id=section)
            for section in ("premise", "reasons", "recommendations")
        ],
    ],
)
def test_D1_a_conclusion_cites_only_what_a_sentence_of_the_body_cites(
    section: str, allowed: bool
) -> None:
    other = sentence(id="S1", section=section, cites=("E3",))
    conclusion = sentence(id="S2", section="conclusions", cites=("E3",))

    found = lines(other, conclusion)

    assert_lines(found, [] if allowed else [CONCLUSIONS.format("E3")], where="S2")


def test_D1_a_conclusion_is_asked_for_the_cites_that_no_body_sentence_has_and_for_no_other() -> (
    None
):
    body = sentence(id="S1", section="where", cites=("E3", "E4"))
    conclusion = sentence(id="S2", section="conclusions", cites=("E3", "E5", "E6", "E99"))

    found = lines(body, conclusion)

    # E99 is not in the ledger: that is said once, as a cite that does not exist.
    assert_lines(
        found,
        [
            "cite not in the ledger: E99 is not in the ledger",
            CONCLUSIONS.format("E5"),
            CONCLUSIONS.format("E6"),
        ],
        where="S2",
    )


def test_D1_refuses_a_cite_of_a_withheld_entry_and_says_why_without_the_figure() -> None:
    kept = LEDGER.withhold(["E5"])
    cited = sentence(text="The table shows 111 and 555.", cites=("E1", "E5"))

    found = lines(cited, ledger=kept)

    assert_lines(found, ["cite withheld: E5 is withheld: a failed data check or a share under"])
    assert "555" not in found[0]
    assert lines(cited) == []  # the ledger that was not withheld has no problem


def test_D1_lists_the_repeated_ids_of_a_sentence_like_the_words_of_every_other_rule() -> None:
    cites = tuple(f"E{n}" for n in range(1000, 6000)) * 2  # 5,000 unknown ids, each repeated

    found = lines(sentence(cites=cites))

    assert len(found) == 2 and found[1].startswith(
        "[D1] S1: too many cites: the sentence cites 5000"
    )
    assert found[0].startswith("[D1] S1: cites repeats E1000, E1001, E1002, ")
    assert "E1019 and 4980 more" in found[0] and "E1020" not in found[0]
    assert len(found[0]) < 300


@pytest.mark.parametrize(("repeated", "said"), [(20, "E1019"), (21, "E1019 and 1 more")])
def test_D1_counts_the_repeated_ids_it_left_out_only_when_it_did_leave_some_out(
    repeated: int, said: str
) -> None:
    # A list of cites that repeats this many entries: at most 20 are listed, and then how many more.
    cites = tuple(f"E{n}" for n in range(1000, 1000 + repeated)) * 2

    found = lines(sentence(cites=cites))

    assert found[0].endswith(f"{said}; list each entry once")


def test_every_fault_is_said_and_the_problems_come_in_sentence_order() -> None:
    # S1 has three faults, one of each part: a cite that is not in the ledger, a text that is too
    # long, and a conclusion that restates what nothing cites. S2 cites nothing.
    faulty = sentence(section="conclusions", text="x" * 401, cites=("E4", "E99"))
    nothing = sentence(id="S2", cites=())

    found = check_evidence(DraftReport(sentences=(faulty, nothing)), LEDGER)

    assert [(p.code, p.where, p.message.partition(":")[0]) for p in found] == [
        ("D1", "S1", "cite not in the ledger"),
        ("D1", "S1", "text over the cap"),
        ("D1", "S1", "conclusions cite"),
        ("D1", "S2", "cites nothing"),
    ]
    # The repair loop sends back only what the model can fix, and each of these it can.
    assert all(problem.repairable for problem in found)


def test_honest_sentences_of_every_section_pass() -> None:
    report = DraftReport(
        sentences=(
            sentence(id="S1", section="premise", cites=("E2",)),
            sentence(id="S2", text="Control had 111 units (E1, E3).", cites=("E1", "E3")),
            sentence(id="S3", section="range", cites=("E4",)),
            sentence(id="S4", section="where", cites=("E5",)),
            sentence(id="S5", section="coincides", kind="coincides", text="x" * 500, cites=("E6",)),
            sentence(id="S6", section="reasons", kind="hypothesis", cites=("E7",)),
            sentence(id="S7", section="conclusions", cites=("E3", "E5", "E6")),
            sentence(
                id="S8",
                section="recommendations",
                kind="acts",
                text="x" * 650,
                action="product_action",
                cites=("E8",),
            ),
        )
    )

    assert check_evidence(report, LEDGER) == ()


@pytest.mark.parametrize(("written", "lines_said"), [(20, 20), (40, 21)])
def test_D1_says_how_many_it_left_out_only_when_it_did_leave_some_out(
    written: int, lines_said: int
) -> None:
    # A text that writes ids it does not cite: at most 20 lines are said, and then one that counts
    # the rest.
    text = "Control had 111 units " + " ".join(f"(E{n})" for n in range(100, 100 + written))

    found = lines(sentence(text=text, cites=("E1",)))

    assert len(found) == lines_said
    assert found[-1].endswith("more (not listed; mend the ones above first)") is (written > 20)
