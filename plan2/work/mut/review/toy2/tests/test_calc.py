import subprocess
import sys

import pytest

from tp import calc


class TestRates:
    @pytest.mark.parametrize("key,want", [("a", 1), ("b", 2)])
    def test_rate(self, key, want):
        assert calc.rate(key) == want


def test_spin():
    assert calc.spin(3) == 0


def test_check_weak():
    assert calc.check(5) == "big"


def test_cli_through_a_subprocess():
    done = subprocess.run([sys.executable, "-c", "from tp import calc; print(calc.cli())"],
                          capture_output=True, text=True, check=True)
    assert done.stdout.strip() == "7"
