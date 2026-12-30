def countdown(n):
    while n > 0:
        n -= 1  # pragma: no mutate
    return n


def derived():
    return 30 + 1
