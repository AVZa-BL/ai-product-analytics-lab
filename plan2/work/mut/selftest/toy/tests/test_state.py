from toypkg import state


def test_a_push():
    state.push()


def test_b_top_needs_test_a_first():  # fails alone: STATE is empty until test_a_push has run
    assert state.top() == 5
