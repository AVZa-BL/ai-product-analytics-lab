import functools
import time


@functools.cache
def base():
    time.sleep(3)  # pragma: no mutate (a one-time cost: the first test of a process that needs it pays)
    return 40  # pragma: no mutate


@functools.cache
def extra():
    time.sleep(3)  # pragma: no mutate (a second, different one-time cost)
    return 2  # pragma: no mutate


def pick(which):
    value = base() if which == 0 else extra()  # pragma: no mutate
    return value * 1
