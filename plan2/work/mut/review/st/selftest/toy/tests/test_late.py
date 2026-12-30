from toypkg import calc

TOTAL, LABEL = calc.add(2, 3), calc.label()
assert (TOTAL, LABEL) == (5, "late")  # at import: a mutant that breaks it makes this file uncollectable


def test_label():
    assert calc.label() == "late"
