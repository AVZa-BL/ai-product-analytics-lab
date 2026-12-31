import copy, pickle, sys, traceback, io
from analyst_iv_diagnose.errors import InputError
def snap(label, make):
    try:
        e = make()
    except BaseException as x:
        print(label, 'CONSTRUCT-RAISED', type(x).__name__, x); return
    out = [label, str(e), repr(e), e.args, e.problems, e.__reduce__()[1], e.__reduce__()[0].__name__]
    for fn in (pickle.dumps, copy.copy, copy.deepcopy):
        try:
            r = fn(e)
            if isinstance(r, bytes): r = pickle.loads(r)
            out.append((fn.__name__, str(r), r.args, r.problems))
        except BaseException as x:
            out.append((fn.__name__, 'RAISED', type(x).__name__))
    try:
        raise e
    except InputError as y:
        buf = ''.join(traceback.format_exception(y))
        out.append(buf.strip().splitlines()[-1])
    try:
        raise ValueError('wrap') from e
    except ValueError as y:
        out.append(''.join(traceback.format_exception(y)).count('InputError'))
    print(*out, sep=' | ')
snap('pos', lambda: InputError('a b'))
snap('pos+problems', lambda: InputError('a b', problems=['x', 'y']))
snap('pos+gen', lambda: InputError('a', problems=(p for p in 'xy')))
snap('empty msg', lambda: InputError(''))
snap('nonstr', lambda: InputError(3))
snap('badkw', lambda: InputError('a', foo=1))
snap('two pos', lambda: InputError('a', 'b'))
snap('none', lambda: InputError())
snap('kw message', lambda: InputError(message='kw'))
