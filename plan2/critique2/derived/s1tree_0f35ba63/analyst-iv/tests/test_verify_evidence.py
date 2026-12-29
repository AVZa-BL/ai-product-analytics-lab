"""V1, V3 and V4: does a sentence rest on evidence that exists, may be cited and fits its kind?

The sentences are built by hand, not parsed (the parser has its own tests), so that each rule is
one row; the ledger is small and hand-made. A problem line is what the repair loop sends back to
the model, so its code and place are asserted exactly and its words by the entry they name.
"""

from __future__ import annotations

from typing import Any

import pytest

from analyst_iv.computed import computed_facts
from analyst_iv.draft import DraftReport, Sentence
from analyst_iv.ledger import Fact, Ledger, build_ledger
from analyst_iv.verify_evidence import check_evidence
from tests.clean_export import COVARIATE
from tests.referee_runs import clean_run, clean_spec


def effect_fact(arm: int, kind: str, field: str, value: float) -> Fact:
    """A figure of Referee's effect table, as the ledger of a real run holds it."""
    return Fact(
        label=f"arm {arm}: {field.rpartition('.')[2]}, {kind}",
        text=str(value),
        file="Referee results review",
        location=f"effect.arms[{arm}].{field}",
        trust="computed",
        value=value,
    )


# E1 a count cell, E2 a paragraph, E3 a computed entry, E4 and E6 figures read from an image,
# E5 a figure the sender printed in a table (the improvement column). E7 to E10 are figures of
# Referee's effect table for the first arm (a difference and a p value, as the unadjusted estimate
# and as the one adjusted for a covariate); E11 and E12 are the same two unadjusted figures for a
# second arm, which has no adjusted estimate. E13 to E16 stand at places written like the table's
# (a picture's region, a header) next to an entry that has the other place of a pair: what a
# sender or a model wrote is no figure of the effect table, whatever its place says.
LEDGER = build_ledger(
    [
        Fact(
            label="units, control",
            text="24310",
            file="offer-summary.csv",
            location="B2 (row 2, column 'units')",
            trust="parsed",
            value=24310.0,
        ),
        Fact(
            label="",
            text="A success is a player who bought within 7 days.",
            file="brief.md",
            location="paragraph 2",
            trust="parsed",
        ),
        Fact(
            label="sample ratio check: p value",
            text="0.467335",
            file="Referee statistics (recomputed)",
            location="statistics.srm.p_value",
            trust="computed",
            value=0.467335,
        ),
        Fact(
            label="Conversion rate (control)",
            text="4.60%",
            file="board.png",
            location="top-right card",
            trust="read-from-image",
            value=4.6,
            unit="percent",
        ),
        Fact(
            label="improvement",
            text="9.4%",
            file="offer-summary.csv",
            location="D2 (row 2, column 'improvement')",
            trust="parsed",
            value=9.4,
            unit="percent",
        ),
        Fact(
            label="Conversion rate (treatment)",
            text="5.00%",
            file="board.png",
            location="top-left card",
            trust="read-from-image",
            value=5.0,
            unit="percent",
        ),
        *[
            effect_fact(arm, kind, field, value)
            for arm, kind, field, value in (
                (0, "unadjusted", "difference", 0.11),
                (0, "CUPED-adjusted", "adjusted.difference", 0.12),
                (0, "unadjusted", "p_value", 0.0004),
                (0, "CUPED-adjusted", "adjusted.p_value", 0.001),
                (1, "unadjusted", "difference", 0.02),
                (1, "unadjusted", "p_value", 0.2),
            )
        ],
        Fact(
            label="Difference",
            text="11 pp",
            file="board.png",
            location="effect.arms[2].difference",
            trust="read-from-image",
            value=11.0,
            unit="pp",
        ),
        effect_fact(2, "CUPED-adjusted", "adjusted.difference", 0.12),
        effect_fact(3, "unadjusted", "difference", 0.11),
        Fact(
            label="Difference",
            text="12",
            file="brief.md",
            location="effect.arms[3].adjusted.difference",
            trust="parsed",
            value=12.0,
        ),
    ]
)


