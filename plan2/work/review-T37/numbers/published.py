"""Built code and my reference against the published values (Newcombe 1998a Table I method 3;
Newcombe 1998b Table II method 10). Values copied from the paper text read at
stats.org.uk/statistical-inference/Newcombe1998.pdf (Table I) and from the full text of
Newcombe 1998b as extracted from ResearchGate (Table II row 10)."""
import ref
from analyst_iv_diagnose.cohorts import wilson, newcombe

TABLE_I = {  # (r, n): (low, high), method 3 'Score, without CC'
    (81, 263): (0.2553, 0.3662),
    (15, 148): (0.0624, 0.1605),
    (0, 20): (0.0000, 0.1611),
    (1, 29): (0.0061, 0.1718),
}
TABLE_II = {  # (a, m, b, n): (low, high), method 10 'Score, no CC'
    (56, 70, 48, 80): (0.0524, 0.3339),
    (9, 10, 3, 10): (0.1705, 0.8090),
    (6, 7, 2, 7): (0.0582, 0.8062),
    (5, 56, 0, 29): (-0.0381, 0.1926),
    (0, 10, 0, 20): (-0.1611, 0.2775),
    (0, 10, 0, 10): (-0.2775, 0.2775),
    (10, 10, 0, 20): (0.6791, 1.0000),
    (10, 10, 0, 10): (0.6075, 1.0000),
}
bad = 0
for (r, n), (lo, hi) in TABLE_I.items():
    for name, got in (("built", wilson(r, n)), ("mine", ref.wilson(r, n))):
        low, high = (got.low, got.high) if name == "built" else got
        ok = round(low, 4) == lo and round(high, 4) == hi
        bad += not ok
        print(f"Wilson {r}/{n} {name}: {low:.6f} {high:.6f}  published {lo} {hi}  {'ok' if ok else 'DIFF'}")
for (a, m, b, n), (lo, hi) in TABLE_II.items():
    got = newcombe(a, m, b, n)
    mine = ref.newcombe(a, m, b, n)
    for name, (low, high) in (("built", (got.low, got.high)), ("mine", mine)):
        ok = round(low, 4) == lo and round(high, 4) == hi
        bad += not ok
        print(f"Newcombe {a}/{m}-{b}/{n} {name}: {low:.6f} {high:.6f}  published {lo} {hi}  {'ok' if ok else 'DIFF'}")
print("differences:", bad)
