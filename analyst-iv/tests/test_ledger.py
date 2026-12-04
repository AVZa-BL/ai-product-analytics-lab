import pytest

from analyst_iv.ledger import Ledger


def test_ids_are_sequential_and_lookup_works():
    ledger = Ledger()
    a = ledger.add(key="k.a", label="A", value=1, source="s", trust="computed")
    b = ledger.add(key="k.b", label="B", value=2.5, unit="usd", source="s", trust="parsed")
    assert (a.id, b.id) == ("E1", "E2")
    assert ledger.get("E2") is b and ledger.get("E9") is None
    assert ledger.by_key("k.a") == [a]
    assert [row["id"] for row in ledger.rows()] == ["E1", "E2"]


def test_unknown_trust_is_refused():
    with pytest.raises(ValueError, match="trust"):
        Ledger().add(key="k", label="L", value=1, source="s", trust="guessed")