def sentence(**fields: Any) -> Sentence:
    """An honest observation of the count cell, with the fields given changed."""
    base: dict[str, Any] = {
        "id": "S1",
        "section": "observations",
        "text": "Control had 24310 units.",
        "cites": ("E1",),
        "from_image": False,
        "label": None,
        "test": None,
        "claim": "descriptive",
        "action": None,
    }
    return Sentence(**{**base, **fields})


def lines(*sentences: Sentence, rule: str | None = None, ledger: Ledger = LEDGER) -> list[str]:
    """The problem lines (what the model is sent) for these sentences, of one rule or of all."""
    problems = check_evidence(DraftReport(sentences=sentences), ledger)
    return [problem.line() for problem in problems if rule in (None, problem.code)]


def assert_lines(found: list[str], code: str, where: str, fragments: list[str]) -> None:
    """One line for each fragment, in order, each with the code and the place of its sentence."""
    assert len(found) == len(fragments), found
    for line, fragment in zip(found, fragments, strict=True):
        assert line.startswith(f"[{code}] {where}: ")
        assert fragment in line


# What V1 says of an unadjusted figure that is cited without the adjusted one: ids, no numbers.
UNADJUSTED = (
    "{} is Referee's unadjusted figure and a covariate was applied, so the registered estimate is "
    "the adjusted one: cite {} as well"
)
# Ways to write the id E7 that a reader reads as it, but not as the plain id: the ledger has an E7,
# so a text that writes one of them points at it (and `e2e`, `e99` and the like point at nothing).
WRITTEN_E7 = [
    ("lower-case", "e7"),
    ("full-width", "\uff25\uff17"),
    ("with-a-full-width-digit", "E\uff17"),
    ("with-a-greek-capital-epsilon", "\u03957"),
    ("with-a-cyrillic-capital-ie", "\u04157"),
    ("with-a-subscript-digit", "E\u2087"),
    ("with-a-superscript-digit", "E\u2077"),
    ("with-an-arabic-indic-digit", "E\u0667"),
    ("in-mathematical-bold", "\U0001d404" + "7"),
]
V1 = [
    pytest.param({"cites": ("E99",)}, ["E99 is not in the ledger"], id="unknown-id"),
    pytest.param(
        {"cites": ("e3", "E03", "E 3")},
        ["'e3' is not a ledger id", "'E03' is not a ledger id", "'E 3' is not a ledger id"],
        id="malformed-ids",
    ),
    pytest.param(
        {"text": "Control had 24310 units (E1, E99).", "cites": ("E1",)},
        ["E99 is written in the text but is not in cites"],
        id="id-in-the-text-not-in-the-ledger",
    ),
    pytest.param(
        {"text": "Control had 24310 units (E99, E99, E99).", "cites": ("E1",)},
        ["E99 is written in the text but is not in cites"],
        id="an-id-written-three-times-in-the-text-is-said-once",
    ),
    pytest.param(
        {"text": "Variant_E2 and the E2x arm had 24310 units."},
        [],
        id="an-id-shaped-part-of-a-word-is-not-an-id",
    ),
    pytest.param(
        {"text": "Control had 24310 units (E5).", "cites": ("E1", "E2", "E3", "E5")},
        [],
        id="an-id-written-in-the-text-is-cited-whatever-its-place-in-the-list",
    ),
    pytest.param(
        {"text": "Control had 24310 units (E6).", "cites": ("E1", "E2", "E3", "E5")},
        ["E6 is written in the text but is not in cites; cite it or remove it"],
        id="an-id-written-in-the-text-and-not-among-four-cites",
    ),
    *[
        pytest.param(
            {"text": f"Control had 24310 units ({form}).", "cites": ("E1",)},
            ["E7 is written in the text but is not in cites; cite it or remove it"],
            id=f"the-id-written-{how}-is-read-as-the-id",
        )
        for how, form in WRITTEN_E7
    ],
    *[
        pytest.param(
            {"text": f"Control had 24310 units ({form}).", "cites": ("E1", "E7")},
            [UNADJUSTED.format("E7", "E8")],
            id=f"the-id-written-{how}-and-cited-is-no-more-than-cited",
        )
        for how, form in WRITTEN_E7[:2]
    ],
    pytest.param(
        {
            "section": "reasons",
            "label": "hypothesis",
            "test": "Compare the corrected p value E7 by segment.",
            "cites": ("E3",),
        },
        ["E7 is written in the test but is not in cites; cite it or remove it"],
        id="an-id-written-in-the-test-of-a-hypothesis",
    ),
    pytest.param(
        {
            "section": "reasons",
            "label": "hypothesis",
            "test": "Compare the corrected p value Ε7 by segment.",
            "cites": ("E3",),
        },
        ["E7 is written in the test but is not in cites; cite it or remove it"],
        id="an-id-written-with-a-look-alike-in-the-test-of-a-hypothesis",
    ),
    pytest.param(
        {"text": "The e2e test and the e99 arm had 24310 units."},
        [],
        id="a-token-that-is-no-id-of-the-ledger-is-prose",
    ),
    pytest.param({"cites": ("E7",)}, [UNADJUSTED.format("E7", "E8")], id="the-difference-alone"),
    pytest.param({"cites": ("E9",)}, [UNADJUSTED.format("E9", "E10")], id="the-p-value-alone"),
    pytest.param(
        {"section": "conclusions", "cites": ("E7",)},
        [UNADJUSTED.format("E7", "E8")],
        id="a-conclusion-is-asked-too",
    ),
    pytest.param(
        {"section": "recommendations", "cites": ("E7",)},
        [UNADJUSTED.format("E7", "E8")],
        id="a-recommendation-is-asked-too",
    ),
    pytest.param({"cites": ("E7", "E8")}, [], id="the-difference-with-its-adjusted-twin"),
    pytest.param({"cites": ("E8",)}, [], id="the-adjusted-difference-alone"),
    pytest.param(
        {"cites": ("E11",)}, [], id="an-unadjusted-figure-of-an-arm-that-has-no-adjusted-one"
    ),
    pytest.param(
        {"section": "reasons", "cites": ("E7",), "label": "supported"},
        [],
        id="a-reason-is-not-asked",
    ),
    # A report prints the entry of every cite, so a list of cites is as long a report as the model
    # likes unless V1 stops it: each entry once, and a few entries to a sentence.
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
        ["cites repeats E99; list each entry once", "E99 is not in the ledger"],
        id="a-loop-of-the-same-cite-is-said-once",
    ),
    pytest.param(
        {"cites": ("E7", "E7")},
        ["cites repeats E7; list each entry once", UNADJUSTED.format("E7", "E8")],
        id="a-repeated-unadjusted-figure-is-asked-for-its-twin-once",
    ),
    pytest.param(
        {"cites": tuple(f"E{n}" for n in range(1, 13))}, [], id="twelve-entries-are-allowed"
    ),
    pytest.param(
        {"cites": tuple(f"E{n}" for n in range(1, 14))},
        ["the sentence cites 13 entries; at most 12 are allowed"],
        id="thirteen-entries-are-one-too-many-and-say-nothing-else",
    ),
]


