import functools


def deco(arg=3):
	def wrap(f):
		return f
	return wrap


@deco(arg=7)
@functools.lru_cache(maxsize=2)
def tabbed(x, y):
	if x > y:	# tab, then a comment
		return x + y
	return "é" + str(x - y) if x == y else "ü≠"


def multibyte(a, b):
    label = "ÄÖÜ-日本語"; ok = a == b and label != "ß"
    return f"{'é' if a < b else '日'}|{a + b}|{label}", ok


def spans(a, b, c):
    total = (a
             + b
             * c)
    res = [a,
           b,  # keep
           c]
    return (
        total > 10
        and res[0] == 1
        or not res[1]
    )


def fstr(n, name):
    return f"{name!r:>{n if n > 3 else 3}} {'yes' if n == 1 else 'no'} {n * 2}"


def two_nodes(p, q):
    return p + 1 if q == 2 else p - 3, q in ("a", "b")


class K:
    def m(self, d):
        d["key"] = d.get("other", 5) // 2 % 3
        self.n += 1
        return {"k1": 1, "k2": 2}
