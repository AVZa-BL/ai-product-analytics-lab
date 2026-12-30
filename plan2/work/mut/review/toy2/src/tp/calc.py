"""toy module for the reviewer"""
RATES = {"a": 1, "b": 2}
LIMIT = 10
ENABLED = True


def rate(key):
    return RATES[key]


def compute():
    return LIMIT * 3 + 1


def spin(n):
    while n > 0:
        n -= 1
    return n


def check(x):
    if x > 3:
        return "big"
    return "small"


def cli():
    return 7