@pytest.mark.parametrize(("fields", "fragments"), V1)
def test_V1_a_cite_must_exist_and_every_sentence_must_cite(
    fields: dict[str, Any], fragments: list[str]
) -> None:
    assert_lines(lines(sentence(**fields), rule="V1"), "V1", "S1", fragments)


def test_V1_finds_the_adjusted_twin_of_every_unadjusted_figure_of_a_real_run() -> None:
    spec = clean_spec()
    spec["design"]["pre_period_covariate"] = COVARIATE
    ledger = build_ledger(computed_facts(clean_run(spec, covariate_shift=0.0)))
    where = {entry.location: entry.id for entry in ledger}

    for field in (
        "difference",
        "ci_low",
        "ci_high",
        "relative_difference",
        "p_value",
        "adjusted_p_value",
    ):
        plain, adjusted = (
            where[f"effect.arms[0].{field}"],
            where[f"effect.arms[0].adjusted.{field}"],
        )

        found = lines(sentence(cites=(plain,)), rule="V1", ledger=ledger)

        assert found == [f"[V1] S1: {UNADJUSTED.format(plain, adjusted)}"]


WITHHELD = [
    pytest.param(
        ["E5", "E6"],  # the sender's table cell and a figure read from an image
        ("E1", "E5", "E6"),
        "{id} is withheld: the sample ratio check failed, so the table's own figures and figures "
        "read from an image are not cited; cite a count cell, a computed entry or a paragraph",
        id="the-senders-own-figures-after-a-failed-sample-ratio-check",
    ),
    pytest.param(
        ["E8", "E10"],  # the adjusted difference and p value that Referee says not to read
        ("E7", "E8", "E10"),
        "{id} is withheld: Referee says not to read this adjusted estimate, because the covariate "
        "differs between the arms; cite the unadjusted figure of the arm",
        id="an-adjusted-estimate-that-referee-says-not-to-read",
    ),
]


