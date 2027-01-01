"""Behaviour of check_figures that the rest of the suite left unpinned: how a direction word reads a
figure under 1, what is taken out of a sentence before its figures are read (event names, entry
names, quotations), and what the D2 and D3 lines count about the parts they leave out."""

from __future__ import annotations

import re

import pytest

from analyst_iv_diagnose.ledger import Fact, Ledger, build_ledger
from tests.test_verify_figures import (
    DAU,
    FAMILIES,
    FIGURE,
    LEDGER,
    assert_lines,
    family,
    lines,
    parsed,
    sentence,
)

LEFT, RIGHT = "\N{LEFT DOUBLE QUOTATION MARK}", "\N{RIGHT DOUBLE QUOTATION MARK}"


def split(text: str, value: float, seg: str, dim: str = "platform") -> Fact:
    """The change of the metric's segment as a `split` entry writes it: a change in percent."""
    return family(
        "split",
        text,
        value,
        "percent",
        stat="own_change_pct",
        metric=DAU,
        win="W1",
        dim=dim,
        seg=seg,
    )


# E19 a rise under 1; E20 an event description that holds a figure after its name; E21 a rollout
# share, which the changelog reader keeps as written, ` | ` included.
MORE = FAMILIES.extended(
    [
        split("0.40", 0.4, "platform=Mobile"),
        family(
            "event",
            "ev6 | 2026-11-19 | release | platform=iOS | iOS 3.4: fixes 12 crashes",
            None,
            None,
            ev="ev6",
            stat="description",
        ),
        family("event", "25% | staged", None, None, ev="ev6", stat="rollout_share"),
    ]
)


def test_D2_a_figure_under_one_after_a_direction_word_is_a_magnitude_of_that_direction() -> None:
    found = lines(
        sentence(text="Mobile fell 0.40%.", cites=("E19",), section="conclusions"), ledger=MORE
    )

    assert_lines(found, "D2", "S1", ["direction: 'fell' reads 0.40% as a fall"])


@pytest.mark.parametrize(
    ("text", "cite"),
    [
        pytest.param("iOS 3.4 fixes 12 crashes.", "E20", id="a-figure-of-the-description-text"),
        pytest.param("The rollout share was 25%.", "E21", id="a-bar-in-a-rollout-share"),
    ],
)
def test_D2_only_the_id_and_the_name_of_an_event_description_are_no_figures_of_its_entry(
    text: str, cite: str
) -> None:
    found = lines(sentence(text=text, cites=(cite,), section="conclusions"), ledger=MORE)

    assert found == []


# The backticks of a name stay in the text unless the name is digits only (`2`), and only a name
# that a cited entry holds is taken out at all; a name that holds a backtick is taken out whole.
@pytest.mark.parametrize(
    ("ledger", "text", "cites", "fragments"),
    [
        pytest.param(  # an empty name would be taken out of ``12.07%`` and strip its marks
            build_ledger([split("-12.07", -12.07, "platform=")]),
            "Daily active players fell ``12.07%``.",
            ("E1",),
            [FIGURE + "12.07% is not -12.07 (E1)"],
            id="a-segment-with-no-value-is-no-name",
        ),
        pytest.param(  # the marks round `iOS` stand between `fell` and the figure
            FAMILIES,
            "Daily active players fell `iOS` 12.07%.",
            ("E4",),
            [FIGURE + "12.07% is not -12.07 (E4)"],
            id="a-name-with-letters-keeps-its-backticks",
        ),
        pytest.param(  # `1`2` is one name: taken out as `1`, it would leave a 2 as a figure
            build_ledger(
                [split("-3.10", -3.1, "tier=1", "tier"), split("-4.10", -4.1, "tier=1`2", "tier")]
            ),
            "Tier `1`2` fell 4.10%.",
            ("E1", "E2"),
            [],
            id="of-two-names-of-digits-the-longer-goes-first",
        ),
    ],
)
def test_D2_a_name_is_taken_out_with_its_backticks_only_when_it_is_digits(
    ledger: Ledger, text: str, cites: tuple[str, ...], fragments: list[str]
) -> None:
    found = lines(sentence(text=text, cites=cites, section="conclusions"), ledger=ledger)

    assert_lines(found, "D2", "S1", fragments)


@pytest.mark.parametrize(
    ("text", "cites", "fragments"),
    [
        pytest.param(
            'The test ran for 2"purchase window"1 days.',
            ("E1",),
            ["2 is not 21 (E1)", "1 is not 21 (E1)"],
            id="a-quotation-taken-out-leaves-a-space-between-the-figures",
        ),
        pytest.param(
            f"Treatment converted at {LEFT}4.70%{RIGHT}.",
            ("E2",),
            ["4.70% is not 4.60% (E2)"],
            id="curly-marks-round-a-quotation-that-is-not-verbatim",
        ),
    ],
)
def test_D3_a_verbatim_quotation_leaves_a_space_and_any_other_is_read(
    text: str, cites: tuple[str, ...], fragments: list[str]
) -> None:
    assert_lines(lines(sentence(text=text, cites=cites)), "D2", "S1", fragments)


def test_D3_only_the_quotation_of_a_brief_paragraph_is_left_out_of_the_scan() -> None:
    # The quotation is a verbatim snippet of the cited entry, but the entry is a cell of a Word
    # table, not a paragraph of the brief: its bracketed 0.3 pp is read like any figure.
    cell = parsed("", "Mobile converted worse (0.3 pp) than desktop.", "table 1, row 2, column 3")
    said = sentence(text='The brief says "worse (0.3 pp) than desktop" of mobile.', cites=("E1",))

    found = lines(said, ledger=build_ledger([cell]))

    assert_lines(found, "D2", "S1", ["figure: 0.3 pp cannot be compared"])


@pytest.mark.parametrize(
    ("cited", "more"),
    [
        pytest.param(4, None, id="four-are-all-named"),
        pytest.param(5, "1", id="the-fifth-is-counted"),
    ],
)
def test_D3_the_message_names_four_parsed_entries_and_counts_the_rest(
    cited: int, more: str | None
) -> None:
    cites = ("E1", "E2", "E3", "E7", "E8")[:cited]

    found = lines(sentence(text="The metric is fine.", cites=cites, section="where"))

    counted = re.search(r"and (\d+) more", found[0])
    assert found[0].startswith("[D3] S1:")
    assert (counted.group(1) if counted else None) == more


def test_D2_a_blank_read_as_nothing_and_as_a_space_gives_a_line_for_each_pair_of_units() -> None:
    """`1<blank>2% to 3 pp` is 12% to 3 pp, and 1 and 2% to 3 pp: each pair is said."""
    text = "Treatment converted at 1\N{ZERO WIDTH SPACE}2% to 3 pp."
    assert_lines(
        lines(sentence(text=text, cites=("E2",))),
        "D2",
        "S1",
        [
            "12% to 3 pp writes a different unit at each end",
            "1 is not 4.60% (E2)",
            "2% to 3 pp writes a different unit at each end",
        ],
    )


def test_the_line_that_counts_the_rest_has_the_code_of_the_first_line_that_is_not_said() -> None:
    # E3 is `about 5%`. Twenty numbers that are none of its figures, and then a 5% with no hedge
    # (D4): the twenty-first line is not said, and the line that counts it is a D4 line.
    numbers = " and ".join(str(n) for n in range(1, 21))
    said = sentence(text=f"Baseline was {numbers} and 5%.", cites=("E3",))

    found = lines(said, ledger=LEDGER)

    assert len(found) == 21
    assert found[-1].startswith("[D4] S1: and 1 more")
