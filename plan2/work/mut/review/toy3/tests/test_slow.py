import time

from tp import calc


def test_slow():
    assert calc.rate("a") == 1
    time.sleep(6)


def test_other_slow():
    assert calc.check(5) == "big"
    time.sleep(12)