@pytest.mark.parametrize(("withheld", "cites", "reason"), WITHHELD)
def test_V1_refuses_a_cite_of_a_withheld_entry_and_says_why_without_the_figure(
    withheld: list[str], cites: tuple[str, ...], reason: str
) -> None:
    kept = LEDGER.withhold(withheld)
    cited = sentence(text="The page shows 5.00% and the table 9.4%.", cites=cites, from_image=True)

    found = lines(cited, rule="V1", ledger=kept)

    assert found == [f"[V1] S1: {reason.format(id=entry)}" for entry in withheld]
    assert not any(figure in line for line in found for figure in ("9.4", "5.00", "0.12", "0.001"))
    assert lines(cited, rule="V1") == []  # the ledger that was not withheld has no problem


def test_V1_asks_for_no_adjusted_twin_that_is_withheld() -> None:
    # Referee says not to read the adjusted estimate: the unadjusted figures are the ones to quote.
    kept = LEDGER.withhold(["E8", "E10"])

    assert lines(sentence(cites=("E7", "E9")), rule="V1", ledger=kept) == []
    assert lines(sentence(cites=("E7", "E9")), rule="V1") != []  # it is asked for otherwise


def test_V1_reads_the_place_of_a_computed_entry_only() -> None:
    # An entry that a picture or a header put at a place written like the effect table's has no
    # adjusted twin to ask for, and an entry that is the twin only by its place is none.
    assert lines(sentence(cites=("E13",), from_image=True), rule="V1") == []
    assert lines(sentence(cites=("E15",)), rule="V1") == []


def test_V1_lists_the_repeated_ids_of_a_sentence_like_the_words_of_every_other_rule() -> None:
    cites = tuple(f"E{n}" for n in range(1000, 6000)) * 2  # 5,000 unknown ids, each repeated

    found = lines(sentence(cites=cites), rule="V1")

    assert len(found) == 2 and found[1].startswith("[V1] S1: the sentence cites 5000 entries")
    assert found[0].startswith("[V1] S1: cites repeats E1000, E1001, E1002, ")
    assert "E1019 and 4980 more" in found[0] and "E1020" not in found[0]
    assert len(found[0]) < 300


@pytest.mark.parametrize(("repeated", "said"), [(20, "E1019"), (21, "E1019 and 1 more")])
def test_V1_counts_the_repeated_ids_it_left_out_only_when_it_did_leave_some_out(
    repeated: int, said: str
) -> None:
    # A list of cites that repeats this many entries: at most 20 are listed, and then how many more.
    cites = tuple(f"E{n}" for n in range(1000, 1000 + repeated)) * 2

    found = lines(sentence(cites=cites), rule="V1")

    assert found[0].endswith(f"{said}; list each entry once")


V3 = [
    pytest.param(
        {"cites": ("E4",)}, ["must set from_image to true"], id="image-observation-not-flagged"
    ),
    pytest.param(
        {"cites": ("E1",), "from_image": True},
        ["from_image is true but no cited entry was read from an image"],
        id="the-flag-without-an-image-cite",
    ),
    pytest.param(
        {"section": "reasons", "cites": ("E4",), "from_image": True},
        ["E4 was read from an image, so it can be cited only in an observation"],
        id="image-cite-in-reasons",
    ),
    pytest.param(
        {"section": "recommendations", "cites": ("E4",), "from_image": True},
        ["E4 was read from an image, so it can be cited only in an observation"],
        id="image-cite-in-recommendations",
    ),
    pytest.param(
        {"section": "conclusions", "cites": ("E1", "E4"), "from_image": True},
        ["E4 was read from an image, so it can be cited only in an observation"],
        id="image-and-parsed-in-a-conclusion",
    ),
    pytest.param(
        {"section": "conclusions", "cites": ("E4",) * 500, "from_image": True},
        ["E4 was read from an image, so it can be cited only in an observation"],
        id="the-same-image-cite-repeated-is-said-once",
    ),
]


