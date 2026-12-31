"""Gaps of the strict table reader that mutation testing found: where a refusal puts its place,
and which headers are taken for another delimiter.

Every file is built here as bytes.
"""

import pytest

from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.readers.table import Table, read_table

NAME = "results.csv"

# The header of 53 columns that leaves columns 25, 26, 51 and 52 (Z, AA, AZ, BA) without a name.
UNNAMED = (25, 26, 51, 52)
WIDE_HEADER = ",".join("" if index in UNNAMED else f"c{index}" for index in range(53))
WIDE_ROW = ",".join(["1"] * 53)

PLACES = [
    # The error is met while the first record is read, before any record has been counted.
    pytest.param(
        b'"arm,n\ncontrol,1\n',
        "results.csv:1: not readable as CSV (unexpected end of data);"
        " reading of this file stops here",
        id="the-first-record-is-row-1",
    ),
    # The letters go on past Z: 25 gives Z, 26 gives AA, 51 gives AZ, 52 gives BA.
    pytest.param(
        f"{WIDE_HEADER}\n{WIDE_ROW}\n".encode(),
        "results.csv: the header row has no name in column Z, AA, AZ, BA",
        id="column-letters-go-past-z",
    ),
]


@pytest.mark.parametrize(("data", "message"), PLACES)
def test_a_refusal_names_the_place_as_a_spreadsheet_does(data, message):
    with pytest.raises(InputError) as caught:
        read_table(NAME, data)
    assert str(caught.value) == message


def test_a_delimiter_in_a_column_name_is_no_other_delimiter_when_the_header_has_several_columns():
    # Only a header of one column that holds a delimiter is a file with another delimiter.
    data = b"arm;variant,n\ncontrol,1\n"
    assert read_table(NAME, data) == Table(
        file=NAME, header=("arm;variant", "n"), rows=(("control", "1"),)
    )
