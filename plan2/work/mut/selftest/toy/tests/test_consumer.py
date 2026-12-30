import pytest

from toypkg import spin


@pytest.fixture(scope="module")
def value():
    return spin.derived()  # runs in the fixture, outside any test function: no test covers it


def test_value_from_a_fixture(value):  # only consumes the value: it runs no line of spin.py itself
    assert value == 31
