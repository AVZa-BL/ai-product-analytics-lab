INIT = 5
STATE = []


def push():
    STATE.append(INIT)


def top():
    return STATE[-1]
