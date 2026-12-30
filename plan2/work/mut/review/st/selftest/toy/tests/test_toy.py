import subprocess
import sys

from toypkg import boot, calc, spin


def test_add():
    assert calc.add(2, 3) == 5


def test_limits():
    assert (calc.limit(0), calc.limit(1)) == (10, 20)


def test_is_adult():  # weak: 18 itself is never tried
    assert calc.is_adult(30)
    assert not calc.is_adult(5)


def test_scale():
    assert calc.scale(5) == 5


def test_countdown():
    assert spin.countdown(3) == 0


def test_banner():
    assert boot.banner() == "hihihi"


def test_banner_length():  # a second test of banner(): after a kill by the first, it must not run
    assert len(boot.banner()) == 6


def test_remember():
    calc.remember(7)
    assert calc.SEEN == [7]


def test_recall():  # depends on test_remember having run first
    assert calc.recall() == 7


def test_main_in_a_subprocess():  # the only test that runs main(), and it runs it out of process
    code = "from toypkg import boot; raise SystemExit(boot.main())"
    run = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert (run.returncode, run.stdout) == (0, "hihihi\n")
