from slowpkg import slow


def test_a_base():  # pays the first one-time cost in the suite pass
    assert slow.base() == 40


def test_b_pick_base():  # runs pick() but is "free" in the suite pass: base() is cached by then
    assert slow.pick(0) == 40


def test_c_extra():  # pays the second one-time cost
    assert slow.extra() == 2


def test_d_pick_extra():
    assert slow.pick(1) == 2


def test_e_nothing_to_build():  # a quick test: it shows what one pytest process costs by itself
    assert slow.__name__ == "slowpkg.slow"
