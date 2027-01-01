"""Two rules of check_figures that no other test pins: which parsed entries may have their
quotations left out of the scan (contract D3), and which code the line that counts the rest has."""

from __future__ import annotations

import pytest

from analyst_iv_diagnose.ledger import build_ledger
from tests.test_verify_figures import LEDGER, lines, parsed, sentence


@pytest.mark.parametrize(
    ("location", "refused"),
    [
        pytest.param("paragraph 3", False, id="a-brief-paragraph"),
        pytest.param("line 3", True, id="a-header-line"),
        pytest.param("table 1, row 2, column 3", True, id="a-word-table-cell"),
    ],
)
def test_D3_leaves_out_the_quotation_of_a_brief_paragraph_only(
    location: str, refused: bool
) -> None:
    # The quotation is a verbatim snippet of the cited entry, with the locations that the readers
    # write. Of a brief paragraph it is the brief's words and is not scanned; of a header line or
    # a Word table cell it is checked like any text, so its bracketed 0.3 pp is a figure that
    # cannot be compared.
    entry = parsed("", "Mobile converted worse (0.3 pp) than desktop.", location)
    said = sentence(text='The brief says "worse (0.3 pp) than desktop" of mobile.', cites=("E1",))

    found = lines(said, ledger=build_ledger([entry]))

    assert len(found) == refused
    assert all(line.startswith("[D2] S1: figure: 0.3 pp cannot be compared") for line in found)


def test_the_line_that_counts_the_rest_has_the_code_of_the_first_line_that_is_not_said() -> None:
    # E3 is `about 5%`. Twenty numbers that are none of its figures, and then a 5% with no hedge
    # (D4): the twenty-first line is not said, and the line that counts it is a D4 line.
    numbers = " and ".join(str(n) for n in range(1, 21))
    said = sentence(text=f"Baseline was {numbers} and 5%.", cites=("E3",))

    found = lines(said, ledger=LEDGER)

    assert len(found) == 21
    assert all(line.startswith("[D2] S1: figure: ") for line in found[:20])
    assert found[-1] == "[D4] S1: and 1 more (not listed; mend the ones above first)"
