"""Assemble src/analyst_iv_diagnose/verify_claims.py from the template, the heavy file and the lists."""
import sys, textwrap
from pathlib import Path

P = Path(sys.argv[1])
sys.path.insert(0, str(P / "ground/oracle-reuse/data"))
import words

heavy = (P / "base/analyst-iv/src/analyst_iv/verify_claims.py").read_text().splitlines()


def lines(a, b):  # 1-based inclusive
    return "\n".join(heavy[a - 1 : b])


kept = "\n".join(
    [
        lines(317, 317),  # _BETWEEN_WORDS
        lines(319, 343),  # comment, _GAP, _phrase, _alternatives, _pattern
        "",
        "",
        lines(396, 456),  # look-alikes ... _DRAWN_AS
        "",
        "",
        lines(469, 510),  # _normal ... _plain
        "",
        "",
        lines(596, 601),  # _quoted
    ]
)


def wrap(forms, indent=12):
    out, cur = [], " " * indent
    for form in forms:
        item = f'"{form}",'
        if cur.strip() and len(cur) + 1 + len(item) > 100:
            out.append(cur)
            cur = " " * indent + item
        else:
            cur = cur + (" " if cur.strip() else "") + item
    out.append(cur)
    return "\n".join(out)


causal = "\n".join(wrap(forms) for forms in words.CAUSAL.values())
subs = {
    "CAUSAL": causal,
    "CONFIDENCE": wrap(words.CONFIDENCE),
    "QUANTIFIER": wrap(words.QUANTIFIER),
    "COUNTERFACTUAL": wrap(words.COUNTERFACTUAL),
    "EQUIVALENCE": wrap(words.EQUIVALENCE),
    "NOISE": wrap(words.NOISE + words.NOISE_UNUSUAL),
    "COMPARATIVE": wrap(words.RANGE_COMPARATIVE),
    "TIME": wrap(words.TIME_AFTER + words.TIME_WHEN),
    "FORECAST": wrap(words.FORECAST),
    "KEPT": kept,
}
text = (P / "work/T20/vc_template.py").read_text()
for key, value in subs.items():
    text = text.replace(f"@@{key}@@", value)
assert "@@" not in text
out = Path(sys.argv[2])
out.write_text(text if text.endswith("\n") else text + "\n")
print(len(text.splitlines()), "lines")
