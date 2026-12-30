import time

from tp import spin


def test_spin():
    assert spin.count(3) == 0
    time.sleep(4)
