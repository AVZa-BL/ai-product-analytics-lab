from toypkg import calc

assert calc.add(1, 1) == 2 and calc.label() == "late"  # at import, like test_late.py


def test_label_again():
    assert calc.label() == "late"
