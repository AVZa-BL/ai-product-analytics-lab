import copy, pickle
from analyst_iv_diagnose.errors import InputError
import analyst_iv_diagnose.errors as m
print(m.__file__)
for e in (InputError("a b", problems=["x", "y"]), InputError("only"), InputError(message="kw", problems=["p"])):
    print(repr(e), str(e), e.args, e.problems)
    e2 = pickle.loads(pickle.dumps(e)); print("pickle", repr(e2), str(e2), e2.args, e2.problems)
    e3 = copy.copy(e); print("copy", repr(e3), str(e3), e3.args, e3.problems)
