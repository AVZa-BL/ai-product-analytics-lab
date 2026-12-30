SEEN = []


def add(a, b):
    return a + b


def is_adult(age):
    return age >= 18


def scale(x):
    return x * 1


def remember(x):
    SEEN.append(x)


def recall():
    return SEEN[-1]


def label():
    return "late"


LIMITS = (
    10,
    20,
)


def limit(i):
    return LIMITS[i]
