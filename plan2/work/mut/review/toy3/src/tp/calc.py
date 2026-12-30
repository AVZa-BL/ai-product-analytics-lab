RATES = {"a": 1, "b": 2}


def rate(key):
    return RATES[key]


def check(x):
    return "big" if x > 3 else "small"
