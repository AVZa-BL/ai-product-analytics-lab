"""What check_figures takes out of a sentence before it reads its figures (names, quotations), what
the message of D3 counts, and what is said once for the readings of a text with a blank character.
The sentences and ledgers are those of test_verify_figures."""

from __future__ import annotations

import pytest

from analyst_iv_diagnose.ledger import Fact, build_ledger
from tests.test_verify_figures import DAU, FAMILIES, FIGURE, assert_lines, family, lines, sentence

LEFT, RIGHT = "\N{LEFT DOUBLE QUOTATION MARK}", "\N{RIGHT DOUBLE QUOTATION MARK}"


def split(text: str, value: float, seg: str, dim: str = "platform") -> Fact:
    """The change of the metric's segment as a `split` entry writes it: a fall in percent."""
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


# The backticks of a name stay in the text unless the name is digits only (`2`), and only a name
# that a cited entry holds is taken out at all; a name that holds a backtick is taken out whole.
@pytest.mark.parametrize(
    ("ledger", "text", "cites", "fragments"),
    [
        pytest.param(  # an empty name would be taken out of ``12.07%`` and strip its marks
            build_ledger([split("-12.07", -12.07, "all")]),
            "Daily active players fell ``12.07%``.",
            ("E1",),
            [FIGURE + "12.07% is not -12.07 (E1)"],
            id="no-segment-is-no-name",
        ),
        pytest.param(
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
    ledger, text: str, cites: tuple[str, ...], fragments: list[str]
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


NAMED = (
    "E1 (paragraph 2), E2 (B3 (row 3, column 'rate')), E3 (B4 (row 4, column 'rate')), "
    "E7 (paragraph 3)"
)


@pytest.mark.parametrize(("parsed", "rest"), [(4, ""), (5, " and 1 more"), (6, " and 2 more")])
def test_D3_the_message_names_four_parsed_entries_and_counts_the_rest(
    parsed: int, rest: str
) -> None:
    cites = ("E1", "E2", "E3", "E7", "E8", "E13")[:parsed]
    found = lines(sentence(text="The metric is fine.", cites=cites, section="where"))
    opening = f"[D3] S1: parsed entry outside the premise: {NAMED}{rest} is a brief paragraph"
    assert found[0].startswith(opening)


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