@pytest.mark.parametrize(("fields", "fragments"), V3)
def test_V3_an_image_entry_is_cited_only_by_a_flagged_observation(
    fields: dict[str, Any], fragments: list[str]
) -> None:
    assert_lines(lines(sentence(**fields), rule="V3"), "V3", "S1", fragments)


REASON = {"section": "reasons", "cites": ("E3",)}
V4 = [
    pytest.param(
        {**REASON, "label": "supported", "cites": ("E1", "E3")},
        [],
        id="supported-with-a-computed-and-a-parsed-cite",
    ),
    pytest.param(
        {**REASON, "label": "supported", "cites": ("E1",)},
        ["a supported reason must cite at least one computed entry"],
        id="supported-without-a-computed-cite",
    ),
    pytest.param(
        {**REASON, "label": "hypothesis", "test": "Rerun it."},
        ["a hypothesis must say what would test it, in at least 3 words"],
        id="hypothesis-with-a-test-of-two-words",
    ),
    pytest.param(
        {**REASON, "label": "hypothesis", "test": "Rerun by segment"},
        [],
        id="hypothesis-with-a-test-of-three-words",
    ),
]


@pytest.mark.parametrize(("fields", "fragments"), V4)
def test_V4_a_reason_is_labelled_and_a_supported_one_cites_a_computed_entry(
    fields: dict[str, Any], fragments: list[str]
) -> None:
    assert_lines(lines(sentence(**fields), rule="V4"), "V4", "S1", fragments)


def test_every_rule_runs_on_every_sentence_and_the_problems_come_in_sentence_order() -> None:
    # S1 has three faults, one of each rule: an id written in the text and not cited (V1), an image
    # cite in a reason (V3), and a reason with no label (V4). S2 cites nothing (V1).
    three = sentence(
        section="reasons", text="Control had 24310 units (E1).", cites=("E4",), from_image=False
    )
    nothing = sentence(id="S2", cites=())

    found = check_evidence(DraftReport(sentences=(three, nothing)), LEDGER)

    assert [(problem.code, problem.where) for problem in found] == [
        ("V1", "S1"),
        ("V3", "S1"),
        ("V4", "S1"),
        ("V1", "S2"),
    ]
    # The repair loop sends back only what the model can fix, and each of these it can.
    assert all(problem.repairable for problem in found)


def test_honest_sentences_of_every_kind_pass() -> None:
    report = DraftReport(
        sentences=(
            sentence(id="S1", text="Control had 24310 units (E1, E3).", cites=("E1", "E3")),
            sentence(id="S2", cites=("E4",), from_image=True),
            sentence(id="S3", section="reasons", label="supported", cites=("E3",)),
            sentence(
                id="S4",
                section="reasons",
                label="hypothesis",
                test="Compare the arm settings logged at assignment.",
                cites=("E2",),
            ),
            sentence(id="S5", section="conclusions", cites=("E3",)),
            sentence(id="S6", section="recommendations", action="hold", cites=("E3",)),
        )
    )

    assert check_evidence(report, LEDGER) == ()


@pytest.mark.parametrize(("written", "lines_said"), [(19, 19), (20, 20), (21, 21), (40, 21)])
def test_V1_says_how_many_it_left_out_only_when_it_did_leave_some_out(
    written: int, lines_said: int
) -> None:
    # A text that writes ids it does not cite: at most 20 lines are said, and then one that counts
    # the rest.
    text = "Control had 24310 units " + " ".join(f"(E{n})" for n in range(100, 100 + written))

    found = lines(sentence(text=text, cites=("E1",)), rule="V1")

    assert len(found) == lines_said
    assert found[-1].endswith("more (not listed; mend the ones above first)") is (written > 20)
