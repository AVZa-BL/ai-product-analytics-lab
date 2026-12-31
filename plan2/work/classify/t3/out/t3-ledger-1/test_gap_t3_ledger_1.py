"""Are a ledger entry and an input record fixed once made?"""

from dataclasses import FrozenInstanceError

import pytest

from analyst_iv_diagnose.ledger import InputRecord, build_ledger
from tests.test_ledger import fact

ENTRY = build_ledger([fact()]).entries[0]
RECORD = InputRecord(file="header.md", sha256="ab" * 32, bytes=1234, kind="text")


@pytest.mark.parametrize(
    ("record", "field"),
    [pytest.param(ENTRY, "text", id="entry"), pytest.param(RECORD, "sha256", id="input-record")],
)
def test_a_ledger_entry_and_an_input_record_cannot_be_changed(record: object, field: str) -> None:
    """Ledgers made from one another share their entries, and the report writes the records."""
    before = getattr(record, field)
    with pytest.raises(FrozenInstanceError):
        setattr(record, field, "changed")
    assert getattr(record, field) == before
