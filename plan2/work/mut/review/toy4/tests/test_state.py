from tp import state


def test_a_push():
    state.push()


def test_b_top_needs_test_a_first():
    assert state.top() == 5
