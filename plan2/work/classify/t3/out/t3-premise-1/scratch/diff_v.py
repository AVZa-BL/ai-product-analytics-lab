import hashlib, itertools, json, random
from analyst_iv_diagnose import premise as p
from analyst_iv_diagnose.ledger import Fact, build_ledger

out = []
# _size: edge computed texts, incl. huge, NaN, Infinity, tiny exponents and many decimals
computeds = ["-7.99", "7.99", "0", "0.0", "-0.00", "1e30", "123456789012345678901234567890.5",
             "NaN", "Infinity", "-Infinity", "sNaN", "9" * 40 + ".12", "0." + "0" * 60 + "1", "1E+5", "-454.3",
             "0." + "1" * 40]
quotes = ["8%", "8 percent", "8", "7.99%", "7.9%", "12.345", "1,200", "0.00000000000000000000000000001",
          "9" * 30 + ".1%", "5.00%", "0%", "0.5%", "1.5", "2.5", "0.25%"]
for c, cp, q in itertools.product(computeds, computeds, quotes):
    try:
        r = p._size("fell " + q + " overall", cp, c)
    except Exception as e:
        r = (type(e).__name__, str(e))
    out.append((c, cp, q, r))
rnd = random.Random(7)
for _ in range(20000):
    d = rnd.randint(0, 6)
    whole = str(rnd.randint(0, 10**rnd.randint(0, 12)))
    dec = "".join(rnd.choice("0123456789") for _ in range(d))
    q = whole + ("." + dec if dec else "") + rnd.choice(["%", "", " percent", " per cent"])
    def num():
        n = rnd.randint(0, 8)
        s = str(rnd.randint(0, 10**rnd.randint(0, 10))) + ("." + "".join(rnd.choice("0123456789") for _ in range(n)) if n else "")
        return rnd.choice(["", "-"]) + s
    cp, c = rnd.choice(["", num()]), num()
    try:
        r = p._size(q, cp, c)
    except Exception as e:
        r = (type(e).__name__, str(e))
    out.append((q, cp, c, r))
# accept_quotes: boundary of MIN_QUOTE_CHARS
brief = build_ledger(Fact(label="", text=t, file="brief.md", location=f"paragraph {n}", trust="parsed")
                     for n, t in enumerate(["The metric fell 8% week over week.", "tutorial shipped in iOS"], start=1))
for q in ["", " ", "fell", "shipped", "tutorial", "  tutorial  ", "fell 8%", "absent quote here", "week over week.\n", "ÉÉÉÉÉÉÉÉ"]:
    ans = json.dumps(dict.fromkeys(p.PREMISE_FIELDS, "") | {"cause_quote": q, "size_quote": q})
    r = p.accept_quotes(ans, tuple(brief))
    out.append((q, repr(r)))
print(hashlib.sha256(repr(out).encode()).hexdigest(), len(out), sum(1 for o in out if isinstance(o[-1], tuple) and o[-1] and o[-1][0].endswith("Operation")))
