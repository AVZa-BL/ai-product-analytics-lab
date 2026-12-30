def wait(n):
    while n:
        n -= 1  # pragma: no mutate
    return n  # pragma: no mutate
