import pytest

from tp import calc


@pytest.fixture(scope="module")
def value():
    return calc.compute()


def test_value_from_a_fixture(value):
    assert value == 31


if calc.ENABLED:
    def test_only_when_enabled():
        assert calc.rate("a") == 1
