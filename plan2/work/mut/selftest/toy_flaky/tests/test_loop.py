from pathlib import Path

from flakypkg.loop import wait

STAMP = Path(__file__).resolve().parents[1] / "stamp"  # beside tests/ and src/, which are checked


def test_wait_cannot_run_again_after_a_run_that_was_killed():
    assert not STAMP.exists()  # a killed run leaves it behind: the control run after it fails
    STAMP.write_text("running")
    try:
        assert wait(3) == 0
    finally:
        STAMP.unlink()
