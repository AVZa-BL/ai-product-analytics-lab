"""Pins what the rest of the suite left unpinned in the strict table reader: the place that a
refusal names, and that a delimiter in one column name of a wider header is no other delimiter.

Every file is built here as bytes.
"""

from __future__ import annotations

import pytest

from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.readers.table import read_table

NAME = "results.csv"

# The header of 53 columns that leaves columns 25, 26, 51 and 52 (Z, AA, AZ, BA) without a name.
UNNAMED = (25, 26, 51, 52)
WIDE_HEADER = ",".join("" if index in UNNAMED else f"c{index}" for index in range(53))
WIDE_ROW = ",".join(["1"] * 53)


@pytest.mark.parametrize(
    ("data", "place"),
    [
        # a quote never closed: the error is met while the first record is read
        pytest.param(b'"arm,n\ncontrol,1\n', "results.csv:1:", id="the-first-record-is-row-1"),
        # the letters go on past Z: 25 gives Z, 26 gives AA, 51 gives AZ, 52 gives BA
        pytest.param(
            f"{WIDE_HEADER}\n{WIDE_ROW}\n".encode(),
            "column Z, AA, AZ, BA",
            id="column-letters-go-past-z",
        ),
    ],
)
def test_a_refusal_names_the_place_as_a_spreadsheet_does(data, place) -> None:
    with pytest.raises(InputError) as caught:
        read_table(NAME, data)
    assert place in str(caught.value)


def test_a_delimiter_in_one_name_of_a_wide_header_is_no_other_delimiter() -> None:
    # only a header of one column that holds a delimiter is a file with another delimiter
    table = read_table(NAME, b"arm;variant,n\ncontrol,1\n")
    assert table.header == ("arm;variant", "n")
