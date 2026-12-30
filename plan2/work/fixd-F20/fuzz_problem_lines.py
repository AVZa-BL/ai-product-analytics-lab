"""Do the stored problem lines ever hold a character that is not printable when a model sentence holds one?
Every row of tests/data/rules with an ESC (and U+202E, U+200B) put in at the start, in the middle and at the end of its text."""
import copy, sys
from tests.rules_harness import load_rows, run
INJECT = ["\x1b[31m", "\u202e", "\u200b", "\x07", "\u2028"]
rows = load_rows()
bad, total, refused = [], 0, 0
for name, row in rows.items():
    text = row["text"]
    for ch in INJECT:
        words = text.split(" ")
        variants = {"start": ch + text, "end": text + ch, "mid": " ".join(w + ch if i == len(words)//2 else w for i, w in enumerate(words))}
        # inside every word in turn would be many; also every word
        for i in range(len(words)):
            variants[f"w{i}"] = " ".join(w[:len(w)//2] + ch + w[len(w)//2:] if j == i else w for j, w in enumerate(words))
        for tag, v in variants.items():
            r = copy.deepcopy(row); r["text"] = v
            try:
                probs = run(r)
            except Exception as e:  # a draft the schema refuses is never printed by step 4
                continue
            total += 1
            for p in probs:
                refused += 1
                line = f"[{p.code}] {p.where}: {p.message}" if hasattr(p, "message") else str(p)
                if not line.isprintable():
                    bad.append((name, tag, repr(ch), repr(line)[:300]))
print("variants", total, "problem lines", refused, "with a non-printable character", len(bad))
seen = set()
for b in bad:
    k = (b[0].split(":")[0], b[3][:80])
    if k in seen: continue
    seen.add(k); print(b)
